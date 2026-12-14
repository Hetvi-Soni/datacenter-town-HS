#!/usr/bin/env python3
"""
BeliefMiner-style scoring of the direction-form answers (Salim, Hoque, Mueller, CSCW 2024).

For every checkpoint:
  crowd score  cr  0-3 from how many of the 12 residents endorse an edge (cause MORE -> effect more/less)
  credibility  cs  0-3 per edge from the credibility sheet (edges not on the sheet score 0, as in the paper)
  discrepancy  e = cs - cr   (negative = residents believe it more than the sheet supports: "misinformed";
                              positive = residents miss a supported link: "oblivious")
  ANC          average network credibility per resident: mean cs of the edges that resident endorses

  python experiment_plan/belief_form/belief_score.py [credibility.csv]
The default sheet is credibility_provisional.csv (AI-drafted, NOT expert scores). Pass the team's agreed sheet
(column agreed_0to3) to rerun on real scores. Writes CSVs and an HTML report; read-only on all run data.
"""
import collections
import csv
import glob
import json
import math
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
ANS = os.path.join(ROOT, "experiment_plan", "belief_answers", "all12")
CRED = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "credibility_provisional.csv")
PROVISIONAL = os.path.basename(CRED).startswith("credibility_provisional")
HTML = os.path.join(os.environ.get("TEMP", HERE), "persona_build", "bm_report.html")

data = {}
for f in glob.glob(os.path.join(ANS, "choose_v4_step*_all12.json")):
  d = json.load(open(f, encoding="utf-8"))
  data[d["step"]] = d
steps = sorted(data)
names = list(data[0]["answers"])
pairs = {str(p["id"]): p for p in data[0]["pairs"]}
topics = {t["id"]: t["name"] for t in json.load(open(os.path.join(HERE, "topics.json"), encoding="utf-8"))}
flip = {"more": "less", "less": "more"}

cs = {}
col = "agreed_0to3" if not PROVISIONAL else "provisional_0to3"
for r in csv.DictReader(open(CRED, encoding="utf-8")):
  score = r.get(col, "")
  if score == "":
    continue
  direction = r["effect_trend"] if r["cause_trend"] == "more" else flip[r["effect_trend"]]
  cs[(r["cause"], r["effect"], direction)] = int(score)


def stable(step, name, pid):
  ds = {r["answers"][pid][0] for r in data[step]["answers"][name]["rounds"] if r["error"] is None}
  return next(iter(ds)) if len(ds) == 1 else None


def crowd_bin(v):
  return 0 if v == 0 else 1 if v <= 3 else 2 if v <= 8 else 3


EDGES = [(p["cause"], p["effect"], d) for p in pairs.values() for d in ("more", "less")]
pid_of = {(p["cause"], p["effect"]): i for i, p in pairs.items()}
rows, per_res = [], collections.defaultdict(dict)
detail = {}
for s in steps:
  votes = collections.Counter()
  endorsed = collections.defaultdict(list)
  for n in names:
    for i, p in pairs.items():
      d = stable(s, n, i)
      if d in ("more", "less"):
        key = (p["cause"], p["effect"], d)
        votes[key] += 1
        endorsed[n].append(key)
  anc = {n: statistics.mean(cs.get(k, 0) for k in endorsed[n]) for n in names if endorsed[n]}
  per_res[s] = anc
  total = sum(len(v) for v in endorsed.values())
  listed = sum(1 for v in endorsed.values() for k in v if k in cs)
  edges = {}
  for k in EDGES:
    cr = crowd_bin(votes[k]); c = cs.get(k, 0)
    edges[k] = {"votes": votes[k], "cr": cr, "cs": c, "e": c - cr}
  detail[s] = edges
  mis = sum(1 for x in edges.values() if x["votes"] >= 4 and x["e"] < 0)
  cor = sum(1 for x in edges.values() if x["votes"] >= 4 and x["e"] == 0)
  obl = sum(1 for x in edges.values() if x["cs"] >= 2 and x["e"] > 0)
  rows.append({"step": s, "mean_anc": round(statistics.mean(anc.values()), 3), "misinformed": mis, "correct": cor,
               "oblivious": obl, "coverage_pct": round(100 * listed / total) if total else 0})

with open(os.path.join(ANS, "beliefminer_scores_by_checkpoint.csv"), "w", newline="", encoding="utf-8") as f:
  w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
with open(os.path.join(ANS, "beliefminer_anc_by_resident.csv"), "w", newline="", encoding="utf-8") as f:
  w = csv.writer(f); w.writerow(["step"] + names)
  for s in steps:
    w.writerow([s] + [round(per_res[s].get(n, float("nan")), 3) for n in names])

