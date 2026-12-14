"""Run one or more stance prompt templates over stance_cases.py against a live model.

It calls the real run_gpt_prompt_datacenter_stance (same wrapper, same parser, same
temperature 0, same retries) and only swaps which template file is read, so what is
measured is what the probe would do.

  python run_stance_cases.py --backend <repo>/reverie/backend_server ^
      --templates datacenter_stance_rubric_v1 datacenter_stance_rubric_v2 ^
      --model gpt-4o-mini --key-from <path to a utils.py that holds openai_api_key>

The key is read into memory only (OPENAI_API_KEY wins over --key-from); nothing is
written. Cost is printed at the end. Use --no-shift to skip the +1 hour repeat.
"""
import argparse
import collections
import datetime
import json
import os
import re
import sys
from types import SimpleNamespace as NS
from unittest.mock import patch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from stance_cases import CASES, NOW  # noqa: E402

TEMPLATE_DIR = "persona/prompt_template/v3_ChatGPT"
MARKERS = re.compile(r"markers:\s*(none|[a-e](?:\s*[,;]?\s*[a-e])*)", re.I)
PRICE_PER_M = {"gpt-4o-mini": (0.15, 0.60), "gpt-4o": (2.50, 10.00)}  # USD in / out, for the estimate only


def side(category):
  if category is None:
    return "none"
  return "opp" if "opposition" in category else "sup" if "support" in category else "mid"


def formula(category, markers, bands):
  low, high = next((lo, hi) for name, lo, hi in bands if name == category)
  step = round(markers * (high - low) / 5 + 1e-9)
  if "support" in category:
    return low + step
  return high - step if "opposition" in category else 50


