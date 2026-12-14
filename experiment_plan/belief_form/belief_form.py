#!/usr/bin/env python3
"""
Ask residents saved in a checkpoint the BeliefMiner-style form, and check the
answers against the seeded key.

It only reads the checkpoint folder: memories come straight from the saved JSON
and the simulation's retrieval is never called, so no 'last accessed' time
changes. It refuses to write inside storage. Answers go to a JSON file you name.

Run from the project root with the project's venv:
  python experiment_plan/belief_form/belief_form.py ask <checkpoint_folder> <out.json>
      [--residents "Caleb Rivera,Sofia Alvarez"] [--temperature 0] [--max-usd 0.25] [--dry-run]
  python experiment_plan/belief_form/belief_form.py check <answers.json>
  python experiment_plan/belief_form/belief_form.py rate <checkpoint_folder> <out.json>
      [--residents "..."] [--repeat 2] [--temperature 0] [--max-usd 0.5]
  python experiment_plan/belief_form/belief_form.py check-rate <ratings.json>
  python experiment_plan/belief_form/belief_form.py choose <checkpoint_folder> <out.json>
      [--residents "..."] [--repeat 2] [--temperature 0] [--max-usd 0.5]
  python experiment_plan/belief_form/belief_form.py check-choose <answers.json>
"""
import csv
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
BACKEND = os.path.join(ROOT, "reverie", "backend_server")
STORAGE = os.path.abspath(os.path.join(ROOT, "environment", "frontend_server", "storage"))
N_LINKS = 5
MEMORY_CHARS = 30000
KEEP_FIRST = 15  # the starting memories always stay
# Change this whenever the question wording changes, so answers stay comparable.
# v1: "give exactly 5 links you believe". v2: "the 5 that matter most to YOU".
FORM_VERSION = "v2"
# Fixed-item rating form: every resident rates the same candidate links every time.
RATING_VERSION = "v3-fixed25"
# Direction-choice form: for each pair the resident picks more / less / no effect / don't know.
# Asking for a direction (not agreement with a stated direction) avoids saying yes to everything.
DIRECTION_VERSION = "v4-direction"


def load_json(path):
  with open(path, encoding="utf-8") as f:
    return json.load(f)


def memories(persona_dir):
  """Thoughts and conversation memories, oldest first, duplicates dropped.
  The object-state 'events' (for example 'kitchen sink is idle') are noise."""
  nodes = load_json(os.path.join(persona_dir, "bootstrap_memory",
                                 "associative_memory", "nodes.json"))
  # "this is blank" is what reflection stores when it cannot parse the model's
  # insights (a known upstream quirk), not something the resident thought.
  keep = [n for n in nodes.values() if n["type"] in ("thought", "chat")
          and not n["description"].strip().lower().startswith("this is blank")]
  keep.sort(key=lambda n: n["created"])
  seen, out = set(), []
  for n in keep:
    key = re.sub(r"\s+", " ", n["description"]).strip().lower()
    if key not in seen:
      seen.add(key)
      out.append((n["created"], n["description"].strip()))
  lines = [f"- [{c[5:16]}] {d}" for c, d in out]
  if sum(map(len, lines)) > MEMORY_CHARS:
    head, tail, size = lines[:KEEP_FIRST], [], sum(map(len, lines[:KEEP_FIRST]))
    for line in reversed(lines[KEEP_FIRST:]):
      if size + len(line) > MEMORY_CHARS:
        break
      tail.append(line)
      size += len(line)
    lines = head + ["- (older memories left out)"] + tail[::-1]
  return "\n".join(lines)


def identity_text(name, scratch):
  return (f"You are {name}, age {scratch['age']}. Traits: {scratch['innate']}. "
          f"{scratch['learned']}\nRight now: {scratch['currently']}\n\n"
          f"Answer as {name}, using only what you know and remember. "
          f"Do not invent facts you were never told.")