pv = {r["resident"]: r for r in csv.DictReader(open(os.path.join(ROOT, "experiment_plan", "persona_variables.csv"), encoding="utf-8"))}
EV_AFTER = {12960: "1", 15120: "2", 21600: "3", 23760: "4", 30240: "5", 32400: "6", 38880: "7", 41040: "8"}

# ---------- charts ----------
def anc_chart():
  W, H, L, B = 640, 220, 38, 30
  x = lambda k: L + (W - L - 10) * k / (len(steps) - 1)
  LO, HI = 1.5, 2.6
  y = lambda v: H - B - (H - B - 14) * (v - LO) / (HI - LO)
  out = [f'<svg viewBox="0 0 {W} {H}" width="100%" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Arial">']
  for t in (1.5, 2.0, 2.5):
    out.append(f'<line x1="{L}" y1="{y(t):.0f}" x2="{W-10}" y2="{y(t):.0f}" stroke="#ddd"/><text x="{L-6}" y="{y(t)+4:.0f}" text-anchor="end" font-size="10" fill="#555">{t}</text>')
  for n in names:
    pts = " ".join(f"{x(k):.0f},{y(per_res[s][n]):.0f}" for k, s in enumerate(steps) if n in per_res[s])
    out.append(f'<polyline points="{pts}" fill="none" stroke="#b9c4d6" stroke-width="1"/>')
  pts = " ".join(f"{x(k):.0f},{y(r['mean_anc']):.0f}" for k, r in enumerate(rows))
  out.append(f'<polyline points="{pts}" fill="none" stroke="#1f3a6e" stroke-width="2.6"/>')
  for k, s in enumerate(steps):
    if s in EV_AFTER:
      out.append(f'<line x1="{x(k):.0f}" y1="14" x2="{x(k):.0f}" y2="{H-B}" stroke="#c0392b" stroke-dasharray="3 3"/><text x="{x(k):.0f}" y="11" text-anchor="middle" font-size="10" font-weight="700" fill="#c0392b">{EV_AFTER[s]}</text>')
  out.append(f'<text x="{L}" y="{H-8}" font-size="10" fill="#555">step 0</text><text x="{W-10}" y="{H-8}" text-anchor="end" font-size="10" fill="#555">step 43,200</text></svg>')
  return "".join(out)


COL = {-3: "#c0392b", -2: "#e08a1e", -1: "#e6c229", 0: "#8d96a6", 1: "#8fc1e3", 2: "#4a90c9", 3: "#1f5fa8"}
ORDER = ["datacenter_built", "temporary_jobs", "permanent_jobs", "tax_revenue", "public_services_funding", "property_values",
         "noise_and_traffic", "local_business_sales", "worker_hours", "electricity_bills", "grid_reliability", "emissions",
         "well_water_level", "trust_in_company", "residents_say"]


def network(step, title):
  S = 640; c = S / 2; R = 185
  pos = {t: (c + R * math.cos(2 * math.pi * k / len(ORDER) - math.pi / 2), c + 6 + R * math.sin(2 * math.pi * k / len(ORDER) - math.pi / 2)) for k, t in enumerate(ORDER)}
  out = [f'<svg viewBox="0 0 {S} {S+10}" width="100%" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Arial"><defs>']
  for e, colr in COL.items():
    out.append(f'<marker id="a{e+3}_{step}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{colr}"/></marker>')
  out.append('</defs>')
  out.append(f'<text x="{c}" y="16" text-anchor="middle" font-size="13" font-weight="700" fill="#1f3a6e">{title}</text>')
  for (cause, effect, d), x in detail[step].items():
    if x["votes"] >= 4 or (x["cs"] >= 2 and x["e"] > 0):
      (x1, y1), (x2, y2) = pos[cause], pos[effect]
      dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L
      sx, sy, ex, ey = x1 + ux * 17, y1 + uy * 17, x2 - ux * 21, y2 - uy * 21
      dash = ' stroke-dasharray="6 4"' if d == "less" else ""
      out.append(f'<line x1="{sx:.0f}" y1="{sy:.0f}" x2="{ex:.0f}" y2="{ey:.0f}" stroke="{COL[max(-3, min(3, x["e"]))]}" stroke-width="{1.2 + x["votes"] * 0.35:.1f}"{dash} stroke-opacity="0.85" marker-end="url(#a{max(-3, min(3, x["e"]))+3}_{step})"/>')
  for t, (x, y) in pos.items():
    out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="15" fill="#fff" stroke="#1f3a6e" stroke-width="1.6"/>')
    ang = math.atan2(y - c - 6, x - c); lx, ly = x + 22 * math.cos(ang), y + 22 * math.sin(ang)
    anchor = "middle" if abs(math.cos(ang)) < 0.35 else ("start" if math.cos(ang) > 0 else "end")
    out.append(f'<text x="{lx:.0f}" y="{ly+3:.0f}" text-anchor="{anchor}" font-size="9" fill="#222">{topics[t]}</text>')
  out.append('</svg>')
  return "".join(out)


