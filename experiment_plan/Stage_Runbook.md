# Datacenter Town: stage runbook (Stage 1 and Stage 2)

Use two windows. Do not type into the backend window while it runs, and do not press Ctrl+C in it. If you must stop a run, use the dashboard command box at http://localhost:8000/dashboard: send `stop` (the run stops after the current step and the rest of the script is dropped), then `save`, then `fin`. `stop` alone does not save, and the backend then waits for a command, so send `save` or you lose everything since the last autosave or checkpoint.

All paths assume the project is at `C:\Users\hesoni\AP\datacenter-town`.

## A. Before Stage 1 (every box must be ticked)

- [ ] Mentor/professor reply received, or the deadline in your email has passed
- [ ] Plan posted in Slack, professor copied on the email
- [ ] Event wording in `scripts/scenario_n12_5day.txt` agreed by the team (it feeds both stage scripts; regenerate them if it changes, see section F)
- [ ] Freeze: commit the `dashboard_bridge.py` patch and the new files, then write down `git rev-parse --short HEAD` (decision pending: Hetvi said commit later)
- [ ] Windows updates paused, laptop plugged in, sleep off, lid close = do nothing
- [ ] Free disk space over 10 GB (381 GB on Oct 15)
- [ ] Website running (window 1):

```powershell
cd C:\Users\hesoni\AP\datacenter-town\environment\frontend_server
..\..\.venv\Scripts\python.exe manage.py runserver
```

- [ ] Spending cap set to **$5** on the dashboard: open http://localhost:8000/dashboard, panel "Auto-save and spending cap", field "Spending cap for a run (USD)", save. (Ask Claude to confirm it saved.)

## B. Start Stage 1 (window 2)

```powershell
cd C:\Users\hesoni\AP\datacenter-town\reverie\backend_server
..\..\.venv\Scripts\python.exe reverie.py base_the_ville_datacenter_n12 week-n12-seed1-a --script ../../scripts/scenario_n12_stage1.txt
```

- Steps 0 to 15,120, events 1 and 2. It saves checkpoints and ends by itself with `fin`. Nothing to type.
- The first step takes about 10 minutes (all 12 residents plan the day). Expect about 12 hours in total.
- Expected checkpoint folders in `environment\frontend_server\storage`, named `stg-week-n12-seed1-a-ckpt-<step>`, at steps 000000, 002160, 004320, 006480, 008640, 010800, 011880, 012960, 014040, 015120 (10 folders, about 100 to 150 MB each).

**What actually happened on Oct 15 to 16 (Stage 1):** the first run, `week-n12-seed1-a`, stalled at step 4,717 when the laptop lost power and slept (3 connection errors, then one call hung 6 h 12 min). It was resumed from `stg-week-n12-seed1-a-ckpt-004320` as `week-n12-seed1-a2` and finished at step 15,120 on Oct 16, 17:00 with 0 errors. So the 10 Stage 1 checkpoints are split across two run names: steps 0, 2,160 and 4,320 are `stg-week-n12-seed1-a-ckpt-...`, and steps 6,480 to 15,120 are `stg-week-n12-seed1-a2-ckpt-...`. Stage 2 forks from `stg-week-n12-seed1-a2-ckpt-015120`.

## C. While it runs

- Ask Claude "check the run": it reports step, game time, cost, speed, errors and checkpoint folders.
- **Stop and review if:** the cap is reached (the rest of the script is skipped on purpose), an error repeats, a step is unusually slow, or free disk falls under 10 GB.

## D. If it stops early (laptop restart, crash, cap reached)

1. Find the newest `stg-week-n12-seed1-a-ckpt-<step>` folder in `environment\frontend_server\storage` (the number is the step).
2. Make a script for the rest of the stage (replace 008640 with that step):

```powershell
cd C:\Users\hesoni\AP\datacenter-town
.\.venv\Scripts\python.exe scripts\make_stage_script.py scripts\scenario_n12_5day.txt C:\Users\hesoni\AppData\Local\Temp\persona_build\resume.txt --resume-from 8640 --stop-after 15120
```

3. Resume from the checkpoint under a new run name (replace the step in the folder name too):

```powershell
cd C:\Users\hesoni\AP\datacenter-town\reverie\backend_server
..\..\.venv\Scripts\python.exe reverie.py stg-week-n12-seed1-a-ckpt-008640 week-n12-seed1-a2 --script C:\Users\hesoni\AppData\Local\Temp\persona_build\resume.txt
```

At most 6 game hours are lost. If the cap was reached, raise it first, and only with approval.

## E. Review pause after Stage 1 (about an hour)

- [ ] No `LLM ERROR` or `Traceback` in `reverie\backend_server\logs\datacenter-town.log`; 0 failed calls on the dashboard usage panel
- [ ] Cost and time against the estimate ($3 to $3.50, about 12 hours). Write the real numbers down
- [ ] All 10 checkpoint folders exist; sizes and free disk noted
- [ ] `experiment\events.jsonl` in the run folder shows the two events at steps 11,880 and 14,040
- [ ] Read some conversations after each event, especially Nora (event 1) and Caleb (event 2)
- [ ] Day-2 plans differ from day 1; look at how each resident's "currently" text changed (dashboard agent view)
- [ ] Test the questionnaire on the Stage 1 checkpoints (once built); check day-0 recovery first
- [ ] Decide go or no-go for Stage 2; post a short update in Slack and email the professor

## F. Stage 2 (only after the review says go, and with approval for the $9 cap)

1. Set the dashboard spending cap to **$9** (same panel as in section A).
2. Start it from the Stage 1 end checkpoint (window 2):

```powershell
cd C:\Users\hesoni\AP\datacenter-town\reverie\backend_server
..\..\.venv\Scripts\python.exe reverie.py stg-week-n12-seed1-a2-ckpt-015120 week-n12-seed1-b --script ../../scripts/scenario_n12_stage2.txt
```

- Steps 15,120 to 43,200, events 3 to 8. It ends by itself with `fin`. Expect about 20 hours.
- The history is already loaded in that checkpoint, so the script does not load it again.
- Interrupted? Use section D with `--resume-from <step>` (no `--stop-after`) and fork the newest `stg-week-n12-seed1-b-ckpt-<step>`.

If the event wording changes after you have made the stage scripts, regenerate both from the master:

```powershell
cd C:\Users\hesoni\AP\datacenter-town
.\.venv\Scripts\python.exe scripts\make_stage_script.py scripts\scenario_n12_5day.txt scripts\scenario_n12_stage1.txt --stop-after 15120
.\.venv\Scripts\python.exe scripts\make_stage_script.py scripts\scenario_n12_5day.txt scripts\scenario_n12_stage2.txt --resume-from 15120
```

## G. After Stage 2

- Empty the dashboard spending cap (back to the $1 default) so the next test run is safe.
- Run the questionnaire on every checkpoint (about 29 per run, 12 residents each), score, and make the graphs in the plan.
- Do not delete, rename or edit the checkpoint folders or `experiment\*.jsonl` files.