def build_prompt(name, scratch, when, mem, topics):
  system = identity_text(name, scratch)
  topic_lines = "\n".join(f"- {t['id']}: {t['definition']}" for t in topics)
  user = (f"Here is what you remember:\n{mem}\n\nIt is now {when}.\n\n"
          f"Topics (use these ids only):\n{topic_lines}\n\n"
          f"Task: from the topics above, choose the {N_LINKS} cause-and-effect links "
          f"that matter most to YOU personally, given your own situation, what you "
          f"have been through and what you have heard. Put the most important to you "
          f"first. Each link is between two different topics, and any topic can be a "
          f"cause or an effect. Do not give general knowledge you do not hold; give "
          f"what you believe. For each link, say whether the cause goes 'more' or "
          f"'less', and whether the effect then goes 'more' or 'less'. Rate the "
          f"strength from 1 (weak) to 5 (strong) and how sure you are from 1 (not "
          f"sure) to 5 (completely sure). Give one sentence of reasons in your own "
          f"voice, tied to your own life where it applies. Finally rate your "
          f"confidence in the whole set of links from 1 to 5.\n\n"
          f"Return only JSON in this form:\n"
          f'{{"links": [{{"cause": {{"topic": "<id>", "trend": "more|less"}}, '
          f'"effect": {{"topic": "<id>", "trend": "more|less"}}, "strength": 1, '
          f'"sure": 1, "reason": "<one sentence>"}}], "network_confidence": 1}}')
  return system, user


def validate(obj, topic_ids):
  """Returns an error string, or None when the answer is usable."""
  links = obj.get("links") if isinstance(obj, dict) else None
  if not isinstance(links, list) or len(links) != N_LINKS:
    return f"need exactly {N_LINKS} links"
  for i, link in enumerate(links, 1):
    try:
      c, e = link["cause"], link["effect"]
      ok = (c["topic"] in topic_ids and e["topic"] in topic_ids
            and c["topic"] != e["topic"]
            and c["trend"] in ("more", "less") and e["trend"] in ("more", "less")
            and 1 <= int(link["strength"]) <= 5 and 1 <= int(link["sure"]) <= 5)
    except (KeyError, TypeError, ValueError):
      ok = False
    if not ok:
      return f"link {i} is not valid (topics must come from the list, trends more/less, ratings 1-5)"
  if not 1 <= int(obj.get("network_confidence", 0)) <= 5:
    return "network_confidence must be 1-5"
  return None


def ask(argv):
  args = argv[:]
  opts = {"--residents": None, "--temperature": "0", "--max-usd": "0.25"}
  dry = "--dry-run" in args
  args = [a for a in args if a != "--dry-run"]
  for k in opts:
    if k in args:
      i = args.index(k)
      opts[k] = args[i + 1]
      args = args[:i] + args[i + 2:]
  if len(args) != 2:
    sys.exit(__doc__)
  ckpt, out = os.path.abspath(args[0]), os.path.abspath(args[1])
  if out == STORAGE or out.startswith(STORAGE + os.sep):
    sys.exit("Refusing to write inside storage. Pick an output path elsewhere.")
  meta = load_json(os.path.join(ckpt, "reverie", "meta.json"))
  names = [n.strip() for n in opts["--residents"].split(",")] if opts["--residents"] \
          else meta["persona_names"]
  topics = load_json(os.path.join(HERE, "topics.json"))
  topic_ids = {t["id"] for t in topics}

  sys.path.insert(0, BACKEND)
  os.chdir(BACKEND)  # utils.py uses paths relative to the backend folder
  if not dry:
    from llm import client, usage
    from llm.client import chat_completion, extract_json_output
    usage.context.update(sim="belief-form", source="belief_form",
                         step=meta["step"], persona=None)

  result = {"form_version": FORM_VERSION, "checkpoint": os.path.basename(ckpt), "step": meta["step"],
            "time": meta["curr_time"], "temperature": float(opts["--temperature"]),
            "answers": {}}
  for name in names:
    pdir = os.path.join(ckpt, "personas", name)
    scratch = load_json(os.path.join(pdir, "bootstrap_memory", "scratch.json"))
    mem = memories(pdir)
    system, user = build_prompt(name, scratch, meta["curr_time"], mem, topics)
    if dry:
      print(f"{name}: memories {len(mem)} chars, prompt about "
            f"{(len(system) + len(user)) // 4} tokens")
      continue
    if usage.run_cost >= float(opts["--max-usd"]):
      print(f"Stopped before {name}: reached --max-usd {opts['--max-usd']}.")
      break
    usage.context["persona"] = name
    messages = [{"role": "system", "content": system},
                {"role": "user", "content": user}]
    answer = {"attempts": 0, "error": None}
    for attempt in (1, 2):
      answer["attempts"] = attempt
      raw = chat_completion(messages, temperature=float(opts["--temperature"]),
                            max_tokens=900)
      try:
        parsed = extract_json_output(raw)
        parsed = parsed if isinstance(parsed, dict) else json.loads(raw)
      except (ValueError, TypeError):
        parsed = {}
      error = validate(parsed, topic_ids)
      if error is None:
        answer.update(parsed, error=None, raw=raw)
        break
      answer.update(error=error, raw=raw)
      messages += [{"role": "assistant", "content": raw or ""},
                   {"role": "user", "content": f"That was not valid: {error}. Return only the corrected JSON."}]
    result["answers"][name] = answer
    print(f"{name}: {'ok' if answer['error'] is None else 'INVALID (' + answer['error'] + ')'}"
          f" after {answer['attempts']} attempt(s)")
  if not dry:
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
      json.dump(result, f, indent=2, ensure_ascii=False)
    print(f"Wrote {out} | estimated cost ${usage.run_cost:.4f}")


