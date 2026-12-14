#!/usr/bin/env python3
"""
Facts for the discussion about memory handling, from our own branch and data.
Read-only. Run from the project root:
  .venv\\Scripts\\python.exe experiment_plan\\check_memory_claims.py
"""
import csv
import json
import os
import re
import subprocess

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
STORAGE = os.path.join(ROOT, "environment", "frontend_server", "storage")
LOG = os.path.join(ROOT, "reverie", "backend_server", "logs", "datacenter-town.log")
FINAL = os.path.join(STORAGE, "stg-week-n12-seed1-c-ckpt-043200", "personas")
NAMES = ["Maya Okonkwo", "Luis Hernandez", "Denise Brooks", "Rachel Nguyen", "Tom Whitaker",
         "Aisha Rahman", "Marcus Williams", "Elena Chen", "Caleb Rivera", "Daniel Kim",
         "Nora Wadia", "Sofia Alvarez"]


def git(*args):
  return subprocess.run(["git", "-C", ROOT, *args], capture_output=True, text=True,
                        encoding="utf-8").stdout


print("1. Did our branch change the memory code? (persona code, our branch vs main)")
stat = git("diff", "--stat", "origin/main...feature/12-residents", "--", "reverie/backend_server/persona")
print(stat.rstrip() or "   no changes")
memory_files = [f for f in git("diff", "--name-only", "origin/main...feature/12-residents",
                               "--", "reverie/backend_server/persona").split()
                if re.search(r"retrieve|reflect|associative_memory", f)]
print(f"   retrieval / reflection / memory-storage files changed by us: {memory_files or 'none'}\n")

print("2. How many variables does each resident's scratch.json hold?")
counts = {}
for n in NAMES:
  path = os.path.join(STORAGE, "base_the_ville_datacenter_n12", "personas", n, "bootstrap_memory", "scratch.json")
  counts[n] = len(json.load(open(path, encoding="utf-8")))
print(f"   {sorted(set(counts.values()))} variables for all 12 residents (same schema as main)\n")

print("3. Were interviews used (the 'last accessed' interview issue)?")
text = open(LOG, encoding="utf-8", errors="replace").read()
print(f"   'call -- interview' commands in the backend log: {text.count(chr(39) + 'call -- interview')}")
print(f"   'call -- analysis' commands in the backend log: {text.count(chr(39) + 'call -- analysis')}\n")

print("4. 'this is blank' thoughts (reflection stores this when it cannot parse insights)")
blank = total = 0
for n in NAMES:
  nodes = json.load(open(os.path.join(FINAL, n, "bootstrap_memory", "associative_memory", "nodes.json"), encoding="utf-8"))
  thoughts = [v for v in nodes.values() if v["type"] == "thought"]
  b = sum(1 for v in thoughts if v["description"].strip().lower().startswith("this is blank"))
  blank, total = blank + b, total + len(thoughts)
print(f"   at step 43,200: {blank} of {total} thoughts ({100 * blank / total:.1f}%)\n")

print("5. Named ties to other residents in the starting memories (the 'social graph')")
rows = {r["Name"]: [s.strip() for s in r["Whisper"].split(";")] for r in csv.DictReader(open(
  os.path.join(STORAGE, "..", "static_dirs", "assets", "the_ville", "agent_history_init_datacenter_n12.csv"),
  encoding="utf-8"))}
for n in NAMES:
  others = [o for o in NAMES if o != n]
  ties = sum(1 for s in rows[n] if any(re.search(r"\b" + re.escape(o) + r"\b", s) or
                                       re.search(r"\b" + re.escape(o.split()[0]) + r"\b", s) for o in others))
  print(f"   {n:16} {ties} starting memories name another resident")
print()

print("6. Does the questionnaire change any memory? It reads the saved JSON only:")
src = open(os.path.join(ROOT, "experiment_plan", "belief_form", "belief_form.py"), encoding="utf-8").read()
print(f"   calls to new_retrieve in belief_form.py: {src.count('new_retrieve(')}")
print("   refuses to write inside storage:", "Refusing to write inside storage" in src)
