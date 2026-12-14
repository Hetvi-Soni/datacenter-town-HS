# The questionnaire the residents were asked (form v4-direction)

Generated from `experiment_plan/belief_form/belief_form.py`, so this is exactly what is sent. One model call per resident per checkpoint, temperature 0, asked twice to measure noise. Answers are saved as JSON outside the run folders; the form only reads the saved checkpoint and never changes a resident's memory.

## 1. What the resident is told first (identity)

```
You are <Resident name>, age <age>. Traits: <traits>. <stable background>
Right now: <current status>

Answer as <Resident name>, using only what you know and remember. Do not invent facts you were never told.
```

## 2. The topics (15, the same for every resident and every checkpoint)

| # | Topic | Meaning |
|---|---|---|
| 1 | Datacenter built | A large datacenter is built near Johnson Park. |
| 2 | Temporary jobs | Short-term construction jobs for people who live in the Ville. |
| 3 | Permanent jobs | Lasting jobs at the datacenter for people who live in the Ville. |
| 4 | Electricity bills | What households and small businesses in the Ville pay for electricity. |
| 5 | Well water level | How much water is in local wells, including farm wells. |
| 6 | Tax revenue | Money the town collects in taxes from the company. |
| 7 | Public services funding | Money available for libraries, schools and other public services. |
| 8 | Property values | What homes in the Ville are worth. |
| 9 | Noise and traffic | Industrial noise and truck traffic near homes. |
| 10 | Emissions | Air pollution and greenhouse gases from the power used by the region. |
| 11 | Grid reliability | The power stays on, including during heat waves and peak demand. |
| 12 | Local business sales | Customers and sales at shops and cafes in the Ville. |
| 13 | Trust in the company | How much residents believe what the company says. |
| 14 | Residents' say | How much real say residents have in the decision. |
| 15 | Worker hours | How many hours local shop and store workers are given. |

## 3. The 24 questions (the same every time)

Each is asked as: *If [cause] goes MORE, what happens to [effect]?* Allowed answers: `more`, `less`, `no_effect`, `dont_know`, plus how sure the resident is, 1 (not sure) to 5 (completely sure).

| # | If this goes MORE... | ...what happens to this? |
|---|---|---|
| 1 | Datacenter built | Temporary jobs |
| 2 | Datacenter built | Permanent jobs |
| 3 | Datacenter built | Electricity bills |
| 4 | Datacenter built | Well water level |
| 5 | Datacenter built | Tax revenue |
| 6 | Datacenter built | Property values |
| 7 | Datacenter built | Noise and traffic |
| 8 | Datacenter built | Emissions |
| 9 | Datacenter built | Grid reliability |
| 10 | Datacenter built | Local business sales |
| 11 | Datacenter built | Residents' say |
| 12 | Tax revenue | Public services funding |
| 13 | Temporary jobs | Local business sales |
| 14 | Permanent jobs | Local business sales |
| 15 | Permanent jobs | Tax revenue |
| 16 | Electricity bills | Worker hours |
| 17 | Electricity bills | Local business sales |
| 18 | Noise and traffic | Property values |
| 19 | Residents' say | Trust in the company |
| 20 | Grid reliability | Electricity bills |
| 21 | Public services funding | Property values |
| 22 | Local business sales | Tax revenue |
| 23 | Worker hours | Local business sales |
| 24 | Property values | Tax revenue |

## 4. The full instruction text the resident sees

