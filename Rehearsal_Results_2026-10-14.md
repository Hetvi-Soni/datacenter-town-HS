# Datacenter Town: 12-resident rehearsal results

Run on Oct 14, 2026 (written Oct 15). Branch `feature/12-residents`, base `base_the_ville_datacenter_n12`, `run_env = "staging"` (model `gpt-4o-mini`). Numbers below were read from the dashboard usage endpoint, `meta.json` files and the backend log. Extrapolations are marked as such.

## 1. Pass/fail summary

| Test | What it did | Result |
|---|---|---|
| A | 12 residents, history loaded, 10 steps, checkpoint, fin | Pass. 743 calls, 0 failed, $0.056. First step about 9 min (everyone plans the day). Checkpoint folder 5.2 MB. All 12 residents got their starting memories (56 history entries). |
| B | Resume from the checkpoint, run 10 more steps | Pass. Counter continued from 10 to 20. Memory counts identical before and after (Maya 16, Caleb 12, Sofia 14). Cost $0 (everyone asleep). |
| C | One full game day plus 10 minutes (8,700 steps), run in three parts | Pass. 0 errors across about 25,700 model calls. Day 2 was replanned for all 12 residents. |

## 2. Test C: the three parts

| Run folder | Steps | Game time reached | Calls | Failed | Cost |
|---|---|---|---|---|---|
| stg-test-c3 | 0 to 4,807 | Feb 13, 13:21 | 8,661 | 0 | $0.5247 |
| stg-test-c4 (resumed from c3) | 4,807 to 7,944 | Feb 13, 22:04 | 14,290 | 0 | $1.0024 (stopped by the $1 cap, saved) |
| stg-test-c5 (resumed from c4) | 7,944 to 8,700 | Feb 14, 00:10 | 2,707 | 0 | $0.1909 |
| **Total** | **8,700** | | **25,658** | **0** | **$1.718** |

Final saved state: `stg-test-c5` at step 8,700, plus checkpoint `stg-test-c5-ckpt-008700` (about 117 MB). The run folder is about 212 MB because it also holds movement files.

## 3. Day-2 replanning check (the plan.py fix)

Day-1 plans came from the saved c4 run (step 7,944). Day-2 plans came from c5 at step 8,700, just after midnight. "Overlap" is the share of day-2 activities whose wording also appears in day 1.

| Resident | Day-1 items | Day-2 items | Overlap |
|---|---|---|---|
| Maya Okonkwo | 12 | 9 | 33% |
| Luis Hernandez | 13 | 11 | 0% |
| Denise Brooks | 15 | 12 | 33% |
| Rachel Nguyen | 17 | 14 | 57% |
| Tom Whitaker | 18 | 15 | 40% |
| Aisha Rahman | 10 | 13 | 23% |
| Marcus Williams | 15 | 8 | 38% |
| Elena Chen | 11 | 12 | 33% |
| Caleb Rivera | 10 | 12 | 33% |
| Daniel Kim | 14 | 16 | 44% |
| Nora Wadia | 13 | 14 | 29% |
| Sofia Alvarez | 12 | 13 | 23% |

Residents whose day-2 plan is identical to day 1: 0 of 12. So the day does not repeat. This checks that replanning happens; it does not check that the plans are good.

## 4. Speed, cost and disk

- Awake speed: about 16 steps per minute (c4: 3,137 steps in roughly 3 h 15 min). First step of a run: about 9 min.
- Cost per game hour: about $0.04 over the first 13 hours (mostly asleep), $0.115 from 13:21 to 22:04.
- **Extrapolation (not measured):** about $1.7 per game day, so about $8.5 for the 5-day script, and roughly 6 hours of real time per game day, so about 30 hours. Later days may cost more as memories grow and events add conversations. A cap of $12 to $15 leaves room for a resume.
- Checkpoints: 29 in the 5-day script at about 117 MB and growing, so roughly 3.5 GB or more. 381 GB free.

## 5. Problems found and what was done

1. **`utils.py` was the old format** (no `chat_model`, `llm_provider`, `run_env`...). Every model call failed with "name 'chat_model' is not defined" and the run crashed with `KeyError: 'kitchen'`. Fixed by appending the missing settings from `utils.py.example` (key untouched, old file backed up outside the repo).
2. **Dashboard crashed on Windows** (path splitting, process check). Fixed in commit `4526806e`.
3. **`os.replace` on `state.json` failed while the dashboard was reading it** (WinError 5), cancelling the run command. Patched `reverie/backend_server/dashboard_bridge.py` to retry 10 times, 50 ms apart, then skip that one snapshot. Tested against a real file lock. **Uncommitted.** A backup copy is in `dashboard_bridge_retry.patch`.
4. **Typing at `Enter option:` did not reach the backend** in the user's terminal, and Ctrl+C ended runs. Cause not found. Workarounds: send commands through the dashboard (`/dashboard/command/`), or use `--script` so nothing needs typing.
5. **Stale `state.json`:** it keeps the last run's process id, which Windows can reuse, so the dashboard may show "idle" with no backend running.

## 6. Open items before the big run

- Mentor (Mithilesh) has been emailed. Waiting for the reply and for a larger spending cap. Do not raise the cap before he agrees.
- Event wording in `scripts/scenario_n12_5day.txt` is a draft nobody has agreed.
- Commit the `dashboard_bridge.py` patch and record the commit id (freeze), then do not edit code during the run.
- Pause Windows updates. A forced restart notice appeared on Oct 14. A restart mid-run loses up to 6 game hours (checkpoints every 6 game hours).
- Launch (in its own terminal, no typing, the script ends with `fin`):
  `cd reverie\backend_server` then `..\..\.venv\Scripts\python.exe reverie.py base_the_ville_datacenter_n12 week-n12-seed1 --script ../../scripts/scenario_n12_5day.txt`
- Not built yet: topic list, answer keys, credibility table, the ask-on-checkpoint form and scorer, graphs.

## 7. Runs now in storage (stg- runs stay out of git)

`stg-test-n12`, `stg-test-n12-ckpt-000010`, `stg-test-resume`, `stg-test-c`, `stg-test-c2`, `stg-test-c3`, `stg-test-c4`, `stg-test-c5`, `stg-test-c5-ckpt-008700`, plus earlier `stg-hetvi*` and `stg-Hetvi*` runs. Nothing was deleted.
