#!/usr/bin/env python3
"""
Cut or resume the n12 scenario script, so every stage comes from the one master.

  python scripts/make_stage_script.py <master> <out> [--resume-from <step>] [--stop-after <step>]

  --resume-from <step>  start after the 'checkpoint' taken at <step>. Use it with
                        a fork of <run>-ckpt-<step> (history is already loaded).
  --stop-after <step>   end with the 'checkpoint' taken at <step>, then 'fin'.

Both steps must be steps where the master script runs a 'checkpoint'.
Stage 1: --stop-after 15120. Stage 2: --resume-from 15120.
"""
import sys


def checkpoint_steps(lines):
  """Index and step of every 'checkpoint' line."""
  step, found = 0, []
  for i, line in enumerate(lines):
    cmd = line.strip()
    if cmd.startswith("run "):
      step += int(cmd.split()[1])
    elif cmd == "checkpoint":
      found.append((i, step))
  return found


def line_of(checkpoints, step, master):
  for i, s in checkpoints:
    if s == step:
      return i
  sys.exit(f"No checkpoint at step {step} in {master}. Checkpoints: "
           + ", ".join(str(s) for _, s in checkpoints))


def main(argv):
  args = argv[1:]
  if len(args) < 4 or len(args) % 2:
    sys.exit(__doc__)
  master, out = args[0], args[1]
  opts = dict(zip(args[2::2], args[3::2]))
  if set(opts) - {"--resume-from", "--stop-after"}:
    sys.exit(__doc__)
  with open(master, encoding="utf-8") as f:
    lines = f.read().splitlines()
  checkpoints = checkpoint_steps(lines)
  first, last = 0, len(lines)
  if "--resume-from" in opts:
    first = line_of(checkpoints, int(opts["--resume-from"]), master) + 1
  if "--stop-after" in opts:
    last = line_of(checkpoints, int(opts["--stop-after"]), master) + 1
  if first >= last:
    sys.exit("--stop-after must come after --resume-from.")
  kept = lines[first:last] + (["fin"] if "--stop-after" in opts else [])
  with open(out, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(kept) + "\n")
  print(f"Wrote {out}: {len(kept)} lines")


if __name__ == "__main__":
  main(sys.argv)