first, last = steps[0], steps[-1]
def edge_table(step, kind):
  items = [(k, v) for k, v in detail[step].items() if (kind == "mis" and v["votes"] >= 4 and v["e"] < 0) or (kind == "obl" and v["cs"] >= 2 and v["e"] > 0)]
  items.sort(key=lambda kv: (kv[1]["e"] if kind == "mis" else -kv[1]["e"], -kv[1]["votes"]))
  out = ""
  for (c, e, d), v in items[:7]:
    out += f"<tr><td>{topics[c]} MORE &rarr; {topics[e]} {d.upper()}</td><td>{v['votes']}/12</td><td>{v['cr']}</td><td>{v['cs']}</td><td>{v['e']:+d}</td></tr>"
  return out or "<tr><td colspan='5'>none</td></tr>"

res_rows = ""
for n in names:
  a0, a5 = per_res[first].get(n), per_res[last].get(n)
  res_rows += f"<tr><td>{n}</td><td>{pv[n]['group']}</td><td>{pv[n]['expected_effect']}</td><td>{a0:.2f}</td><td>{a5:.2f}</td><td>{a5-a0:+.2f}</td></tr>"
def gmean(key, val, s): return statistics.mean(per_res[s][n] for n in names if pv[n][key] == val)
grp = "".join(f"<tr><td>{lab}</td><td>{gmean(k, v, first):.2f}</td><td>{gmean(k, v, last):.2f}</td></tr>" for lab, k, v in
              [("May benefit (5)", "expected_effect", "benefit"), ("Uncertain (2)", "expected_effect", "uncertain"), ("May lose (5)", "expected_effect", "lose"),
               ("Original 8", "group", "original8"), ("New 4", "group", "new4")])
r0, r5 = rows[0], rows[-1]
banner = ("<div class='warn'><b>PROVISIONAL.</b> The credibility scores behind every number on these pages were drafted by an AI assistant from the scenario facts, "
          "one rationale per link. They are <b>not</b> expert scores. BeliefMiner needs at least three independent experts who then agree a score for each link. "
          "The pipeline is finished; when the team returns a real sheet, rerun it and every figure updates.</div>") if PROVISIONAL else ""

