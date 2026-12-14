# Stance prompt v2: drop-in candidate and test kit

`datacenter_stance_rubric_v2.txt` is a candidate replacement for `datacenter_stance_rubric_v1.txt`, the prompt that scores each resident's stance from 0 to 100 on Mihir's `codex/stance-graph-v2` branch.

It keeps the same inputs, output keys, bands, parser and CI guards. The only code change to use it is the template path at `run_gpt_prompt.py:3081` (`..._rubric_v1.txt` to `..._rubric_v2.txt`). It is not switched on anywhere.

## What it changes, and why

Every rule traces to a failure Mihir measured in `docs/belief-change-cast-and-probe-log.md`:

| Rule in the prompt | Failure it targets |
|---|---|
| Studying, analysing or attending is not a position | Elena (the engineer paid to analyse the load) scored 85 |
| An objection the person presses counts against; advocacy counts for, even when phrased "we could" | Aisha scored 75 while opposing; Maya fell 85 to 70 |
| A circumstance (a power bill, land) or a question is not a position unless they draw a conclusion | Persona facts read as a stance |
| Nameless reflections ("concerns must be prioritized") say nothing about this person | 98% of pool evidence has no position in it |
| Another speaker's view is not theirs | Summaries attributed to the wrong person |
| Silence is not a reversal; a later statement in their own words is | Attention fading read as drift toward 50 |
| Abstain unless one entry shows this person taking a side | "No data" drawing the same line as "no movement" |
| Per-side direction for placing the score inside a band; category must be a string | Two bugs found while testing (see below) |

## How it was tested

`run_stance_cases.py` calls the real `run_gpt_prompt_datacenter_stance` (same wrapper, parser, temperature 0, retries) and only swaps the template file. There are 21 tuning cases (`stance_cases.py`) and 24 fresh cases written afterwards (`stance_cases_holdout.py`). Each case has a best answer and defensible neighbours, fixed before the model saw it.

Final file, v1 against v2, no clock shift (`n` = cases):

| Model and set | Prompt | Exact | Near | Wrong side | Invalid |
|---|---|---|---|---|---|
| gpt-4o-mini, 21 tuning | v1 | 12 | 5 | 4 | 0 |
| gpt-4o-mini, 21 tuning | v2 | 14 | 6 | 1 | 0 |
| gpt-4o-mini, 24 fresh | v1 | 18 | 2 | 4 | 0 |
| gpt-4o-mini, 24 fresh | v2 | 18 | 5 | 1 | 0 |
| gpt-4o, 21 tuning | v1 | 11 | 5 | 5 | 0 |
| gpt-4o, 21 tuning | v2 | 14 | 6 | 1 | 0 |
| gpt-4o, 24 fresh | v1 | 17 | 2 | 5 | 0 |
| gpt-4o, 24 fresh | v2 | 19 | 4 | 1 | 0 |

"Wrong side" means a stance on the wrong side of 50, or a rating where the record is silent. v1 does this mostly by inventing opposition from topic-only summaries, persona facts and abstract reflections. That is the gain. The gain in exact answers is small.

Repeating each case one game hour later (only the clock changes), v2 kept the same category in 19/21 tuning cases and 22/24 fresh cases (gpt-4o-mini). v1 kept it in 19/21 and 24/24, so v2 is not more stable than v1. Total spend on all runs was about $1.

## What it does not fix

- **Scores are still multiples of 5 (100% in every run).** A counting formula to place scores inside a band was tried and removed: the model counted markers but ignored the arithmetic. Mihir's conclusion (§11.7) stands: the limit is the scale and output format, not the wording.
- **"No stance" still often comes out as 50.** Polite, noncommittal or generic lines ("I will think about it") are not abstained on in 3 to 4 of the 7 abstention cases per set, on both models; most come out as neutral_mixed. Prompt tweaks did not fix it; a code-side check is the likely fix.
- **Abstract reflections are still occasionally read as a lean** (1 case per set).
- **Writing the rationale first does not help.** Tested with a wrapper patch (`--rationale-first`): wrong-side readings went up. The prompt keeps the wrapper's category-first order.

## Honest limits of the evidence

- All cases are synthetic and written by the same person who wrote the prompt. They are not real simulation evidence, and the expected answers have not been reviewed by anyone else.
- The 21 tuning cases were used while editing the prompt. The 24 fresh cases were used to pick between variants, and once more for a final tweak that was rejected, so they are not fully untouched either.
- The prompt has not been run inside a simulation, so effects on a real run's graph are unknown.
- Differences of one or two cases between prompt variants are within the noise of small n; only the wrong-side drop is consistent across both models and both sets.

## Run it

```bash
python run_stance_cases.py --backend <repo>/reverie/backend_server \
  --templates datacenter_stance_rubric_v1 datacenter_stance_rubric_v2 \
  --model gpt-4o-mini --cases holdout --key-from <a utils.py holding openai_api_key>
```

Copy `datacenter_stance_rubric_v2.txt` into `reverie/backend_server/persona/prompt_template/v3_ChatGPT/` first. The key is read into memory only. `--no-shift` skips the +1 hour repeat. About 2 to 3 cents per run on gpt-4o-mini.

`results/` holds every run, including discarded prompt variants (the template name is in each row).