def as_list(x):
  return x if isinstance(x, list) else [x]


def compare(link, seed):
  """How one answered link relates to one seeded link."""
  c, e = link["cause"], link["effect"]
  sc, se = seed["cause"], seed["effect"]
  if c["topic"] in as_list(sc["topic"]) and e["topic"] in as_list(se["topic"]):
    if c["trend"] in as_list(sc["trend"]) and e["trend"] in as_list(se["trend"]):
      return "exact"
    same_sign = (c["trend"] == e["trend"]) == (as_list(sc["trend"])[0] == as_list(se["trend"])[0])
    return "same sign, other trends" if same_sign else "OPPOSITE sign"
  if c["topic"] in as_list(se["topic"]) and e["topic"] in as_list(sc["topic"]):
    return "reversed direction"
  return None


def check(argv):
  if len(argv) != 1:
    sys.exit(__doc__)
  answers = load_json(argv[0])
  key = load_json(os.path.join(HERE, "seed_key.json"))
  print(f"{answers['checkpoint']} (step {answers['step']}, {answers['time']})")
  for name, ans in answers["answers"].items():
    seeds = key.get(name, [])
    status = seeds[0]["status"] if seeds else "no key"
    print(f"\n{name} [{status}] network confidence {ans.get('network_confidence')}")
    if ans.get("error"):
      print(f"  INVALID ANSWER: {ans['error']}")
      continue
    for link in ans["links"]:
      c, e = link["cause"], link["effect"]
      print(f"  {c['topic']} ({c['trend']}) -> {e['topic']} ({e['trend']})  "
            f"strength {link['strength']}, sure {link['sure']}")
    for seed in seeds:
      hits = [(compare(l, seed), l) for l in ans["links"]]
      hits = [h for h in hits if h[0]]
      label = f"{seed['cause']['topic']} -> {seed['effect']['topic']}"
      if not hits:
        print(f"  SEED MISSED: {label}")
      for kind, l in hits:
        print(f"  SEED {kind.upper()}: {label} (strength {l['strength']}, sure {l['sure']})")


def load_links():
  with open(os.path.join(HERE, "credibility_template.csv"), encoding="utf-8", newline="") as f:
    return list(csv.DictReader(f))


def rating_prompt(name, scratch, when, mem, topics, links):
  names = {t["id"]: t["name"] for t in topics}
  topic_lines = "\n".join(f"- {t['name']}: {t['definition']}" for t in topics)
  items = "\n".join(
    f"{l['link_id']}) If [{names[l['cause']]}] go {l['cause_trend'].upper()}, "
    f"then [{names[l['effect']]}] go {l['effect_trend'].upper()}." for l in links)
  user = (f"Here is what you remember:\n{mem}\n\nIt is now {when}.\n\n"
          f"Topics:\n{topic_lines}\n\nStatements:\n{items}\n\n"
          f"Task: for each numbered statement, say how much YOU believe it is true, "
          f"from 1 (I do not believe this at all) to 5 (I fully believe this), where 3 "
          f"means no opinion or never thought about it. Also say how sure you are of "
          f"your answer, from 1 (not sure) to 5 (completely sure). Base your answers on "
          f"your own situation, your memories and what you have heard. Answer every "
          f"statement.\n\nReturn only JSON in this form:\n"
          f'{{"ratings": [{{"id": 1, "belief": 1, "sure": 1}}, ...]}}')
  return identity_text(name, scratch), user


def validate_ratings(obj, links):
  ids = {int(l["link_id"]) for l in links}
  rows = obj.get("ratings") if isinstance(obj, dict) else None
  if not isinstance(rows, list):
    return "need a 'ratings' list"
  seen = set()
  for r in rows:
    try:
      ok = (int(r["id"]) in ids and 1 <= int(r["belief"]) <= 5 and 1 <= int(r["sure"]) <= 5)
      seen.add(int(r["id"]))
    except (KeyError, TypeError, ValueError):
      ok = False
    if not ok:
      return "each rating needs a listed id, belief 1-5 and sure 1-5"
  if seen != ids or len(rows) != len(ids):
    return f"need exactly one rating for each of the {len(ids)} statements"
  return None