def main():
  ap = argparse.ArgumentParser()
  ap.add_argument("--backend", required=True)
  ap.add_argument("--templates", nargs="+", required=True)
  ap.add_argument("--model", default="gpt-4o-mini")
  ap.add_argument("--key-from", default="")
  ap.add_argument("--no-shift", action="store_true")
  ap.add_argument("--only", nargs="*", default=[])
  ap.add_argument("--cases", choices=["main", "holdout"], default="main")
  ap.add_argument("--rationale-first", action="store_true",
                  help="test-only: reorder the wrapper's example JSON so the rationale precedes the verdict")
  ap.add_argument("--out", default="")
  args = ap.parse_args()

  backend = os.path.abspath(args.backend)
  os.chdir(backend)
  sys.path.insert(0, backend)
  from persona.prompt_template import gpt_structure, run_gpt_prompt as prompts
  from llm import client

  key = os.environ.get("OPENAI_API_KEY", "")
  if not key and args.key_from:
    m = re.search(r"^openai_api_key\s*=\s*[\"']([^\"']+)[\"']",
                  open(args.key_from, encoding="utf-8").read(), re.M)
    key = m.group(1) if m else ""
  if key:
    client.openai_api_key = key
  gpt_structure.chat_model = args.model
  prompts.debug = False
  if args.rationale_first:
    real_safe = prompts.ChatGPT_safe_generate_response

    def reordered(prompt, example_output, special_instruction, *rest, **kw):
      example = {k: example_output[k] for k in ("rationale", "category", "score", "conditions")}
      special = ("The output field must be an object with rationale, category, score, and conditions, in that "
                 "order. Write the rationale first, then select the category, then an integer in its band; use "
                 "null for both category and score only when unmeasurable.")
      return real_safe(prompt, example, special, *rest, **kw)
    prompts.ChatGPT_safe_generate_response = reordered

  real_generate = gpt_structure.generate_prompt
  if args.cases == "holdout":
    from stance_cases_holdout import CASES as chosen
  else:
    chosen = CASES
  cases = [c for c in chosen if not args.only or c["id"] in args.only]
  shifts = [0] if args.no_shift else [0, 1]
  chars_in = collections.Counter()
  calls = collections.Counter()

  def rate(case, template, shift):
    path = f"{TEMPLATE_DIR}/{template}.txt"
    persona = NS(scratch=NS(name=case["name"], age=case["age"],
                            curr_time=datetime.datetime(*NOW) + datetime.timedelta(hours=shift)))
    with patch.object(prompts, "generate_prompt", lambda inp, _p: real_generate(inp, path)):
      result, diag = prompts.run_gpt_prompt_datacenter_stance(persona, case["evidence"], with_metadata=True)
    chars_in[template] += len(diag[1])
    calls[template] += 1
    return result

  rows = []
  for case in cases:
    for template in args.templates:
      for shift in shifts:
        r = rate(case, template, shift)
        rows.append({"case": case["id"], "template": template, "shift": shift, "best": case["best"],
                     "ok": case["ok"], "category": r["category"], "score": r["score"],
                     "withheld": r["withheld"], "rationale": r["rationale"], "conditions": r["conditions"]})
        print(f'{case["id"]:32} {template[-14:]:>14} +{shift}h  {str(r["category"]):24} {str(r["score"]):>4}', flush=True)

  by = collections.defaultdict(list)
  for row in rows:
    by[row["template"]].append(row)

  def verdict(row):
    if row["withheld"] == "evaluator_invalid":
      return "invalid"
    if row["category"] in row["best"]:
      return "exact"
    if row["category"] in row["ok"]:
      return "near"
    expected = {side(c) for c in row["best"] + row["ok"]}
    return "wrong_side" if side(row["category"]) not in expected else "off"

  print("\n=== SUMMARY (+0h reading unless noted) ===")
  summary = {}
  for template, rs in by.items():
    base = [r for r in rs if r["shift"] == 0]
    v = collections.Counter(verdict(r) for r in base)
    scored = [r["score"] for r in base if r["score"] is not None]
    abst_cases = [r for r in base if None in r["best"]]
    abst_ok = sum(r["category"] is None and r["withheld"] == "abstained" for r in abst_cases)
    false_abst = sum(r["category"] is None and None not in r["best"] for r in base)
    fid_n = fid_ok = 0
    for r in base:
      m = MARKERS.search(r["rationale"] or "")
      if m and r["score"] is not None:
        letters = m.group(1).lower()
        n = 0 if letters == "none" else len(re.findall(r"[a-e]", letters))
        fid_n += 1
        fid_ok += formula(r["category"], n, prompts.STANCE_BANDS) == r["score"]
    stable = moved = []
    if not args.no_shift:
      pairs = {}
      for r in rs:
        pairs.setdefault(r["case"], {})[r["shift"]] = r
      stable = [p[0]["category"] == p[1]["category"] for p in pairs.values() if len(p) == 2]
      moved = [abs(p[0]["score"] - p[1]["score"]) for p in pairs.values()
               if len(p) == 2 and p[0]["score"] is not None and p[1]["score"] is not None]
    s = {"n": len(base), **{k: v.get(k, 0) for k in ("exact", "near", "off", "wrong_side", "invalid")},
         "abstain_correct": f"{abst_ok}/{len(abst_cases)}", "false_abstentions": false_abst,
         "distinct_scores": len(set(scored)),
         "pct_multiple_of_5": round(100 * sum(x % 5 == 0 for x in scored) / len(scored)) if scored else None,
         "markers_formula_matches": f"{fid_ok}/{fid_n}" if fid_n else "n/a",
         "same_category_after_1h": f"{sum(stable)}/{len(stable)}" if stable else "n/a",
         "mean_score_move_after_1h": round(sum(moved) / len(moved), 1) if moved else "n/a"}
    summary[template] = s
    print(f"\n{template}")
    for k, val in s.items():
      print(f"  {k:26} {val}")

  print("\n=== MISSES (exact answer not given) ===")
  for row in rows:
    if row["shift"] == 0 and verdict(row) not in ("exact",):
      print(f'[{verdict(row)}] {row["case"]} / {row["template"][-14:]}: got {row["category"]} {row["score"]}, '
            f'want {row["best"]}{" ok " + str(row["ok"]) if row["ok"] else ""}\n    {row["rationale"][:260]}')

  tin = sum(chars_in.values()) / 4
  pin, pout = PRICE_PER_M.get(args.model, (0, 0))
  print(f"\ncalls: {sum(calls.values())}  approx input tokens: {int(tin)}  "
        f"approx cost: ${tin / 1e6 * pin + sum(calls.values()) * 150 / 1e6 * pout:.3f} (estimate)")

  out = args.out or os.path.join(HERE, f"results_{args.model}_{datetime.datetime.now():%Y%m%d_%H%M%S}.json")
  json.dump({"model": args.model, "summary": summary, "rows": rows}, open(out, "w", encoding="utf-8"), indent=1)
  print("saved", out)


if __name__ == "__main__":
  main()