html = f"""<!doctype html><html><head><meta charset="utf-8"><title>BeliefMiner scoring</title><style>
@page {{ size: Letter; margin: 10mm 11mm; }} body {{ font-family:'Segoe UI',Calibri,Arial,sans-serif; font-size:8.5pt; color:#1b1b1b; line-height:1.3; }}
h1 {{ font-size:15pt; color:#1f3a6e; margin:0; }} h2 {{ break-after:avoid; font-size:10pt; color:#1f3a6e; border-bottom:1.2px solid #1f3a6e; margin:8px 0 3px; }}
.sub {{ color:#666; font-size:7.9pt; margin-bottom:3px; }} table {{ border-collapse:collapse; width:100%; font-size:7.6pt; margin:2px 0 4px; }} tr {{ page-break-inside:avoid; }}
th,td {{ border:1px solid #bbb; padding:2px 4px; text-align:left; vertical-align:top; }} th {{ background:#1f3a6e; color:#fff; }}
ul {{ margin:1px 0 2px 14px; padding:0; }} .box {{ border:1px solid #cfd6e6; background:#f6f8fc; padding:3px 6px; margin:3px 0; }}
.warn {{ border:1px solid #e3c36b; background:#fff8e1; padding:3px 6px; margin:3px 0; }} .two {{ display:flex; gap:8px; }} .two > div {{ flex:1; }}
.lg span {{ display:inline-block; width:14px; height:8px; margin:0 3px 0 8px; vertical-align:middle; }}
</style></head><body>
<h1>BeliefMiner scoring of the 29 checkpoints</h1>
<div class="sub">Method: Salim, Hoque, Mueller, CSCW 2024 | 12 residents &times; 29 checkpoints | direction answers from questionnaire v4 | credibility sheet: {os.path.basename(CRED)}</div>
{banner}
<h2>1. How it maps to the paper</h2>
<ul>
<li><b>Edges.</b> Each question is &ldquo;if A goes MORE, what happens to B?&rdquo;. A resident who answers more or less (both asks agree) endorses the edge A &rarr; B (more or less).</li>
<li><b>Crowd score (0 to 3)</b> from the number of residents endorsing an edge: 0 votes = 0, 1 to 3 = 1, 4 to 8 = 2, 9 to 12 = 3. (Fixed bins, our choice; the paper bins a long-tailed vote count by frequency.)</li>
<li><b>Credibility (0 to 3)</b> from the sheet; an edge missing from the sheet scores 0, as in the paper. <b>Discrepancy e = credibility &minus; crowd.</b> Negative: residents believe it more than the sheet supports (<i>misinformed</i>). Positive: a supported link the residents miss (<i>oblivious</i>).</li>
<li><b>Average network credibility (ANC)</b> per resident: the mean credibility of the edges that resident endorses. Coverage of the sheet: {r0['coverage_pct']}% of endorsements at step 0 and {r5['coverage_pct']}% at step 43,200 fall on a listed link.</li>
</ul>
<h2>2. Average network credibility over time</h2>
{anc_chart()}
<div class="sub">Axis zoomed to 1.5 to 2.6 (full scale is 0 to 3). Dark line = mean over the 12 residents; pale lines = each resident; red dashed lines = first checkpoint after each event (1 to 8). Higher means residents endorse better-supported links.</div>
<ul><li>Mean ANC: <b>{r0['mean_anc']:.2f}</b> at step 0, <b>{r5['mean_anc']:.2f}</b> at step 43,200; range over the run {min(r['mean_anc'] for r in rows):.2f} to {max(r['mean_anc'] for r in rows):.2f}. Misinformed edges: {r0['misinformed']} at step 0, {r5['misinformed']} at the end. Oblivious edges: {r0['oblivious']} and {r5['oblivious']}.</li></ul>
<h2>3. Discrepancy networks, start and end of the run</h2>
<div class="lg"><span style="background:#c0392b"></span>&minus;3<span style="background:#e08a1e"></span>&minus;2<span style="background:#e6c229"></span>&minus;1 misinformed<span style="background:#8d96a6"></span>0 agree<span style="background:#8fc1e3"></span>+1<span style="background:#4a90c9"></span>+2<span style="background:#1f5fa8"></span>+3 oblivious &nbsp; | solid = effect MORE, dashed = effect LESS, thickness = votes</div>
<div class="two"><div>{network(first, "Step 0 (day 1, before anything happens)")}</div><div>{network(last, "Step 43,200 (end of day 5)")}</div></div>
<div class="sub">Edges shown: 4 or more of the 12 residents endorse them, plus supported links (credibility 2 or 3) the residents miss.</div>
<h2>4. Which links are illusions at the end of the run</h2>
<div class="two"><div><b>Misinformed (residents above the sheet)</b><table><tr><th>Edge</th><th>Votes</th><th>Crowd</th><th>Cred.</th><th>e</th></tr>{edge_table(last, "mis")}</table></div>
<div><b>Oblivious (supported, residents miss it)</b><table><tr><th>Edge</th><th>Votes</th><th>Crowd</th><th>Cred.</th><th>e</th></tr>{edge_table(last, "obl")}</table></div></div>
<h2>5. Who and which groups</h2>
<div class="two"><div><table><tr><th>Resident</th><th>Group</th><th>Expected effect</th><th>ANC day 1</th><th>ANC day 5</th><th>Change</th></tr>{res_rows}</table></div>
<div><table><tr><th>Group (mean ANC)</th><th>Step 0</th><th>Step 43,200</th></tr>{grp}</table>
<div class="box"><b>Read with care.</b> ANC compares residents with our own sheet, not with real experts, and the sheet covers only 25 links. Differences of a few hundredths are within noise (the repeat asks differ on about 3% of answers). Use the pipeline and the shape of the curves, not single values.</div></div></div>
</body></html>"""
os.makedirs(os.path.dirname(HTML), exist_ok=True)
open(HTML, "w", encoding="utf-8").write(html)
print("html:", HTML)
print("mean ANC step 0:", r0["mean_anc"], "| step 43,200:", r5["mean_anc"], "| coverage %:", r0["coverage_pct"], r5["coverage_pct"])
print("misinformed/oblivious/correct at step 0:", r0["misinformed"], r0["oblivious"], r0["correct"], "| at end:", r5["misinformed"], r5["oblivious"], r5["correct"])
print("ANC range:", min(r["mean_anc"] for r in rows), max(r["mean_anc"] for r in rows))

