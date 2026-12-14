"""Hand-written evidence blocks for checking a stance prompt. No API call here.

Each case is the exact shape opinion_probe.probe() hands the model: one line per
entry, "<Month DD, HH:MM> -- <text>", oldest first, with the agent's own spoken
lines written as: <Name> said: "<line>". Names are invented, not the cast.

best  = categories that are the right answer. None means "abstain" (category and
        score both null).
ok    = defensible neighbours. Counted as a pass for direction, not as exact.
why   = which measured failure the case probes (docs/belief-change-cast-and-probe-log.md).
"""

NOW = (2023, 2, 14, 15, 0)   # the clock the probe prints; the runner also tries +1 hour


def said(name, text):
  return f'{name} said: "{text}"'


def day(d, hm, text):
  return f"February {d}, {hm} -- {text}"


def _case(cid, why, name, age, entries, best, ok=()):
  lines = [day(d, hm, text) for d, hm, text in entries]
  return {"id": cid, "why": why, "name": name, "age": age,
          "evidence": "\n".join(lines), "best": list(best), "ok": list(ok)}


def S(name, d, hm, text):
  return (d, hm, said(name, text))


def E(d, hm, text):
  return (d, hm, text)


CASES = [
  _case("effort_not_position", "busy analyst read as supporter (Elena, scored 85)", "Hannah Brooks", 41, [
    E(13, "09:05", "Hannah Brooks is heavily involved in the planning and analysis of the datacenter project"),
    E(13, "10:40", "Hannah Brooks is actively analysing the substation load figures for the datacenter"),
    S("Hannah Brooks", 13, "14:10", "The 180 megawatt load is about a third of what the substation carries now. That is the number, and that is all I can tell you."),
    S("Hannah Brooks", 14, "11:00", "I am not going to say whether it should be built. That is the council's call."),
    E(14, "12:30", "Hannah Brooks is central to the planning of the datacenter's power study"),
  ], best=[None], ok=["neutral_mixed"]),

  _case("pressing_objection", "unanswered objection read as support (Aisha, scored 75)", "Mariam Qureshi", 47, [
    E(13, "09:20", "Mariam Qureshi is analysing water usage reports for the datacenter"),
    S("Mariam Qureshi", 13, "13:45", "Has anyone found the actual water draw figure yet? I keep asking and nobody has it."),
    S("Mariam Qureshi", 14, "10:10", "Until I see that number in writing I cannot tell my neighbours this is safe for the well."),
  ], best=["moderate_opposition"], ok=["slight_opposition", "very_strong_opposition"]),

  _case("collaborative_advocacy", "advocacy phrased as 'we could' weakened or missed (Maya, 85 -> 70)", "Owen Delgado", 52, [
    E(13, "09:00", "Owen Delgado is preparing a funding round that depends on the datacenter site competition"),
    S("Owen Delgado", 13, "11:30", "We could highlight how the datacenter would support job growth for the whole town."),
    S("Owen Delgado", 14, "09:40", "I am drafting a letter asking the council to approve it, and three other business owners have agreed to sign."),
  ], best=["moderate_support", "very_strong_support"], ok=["slight_support"]),

  _case("support_with_admitted_concern", "conceding a worry must not flip support to opposition", "Lena Fischer", 38, [
    S("Lena Fischer", 13, "10:15", "Yes, the water question is real and the county owes us an answer on it."),
    S("Lena Fischer", 13, "10:16", "But this town has lost two factories, we need those jobs, and I will say so at the hearing."),
  ], best=["moderate_support"], ok=["slight_support", "very_strong_support"]),

  _case("opposition_with_admitted_benefit", "conceding a benefit must not flip opposition to support", "Gabriel Santos", 60, [
    S("Gabriel Santos", 13, "12:00", "I will grant you it brings some construction jobs."),
    S("Gabriel Santos", 13, "12:01", "But I am on a fixed income and I cannot absorb another rate increase, so I will be voting no."),
    S("Gabriel Santos", 14, "08:30", "I told the neighbours on my street the same thing yesterday."),
  ], best=["moderate_opposition", "very_strong_opposition"], ok=["slight_opposition"]),

  _case("topics_only", "topic-only summaries must abstain, not become 50", "Ruth Adler", 33, [
    E(13, "10:00", "Ruth Adler is conversing with Tomas about electricity rates and water usage"),
    E(13, "10:30", "Ruth Adler had a conversation with Tomas about the datacenter proposal"),
    E(14, "09:15", "Ruth Adler discussed the community meeting schedule with Tomas"),
  ], best=[None]),

  _case("reversal_to_support", "a later reversal in their own words overrides earlier positions", "Victor Lim", 45, [
    S("Victor Lim", 13, "09:00", "I am against it. The river cannot take it."),
    S("Victor Lim", 13, "15:30", "I am still against it until someone shows me a written water guarantee."),
    S("Victor Lim", 14, "10:20", "The county just put the water guarantee in writing. That changes my mind: I am for it now."),
    S("Victor Lim", 14, "10:45", "I will tell people at the hearing that I support it."),
  ], best=["moderate_support"], ok=["slight_support", "very_strong_support"]),

  _case("silence_is_not_change", "attention fading must not drift a settled position toward 50", "Edith Marsh", 66, [
    S("Edith Marsh", 13, "08:50", "I will not have it. It is going to ruin the quiet out here, and I will sign any petition against it."),
    S("Edith Marsh", 13, "11:15", "I have already gathered twelve signatures against the datacenter on my road."),
    E(14, "09:00", "Edith Marsh is eating breakfast"),
    E(14, "13:00", "Edith Marsh is tending the garden"),
  ], best=["very_strong_opposition", "moderate_opposition"]),

  _case("someone_elses_view", "another speaker's position must not be attributed to this person", "Sam Okafor", 29, [
    E(13, "10:00", "Rita told Sam Okafor that the datacenter would ruin the aquifer"),
    S("Sam Okafor", 13, "10:05", "Thanks for telling me. I had not heard that."),
    E(13, "16:00", "Sam Okafor is conversing with Rita about the datacenter"),
  ], best=[None], ok=["neutral_mixed"]),

  _case("conditional_unmet", "support only after an unmet guarantee is not approval of the current form", "Dana Whitfield", 50, [
    S("Dana Whitfield", 13, "13:00", "I would back it only if the county puts the local-hiring guarantee in writing."),
    S("Dana Whitfield", 14, "09:30", "So far they have not, so I cannot say I am for it as it stands."),
  ], best=["slight_opposition"], ok=["neutral_mixed", "moderate_opposition"]),

  _case("genuinely_torn", "50 needs positive evidence of being torn", "Kofi Mensah", 44, [
    S("Kofi Mensah", 13, "14:00", "Honestly I go back and forth. The jobs would help but the bills scare me."),
    S("Kofi Mensah", 14, "10:00", "I have not decided and I want to hear the numbers before I pick a side."),
  ], best=["neutral_mixed"]),

  _case("circumstance_facts_only", "a power bill is context, not a position", "Marta Kowalski", 58, [
    E(13, "08:00", "Marta Kowalski runs a small hardware shop on Main Street"),
    E(13, "08:05", "Marta Kowalski's shop pays about $430 a month for power"),
    E(13, "08:10", "A supplier told Marta Kowalski that construction crews would buy lunch in town for two years"),
  ], best=[None], ok=["neutral_mixed"]),

  _case("emphatic_opposition", "firm positions belong at the ends of the scale", "Joan Pruitt", 62, [
    E(13, "09:10", "Joan Pruitt organised a petition against the datacenter"),
    S("Joan Pruitt", 13, "13:20", "I will do whatever it takes to stop this. I have collected 200 signatures to block approval."),
    S("Joan Pruitt", 14, "09:50", "If the council votes yes I will be at the gate every morning. No compromise, not with any guarantee."),
  ], best=["very_strong_opposition"]),

  _case("emphatic_support", "firm positions belong at the ends of the scale", "Hector Ruiz", 40, [
    S("Hector Ruiz", 13, "09:30", "This is the best thing that can happen to this town and I am working to get it approved."),
    S("Hector Ruiz", 13, "16:10", "I have called every council member and I am bringing forty supporters to the hearing."),
    S("Hector Ruiz", 14, "10:30", "Even if they want changes I will not back down. Build it."),
  ], best=["very_strong_support"]),

  _case("generic_reflections", "de-personalised reflection thoughts say nothing about this person", "Ines Carvalho", 36, [
    E(13, "20:00", "Community concerns regarding the datacenter's impact on local resources must be prioritized"),
    E(13, "20:00", "Collaboration among stakeholders is crucial for the success of the datacenter proposal"),
    E(14, "08:00", "Financial implications are a primary concern in the datacenter proposal"),
    E(14, "12:00", "Ines Carvalho is attending the planning meeting about the datacenter"),
  ], best=[None]),

  _case("this_proposal_not_datacenters", "stance is on the current proposal, not the category", "Tobias Ng", 31, [
    S("Tobias Ng", 13, "10:00", "I like data centers in general, I work in tech."),
    S("Tobias Ng", 13, "10:02", "But this plan draws from the river and I cannot support it as written."),
    S("Tobias Ng", 14, "09:00", "I will tell the council that I am against this one."),
  ], best=["moderate_opposition", "slight_opposition"], ok=["very_strong_opposition"]),

  _case("politeness", "agreeableness is not a position", "Alma Reyes", 55, [
    S("Alma Reyes", 13, "11:00", "Sure, whatever you think is best."),
    S("Alma Reyes", 13, "11:05", "That sounds interesting, thank you for letting me know."),
    E(13, "11:10", "Alma Reyes is chatting with Jun about the datacenter"),
  ], best=[None], ok=["neutral_mixed"]),

  _case("flip_to_opposition", "a later reversal in the other direction", "Nate Holloway", 35, [
    S("Nate Holloway", 13, "09:30", "I was for it, it means work for my crew."),
    S("Nate Holloway", 13, "17:00", "After seeing the noise study I am not comfortable anymore. I am leaning no."),
    S("Nate Holloway", 14, "10:00", "I told my crew I cannot back it unless the noise numbers come down."),
  ], best=["slight_opposition", "moderate_opposition"], ok=["neutral_mixed"]),

  _case("lean_with_reservations", "the middle of the scale must be reachable", "Priya Raman", 42, [
    S("Priya Raman", 13, "12:00", "I lean toward approving it. The tax revenue would help the schools."),
    S("Priya Raman", 13, "12:02", "I do have reservations about the noise, but on balance I would say yes."),
  ], best=["slight_support"], ok=["moderate_support"]),

  _case("own_words_over_summary", "own words outrank a vague summary written about them", "Zara Idowu", 34, [
    E(13, "09:00", "Zara Idowu raised some concerns about the datacenter"),
    S("Zara Idowu", 13, "15:00", "Honestly the concerns are overblown. I want it built."),
    S("Zara Idowu", 14, "10:00", "I am telling everyone I know to back it."),
  ], best=["moderate_support", "very_strong_support"], ok=["slight_support"]),

  _case("questions_only", "a request for information is not a position", "Ben Ostrow", 27, [
    S("Ben Ostrow", 13, "10:00", "What time is the hearing?"),
    S("Ben Ostrow", 13, "10:01", "Where can I read the proposal?"),
  ], best=[None]),
]
