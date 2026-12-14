#!/usr/bin/env python3
"""
Ask the direction form (v4) of all 12 residents, twice each, at every saved
checkpoint of the 5-day run. Answers go to experiment_plan/belief_answers/all12/.
Finished checkpoints are skipped, so it is safe to run again after an interruption.
Run from the project root with the project's venv.
"""
import os
import re
import subprocess
import sys
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
STORAGE = os.path.join(ROOT, "environment", "frontend_server", "storage")
FORM = os.path.join(ROOT, "experiment_plan", "belief_form", "belief_form.py")
OUT = os.path.join(ROOT, "experiment_plan", "belief_answers", "all12")

checkpoints = []
for name in os.listdir(STORAGE):
  m = re.match(r"stg-week-n12-seed1-(?:a|a2|b|c)-ckpt-(\d+)$", name)
  if m:
    checkpoints.append((int(m.group(1)), name))
checkpoints.sort()
print(f"{len(checkpoints)} checkpoints found", flush=True)

for step, name in checkpoints:
  out = os.path.join(OUT, f"choose_v4_step{step:06d}_all12.json")
  if os.path.exists(out):
    print(f"step {step:6}: already done", flush=True)
    continue
  t0 = time.time()
  result = subprocess.run(
    [sys.executable, FORM, "choose", os.path.join(STORAGE, name), out, "--repeat", "2", "--max-usd", "0.5"],
    capture_output=True, text=True, encoding="utf-8", errors="replace")
  wrote = [l for l in result.stdout.splitlines() if l.startswith("Wrote")]
  bad = [l for l in result.stdout.splitlines() if "INVALID" in l]
  status = "ok" if result.returncode == 0 and os.path.exists(out) and not bad else "PROBLEM"
  print(f"step {step:6}: {status} in {time.time() - t0:.0f}s | {wrote[0].split('|')[-1].strip() if wrote else result.stderr[-200:]}"
        f"{' | invalid: ' + '; '.join(bad) if bad else ''}", flush=True)
print("ALL DONE", flush=True)