```
Here is what you remember:
- [date time] <the resident's own memories: reflections and conversation summaries, oldest first, up to about 30,000 characters>

It is now <date and time of the checkpoint>.

Topics:
- Datacenter built: A large datacenter is built near Johnson Park.
- Temporary jobs: Short-term construction jobs for people who live in the Ville.
- Permanent jobs: Lasting jobs at the datacenter for people who live in the Ville.
- Electricity bills: What households and small businesses in the Ville pay for electricity.
- Well water level: How much water is in local wells, including farm wells.
- Tax revenue: Money the town collects in taxes from the company.
- Public services funding: Money available for libraries, schools and other public services.
- Property values: What homes in the Ville are worth.
- Noise and traffic: Industrial noise and truck traffic near homes.
- Emissions: Air pollution and greenhouse gases from the power used by the region.
- Grid reliability: The power stays on, including during heat waves and peak demand.
- Local business sales: Customers and sales at shops and cafes in the Ville.
- Trust in the company: How much residents believe what the company says.
- Residents' say: How much real say residents have in the decision.
- Worker hours: How many hours local shop and store workers are given.

Questions:
1) If [Datacenter built] goes MORE, what happens to [Temporary jobs]?
2) If [Datacenter built] goes MORE, what happens to [Permanent jobs]?
3) If [Datacenter built] goes MORE, what happens to [Electricity bills]?
4) If [Datacenter built] goes MORE, what happens to [Well water level]?
5) If [Datacenter built] goes MORE, what happens to [Tax revenue]?
6) If [Datacenter built] goes MORE, what happens to [Property values]?
7) If [Datacenter built] goes MORE, what happens to [Noise and traffic]?
8) If [Datacenter built] goes MORE, what happens to [Emissions]?
9) If [Datacenter built] goes MORE, what happens to [Grid reliability]?
10) If [Datacenter built] goes MORE, what happens to [Local business sales]?
11) If [Datacenter built] goes MORE, what happens to [Residents' say]?
12) If [Tax revenue] goes MORE, what happens to [Public services funding]?
13) If [Temporary jobs] goes MORE, what happens to [Local business sales]?
14) If [Permanent jobs] goes MORE, what happens to [Local business sales]?
15) If [Permanent jobs] goes MORE, what happens to [Tax revenue]?
16) If [Electricity bills] goes MORE, what happens to [Worker hours]?
17) If [Electricity bills] goes MORE, what happens to [Local business sales]?
18) If [Noise and traffic] goes MORE, what happens to [Property values]?
19) If [Residents' say] goes MORE, what happens to [Trust in the company]?
20) If [Grid reliability] goes MORE, what happens to [Electricity bills]?
21) If [Public services funding] goes MORE, what happens to [Property values]?
22) If [Local business sales] goes MORE, what happens to [Tax revenue]?
23) If [Worker hours] goes MORE, what happens to [Local business sales]?
24) If [Property values] goes MORE, what happens to [Tax revenue]?

Task: answer every numbered question from YOUR own point of view, using your situation, your memories and what you have heard. Choose one of: "more" (the second thing goes up), "less" (it goes down), "no_effect" (you think they are not connected), or "dont_know" (you have no idea). Do not guess to be agreeable: pick "dont_know" when you truly do not know. Also say how sure you are, from 1 (not sure) to 5 (completely sure).

Return only JSON in this form:
{"answers": [{"id": 1, "effect": "more", "sure": 1}, ...]}
```

## 5. What is scored

- **Direction** the resident gives for each of the 24 pairs, and how sure they are.
- **Seeded belief check (day 0):** does the answer for the resident's own seeded pair match the arrow we gave them (Caleb: datacenter built to jobs, Daniel: datacenter to well water, Nora: tax revenue to public services funding, Sofia: electricity bills to worker hours)?
- **Change over time:** the same 24 questions are asked at every checkpoint, so a changed answer between two checkpoints is a changed belief (or noise, which the repeat asks measure).
- **Credibility scoring (not done yet):** needs the 0 to 3 expert scores for these pairs, from `credibility_template.csv`.

## 6. The earlier versions, and why they were dropped

| Version | What it asked | Result at day 0 (4 new residents) |
|---|---|---|
| v1 | Give exactly 5 cause-and-effect links you believe, with direction, strength, how sure, and a reason | Recovered 2 of 4 seeded beliefs |
| v2 | The same, but the 5 links that matter most to you personally | Recovered 2 of 4. Answers shared only 0 to 2 of 5 links between day 0 and day 3 (too unstable) |
| v3 | Rate how much you believe each of 25 stated links (1 to 5) | Seeded links ranked high, but residents rated almost every datacenter statement 4 or 5 (agreeing with everything) |
| **v4** | **Pick a direction for each of 24 pairs (this form)** | **Recovered 4 of 4, with 23 or 24 of 24 directions identical when asked twice** |

