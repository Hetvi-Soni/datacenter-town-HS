# Stage 0 messages (drafts, not sent)

Fill in the [brackets], attach `Experiment_Plan_Datacenter_Town_n12.pdf`, then send. Mithilesh asked for the professor to be copied on project emails, and for the plan to be posted in Slack before a larger run.

## 1. Email (reply-all)

**To:** Mithilesh
**Cc:** [Professor's name and email]
**Subject:** Re: Datacenter Town: trial run results and plan for the larger run
**Attachment:** Experiment_Plan_Datacenter_Town_n12.pdf (2 pages)

Hi Mithilesh and Professor [name],

Thank you, Mithilesh, this was helpful. We are following your suggestion and running the larger experiment in stages.

**Trial run.** One full game day with 12 residents on gpt-4o-mini ran with no errors: 8,700 steps, 25,658 model calls, $1.72. Day-2 replanning works, and we can save and resume the town from checkpoints.

**Plan.** The attached two-page plan has our four hypotheses (each is a starting belief we gave one resident, tied to the event that should move it), the design, and how we will measure beliefs. The questionnaire and scorer are not built yet; the saved checkpoints let us build and test them while the run continues.

**Stages.**
- Stage 1: first two events (proposal and independent report), about 12 hours, estimated $3 to $3.50.
- We review the results, then Stage 2: the remaining six events, about 20 hours, estimated $5.50 to $6.50.

**Starting now.** We are starting Stage 1 today with the existing $1 per-run cap. At that cap (about 4 hours in) the run stops and saves by itself, and we will not raise the cap without your approval.

**Request.** May we raise the per-run spending cap to $5 for Stage 1 and to $9 for Stage 2 (up to $14 in total, estimated use about $8.50 to $10)? The cap is only a safety limit: a stage stops and saves if it reaches it. We will start Stage 2 only after reviewing Stage 1, and we will share what we see after each stage.

We are also posting the plan in the Slack group. Please tell us if you would like anything changed.

Thank you,
Hetvi

> Note for you: starting under the $1 default needs no approval. Do not raise the cap (dashboard or utils.py) until you have an OK from the professor or Mithilesh. The professor pays for the API. The cap applies live, so if the OK arrives before the run reaches $1 (about step 6,300) you can raise it without restarting.

## 2. Slack post

**Datacenter Town: 12-resident staged run starting [date]**

We are running a scripted 5-day scenario with 12 AI residents (the original 8 plus 4 new ones) to test whether BeliefMiner-style questions can recover the starting causal beliefs we gave them, and whether the matching event moves the matching belief.

- **How:** two stages with a review pause between them. Stage 1: day 1 and the first two events (about 12 hours). Stage 2: the other six events (about 20 hours).
- **Cost:** about $8.50 to $10 in total on gpt-4o-mini, with a spending cap on every stage. Stage 1 is starting under the default $1 cap while we wait for approval to raise it.
- **Plan and hypotheses:** attached (2 pages).
- **Feedback welcome on:** the event wording (Appendix A), the topic list for the questionnaire, and the expected credibility scores.
- **Heads-up for anyone on Windows:** the dashboard crashed on Windows and the backend failed with "Access is denied" when saving `state.json` while the dashboard was open. The first is fixed on our branch (`feature/12-residents`); a small retry fix for the second is ready but not merged yet.

Questions or ideas, reply here. We will post an update after Stage 1.