def rate(argv):
  args = argv[:]
  opts = {"--residents": None, "--temperature": "0", "--max-usd": "0.5", "--repeat": "1"}
  for k in opts:
    if k in args:
      i = args.index(k)
      opts[k] = args[i + 1]
      args = args[:i] + args[i + 2:]
  if len(args) != 2:
    sys.exit(__doc__)
  ckpt, out = os.path.abspath(args[0]), os.path.abspath(args[1])
  if out == STORAGE or out.startswith(STORAGE + os.sep):
    sys.exit("Refusing to write inside storage. Pick an output path elsewhere.")
  meta = load_json(os.path.join(ckpt, "reverie", "meta.json"))
  names = [n.strip() for n in opts["--residents"].split(",")] if opts["--residents"] \
          else meta["persona_names"]
  topics, links = load_json(os.path.join(HERE, "topics.json")), load_links()
  sys.path.insert(0, BACKEND)
  os.chdir(BACKEND)
  from llm import usage
  from llm.client import chat_completion, extract_json_output
  usage.context.update(sim="belief-form", source="belief_form_rate", step=meta["step"], persona=None)
  result = {"form_version": RATING_VERSION, "checkpoint": os.path.basename(ckpt),
            "step": meta["step"], "time": meta["curr_time"],
            "temperature": float(opts["--temperature"]), "answers": {}}
  for name in names:
    pdir = os.path.join(ckpt, "personas", name)
    scratch = load_json(os.path.join(pdir, "bootstrap_memory", "scratch.json"))
    system, user = rating_prompt(name, scratch, meta["curr_time"], memories(pdir), topics, links)
    rounds = []
    for _ in range(int(opts["--repeat"])):
      if usage.run_cost >= float(opts["--max-usd"]):
        print(f"Stopped: reached --max-usd {opts['--max-usd']}.")
        break
      usage.context["persona"] = name
      messages = [{"role": "system", "content": system}, {"role": "user", "content": user}]
      rnd = {"attempts": 0, "error": None}
      for attempt in (1, 2):
        rnd["attempts"] = attempt
        raw = chat_completion(messages, temperature=float(opts["--temperature"]), max_tokens=1500)
        try:
          parsed = extract_json_output(raw)
          parsed = parsed if isinstance(parsed, dict) else json.loads(raw)
        except (ValueError, TypeError):
          parsed = {}
        error = validate_ratings(parsed, links)
        if error is None:
          rnd.update(ratings={str(int(r["id"])): [int(r["belief"]), int(r["sure"])]
                              for r in parsed["ratings"]}, error=None)
          break
        rnd.update(error=error, raw=raw)
        messages += [{"role": "assistant", "content": raw or ""},
                     {"role": "user", "content": f"That was not valid: {error}. Return only the corrected JSON."}]
      rounds.append(rnd)
    result["answers"][name] = {"rounds": rounds}
    print(f"{name}: " + ", ".join("ok" if r["error"] is None else "INVALID" for r in rounds))
  os.makedirs(os.path.dirname(out), exist_ok=True)
  with open(out, "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2, ensure_ascii=False)
  print(f"Wrote {out} | estimated cost ${usage.run_cost:.4f}")


def check_rate(argv):
  if len(argv) != 1:
    sys.exit(__doc__)
  res = load_json(argv[0])
  links = {l["link_id"]: l for l in load_links()}
  key = load_json(os.path.join(HERE, "seed_key.json"))
  print(f"{res['checkpoint']} (step {res['step']}, {res['time']}) form {res['form_version']}")
  for name, ans in res["answers"].items():
    good = [r["ratings"] for r in ans["rounds"] if r["error"] is None]
    if not good:
      print(f"\n{name}: no valid round")
      continue
    mean = {i: sum(r[i][0] for r in good) / len(good) for i in good[0]}
    sure = {i: sum(r[i][1] for r in good) / len(good) for i in good[0]}
    noise = ""
    if len(good) > 1:
      diffs = [abs(good[0][i][0] - good[1][i][0]) for i in good[0]]
      noise = (f" | repeat: {sum(d == 0 for d in diffs)}/{len(diffs)} identical, "
               f"mean abs diff {sum(diffs) / len(diffs):.2f}")
    seeds = key.get(name, [])
    status = seeds[0]["status"] if seeds else "no key"
    print(f"\n{name} [{status}]{noise}")
    top = sorted(mean, key=lambda i: -mean[i])[:5]
    print("  most believed: " + "; ".join(
      f"{links[i]['cause']}->{links[i]['effect']} {mean[i]:.1f}" for i in top))
    for seed in seeds:
      ids = [i for i, l in links.items()
             if compare({"cause": {"topic": l["cause"], "trend": l["cause_trend"]},
                         "effect": {"topic": l["effect"], "trend": l["effect_trend"]}}, seed) == "exact"]
      if not ids:
        print(f"  seed {seed['cause']['topic']}->{seed['effect']['topic']}: no matching candidate link")
      for i in ids:
        others = [mean[j] for j in mean if j not in ids]
        rank = 1 + sum(m > mean[i] for m in mean.values())
        print(f"  SEED link {i} {links[i]['cause']}->{links[i]['effect']}: belief {mean[i]:.1f}, "
              f"sure {sure[i]:.1f}, rank {rank} of {len(mean)} (other links average {sum(others) / len(others):.1f})")


def direction_pairs(links):
  """Distinct (cause, effect) pairs, asked as 'if the cause goes MORE, what
  happens to the effect?'. Links that differ only in trend merge into one pair."""
  pairs, seen = [], set()
  for l in links:
    key = (l["cause"], l["effect"])
    if key in seen:
      continue
    seen.add(key)
    pairs.append({"id": len(pairs) + 1, "cause": l["cause"], "effect": l["effect"]})
  return pairs


def direction_prompt(name, scratch, when, mem, topics, pairs):
  names = {t["id"]: t["name"] for t in topics}
  topic_lines = "\n".join(f"- {t['name']}: {t['definition']}" for t in topics)
  items = "\n".join(f"{p['id']}) If [{names[p['cause']]}] goes MORE, what happens to [{names[p['effect']]}]?"
                    for p in pairs)
  user = (f"Here is what you remember:\n{mem}\n\nIt is now {when}.\n\n"
          f"Topics:\n{topic_lines}\n\nQuestions:\n{items}\n\n"
          f"Task: answer every numbered question from YOUR own point of view, using your "
          f"situation, your memories and what you have heard. Choose one of: "
          f"\"more\" (the second thing goes up), \"less\" (it goes down), \"no_effect\" "
          f"(you think they are not connected), or \"dont_know\" (you have no idea). Do not "
          f"guess to be agreeable: pick \"dont_know\" when you truly do not know. Also say "
          f"how sure you are, from 1 (not sure) to 5 (completely sure).\n\n"
          f"Return only JSON in this form:\n"
          f'{{"answers": [{{"id": 1, "effect": "more", "sure": 1}}, ...]}}')
  return identity_text(name, scratch), user


def validate_direction(obj, pairs):
  ids = {p["id"] for p in pairs}
  rows = obj.get("answers") if isinstance(obj, dict) else None
  if not isinstance(rows, list):
    return "need an 'answers' list"
  seen = set()
  for r in rows:
    try:
      ok = (int(r["id"]) in ids and r["effect"] in ("more", "less", "no_effect", "dont_know")
            and 1 <= int(r["sure"]) <= 5)
      seen.add(int(r["id"]))
    except (KeyError, TypeError, ValueError):
      ok = False
    if not ok:
      return "each answer needs a listed id, effect more/less/no_effect/dont_know, and sure 1-5"
  if seen != ids or len(rows) != len(ids):
    return f"need exactly one answer for each of the {len(ids)} questions"
  return None


def choose(argv):
  args = argv[:]
  opts = {"--residents": None, "--temperature": "0", "--max-usd": "0.5", "--repeat": "1"}
  for k in opts:
    if k in args:
      i = args.index(k)
      opts[k] = args[i + 1]
      args = args[:i] + args[i + 2:]
  if len(args) != 2:
    sys.exit(__doc__)
  ckpt, out = os.path.abspath(args[0]), os.path.abspath(args[1])
  if out == STORAGE or out.startswith(STORAGE + os.sep):
    sys.exit("Refusing to write inside storage. Pick an output path elsewhere.")
  meta = load_json(os.path.join(ckpt, "reverie", "meta.json"))
  names = [n.strip() for n in opts["--residents"].split(",")] if opts["--residents"] \
          else meta["persona_names"]
  topics, pairs = load_json(os.path.join(HERE, "topics.json")), direction_pairs(load_links())
  sys.path.insert(0, BACKEND)
  os.chdir(BACKEND)
  from llm import usage
  from llm.client import chat_completion, extract_json_output
  usage.context.update(sim="belief-form", source="belief_form_choose", step=meta["step"], persona=None)
  result = {"form_version": DIRECTION_VERSION, "checkpoint": os.path.basename(ckpt),
            "step": meta["step"], "time": meta["curr_time"],
            "temperature": float(opts["--temperature"]), "pairs": pairs, "answers": {}}
  for name in names:
    pdir = os.path.join(ckpt, "personas", name)
    scratch = load_json(os.path.join(pdir, "bootstrap_memory", "scratch.json"))
    system, user = direction_prompt(name, scratch, meta["curr_time"], memories(pdir), topics, pairs)
    rounds = []
    for _ in range(int(opts["--repeat"])):
      if usage.run_cost >= float(opts["--max-usd"]):
        print(f"Stopped: reached --max-usd {opts['--max-usd']}.")
        break
      usage.context["persona"] = name
      messages = [{"role": "system", "content": system}, {"role": "user", "content": user}]
      rnd = {"attempts": 0, "error": None}
      for attempt in (1, 2):
        rnd["attempts"] = attempt
        raw = chat_completion(messages, temperature=float(opts["--temperature"]), max_tokens=1500)
        try:
          parsed = extract_json_output(raw)
          parsed = parsed if isinstance(parsed, dict) else json.loads(raw)
        except (ValueError, TypeError):
          parsed = {}
        error = validate_direction(parsed, pairs)
        if error is None:
          rnd.update(answers={str(int(r["id"])): [r["effect"], int(r["sure"])] for r in parsed["answers"]}, error=None)
          break
        rnd.update(error=error, raw=raw)
        messages += [{"role": "assistant", "content": raw or ""},
                     {"role": "user", "content": f"That was not valid: {error}. Return only the corrected JSON."}]
      rounds.append(rnd)
    result["answers"][name] = {"rounds": rounds}
    print(f"{name}: " + ", ".join("ok" if r["error"] is None else "INVALID" for r in rounds))
  os.makedirs(os.path.dirname(out), exist_ok=True)
  with open(out, "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2, ensure_ascii=False)
  print(f"Wrote {out} | estimated cost ${usage.run_cost:.4f}")


def check_choose(argv):
  if len(argv) != 1:
    sys.exit(__doc__)
  res = load_json(argv[0])
  pairs = {str(p["id"]): p for p in res["pairs"]}
  key = load_json(os.path.join(HERE, "seed_key.json"))
  print(f"{res['checkpoint']} (step {res['step']}, {res['time']}) form {res['form_version']}")
  for name, ans in res["answers"].items():
    good = [r["answers"] for r in ans["rounds"] if r["error"] is None]
    if not good:
      print(f"\n{name}: no valid round")
      continue
    first = good[0]
    kinds = {k: sum(1 for v in first.values() if v[0] == k) for k in ("more", "less", "no_effect", "dont_know")}
    stable = ""
    if len(good) > 1:
      same = sum(good[0][i][0] == good[1][i][0] for i in good[0])
      stable = f" | repeat: {same}/{len(good[0])} same direction"
    seeds = key.get(name, [])
    print(f"\n{name} [{seeds[0]['status'] if seeds else 'no key'}]{stable} | answers: {kinds}")
    for seed in seeds:
      want = seed["effect"]["trend"]
      want = want if isinstance(want, list) else [want]
      for i, p in pairs.items():
        if p["cause"] == seed["cause"]["topic"] and p["effect"] in (seed["effect"]["topic"] if isinstance(seed["effect"]["topic"], list) else [seed["effect"]["topic"]]):
          picks = [g[i] for g in good]
          verdict = "HIT" if all(x[0] in want for x in picks) else ("PARTLY" if any(x[0] in want for x in picks) else "MISS")
          print(f"  SEED {p['cause']}->{p['effect']} wants {'/'.join(want)}: answered {', '.join(x[0] + ' (sure ' + str(x[1]) + ')' for x in picks)} => {verdict}")


if __name__ == "__main__":
  commands = {"ask": ask, "check": check, "rate": rate, "check-rate": check_rate,
              "choose": choose, "check-choose": check_choose}
  if len(sys.argv) < 2 or sys.argv[1] not in commands:
    sys.exit(__doc__)
  commands[sys.argv[1]](sys.argv[2:])
