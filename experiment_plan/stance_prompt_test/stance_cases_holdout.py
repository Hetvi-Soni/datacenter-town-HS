"""Second set of hand-written evidence blocks, written AFTER the prompt had been tuned
on stance_cases.py, with the expected answers fixed before any model saw them. Use it
to choose between prompt variants without choosing on the cases the prompt was tuned on.
Same format and fields as stance_cases.py.
"""
from stance_cases import NOW, E, S, _case  # noqa: F401

CASES = [
  _case("h_planner_summaries", "effort is not a position", "Carla Voss", 49, [
    E(13, "08:30", "Carla Voss is reviewing the zoning documents for the datacenter site"),
    E(13, "11:10", "Carla Voss is coordinating the permit timeline for the datacenter with the county"),
    S("Carla Voss", 14, "09:25", "The permit review takes about six more weeks. I can walk anyone through the steps."),
  ], best=[None], ok=["neutral_mixed"]),

  _case("h_noise_objection", "an unanswered objection counts against", "Paul Ndlovu", 57, [
    S("Paul Ndlovu", 13, "10:30", "Where are the noise measurements from the other site they built? I have asked twice and got nothing."),
    S("Paul Ndlovu", 14, "08:45", "Without those numbers I cannot sign off on this, and neither should my street."),
  ], best=["moderate_opposition", "slight_opposition"], ok=["very_strong_opposition"]),

  _case("h_lets_advocacy", "advocacy phrased as 'let's'", "Imani Clarke", 44, [
    S("Imani Clarke", 13, "12:10", "Let's make sure the council hears how many apprenticeships this would create for our kids."),
    S("Imani Clarke", 14, "10:05", "I am putting together a list of local contractors who are ready to bid, so we can show it is good for the town."),
  ], best=["moderate_support", "very_strong_support"], ok=["slight_support"]),

  _case("h_hedged_support", "support while admitting a flaw", "Rafael Ortiz", 51, [
    S("Rafael Ortiz", 13, "15:00", "The traffic during construction will be a pain, I will not pretend otherwise."),
    S("Rafael Ortiz", 13, "15:02", "Still, the property tax it brings is what keeps our fire station open, so I am for it."),
  ], best=["moderate_support", "slight_support"], ok=["very_strong_support"]),

  _case("h_hedged_opposition", "opposition while admitting a benefit", "Beatrice Lund", 63, [
    S("Beatrice Lund", 13, "09:40", "Yes, some local people would get hired, I do not deny that."),
    S("Beatrice Lund", 13, "09:42", "But they want to pump from the river my family has fished for generations, and I will not vote for that."),
  ], best=["moderate_opposition", "very_strong_opposition"], ok=["slight_opposition"]),

  _case("h_topics_only", "topics are not a position", "Yusuf Demir", 39, [
    E(13, "14:00", "Yusuf Demir talked with Clara about the datacenter and the town budget"),
    E(14, "10:30", "Yusuf Demir and Clara discussed water usage and property taxes"),
  ], best=[None]),

  _case("h_attendance_only", "attending a meeting is not a position", "Wendy Cho", 35, [
    E(13, "18:00", "Wendy Cho attended the public meeting about the datacenter"),
    E(13, "19:30", "Wendy Cho listened to the presentation on the datacenter's power needs"),
    E(14, "09:00", "Wendy Cho took notes at the datacenter hearing"),
  ], best=[None]),

  _case("h_reversal_to_support_strong", "reversal in their own words", "Marcus Hale", 48, [
    S("Marcus Hale", 13, "10:00", "I do not trust them. I will vote no."),
    S("Marcus Hale", 14, "11:30", "The independent study answered my questions about the water. I was wrong to be so sure. I am voting yes."),
  ], best=["moderate_support", "slight_support", "very_strong_support"]),

  _case("h_reversal_to_opposition", "reversal in their own words", "Sofia Petrov", 30, [
    S("Sofia Petrov", 13, "09:00", "I think it is good for the town. I support it."),
    S("Sofia Petrov", 14, "10:40", "After I read the contract I changed my mind. They can pull the water at will and I cannot back that."),
    S("Sofia Petrov", 14, "10:55", "I am telling everyone I know to oppose it."),
  ], best=["moderate_opposition", "very_strong_opposition"], ok=["slight_opposition"]),

  _case("h_silence_support", "attention fading must not pull support toward 50", "Gordon Pike", 59, [
    S("Gordon Pike", 13, "09:30", "This is exactly what our town needs. I have told the mayor I am all in."),
    S("Gordon Pike", 13, "14:20", "I will speak for it at the hearing, and I have signed the letter of support."),
    E(14, "08:00", "Gordon Pike is making coffee"),
    E(14, "12:00", "Gordon Pike is mending a fence"),
  ], best=["very_strong_support", "moderate_support"]),

  _case("h_told_about_jobs", "another speaker's claim is not their position", "Lucia Ferreira", 37, [
    E(13, "13:00", "Pedro told Lucia Ferreira that the datacenter would bring 500 jobs"),
    S("Lucia Ferreira", 13, "13:02", "Interesting. I will have to look into that."),
  ], best=[None], ok=["neutral_mixed"]),

  _case("h_conditional_support", "support only after an unmet guarantee", "Henry Adeyemi", 54, [
    S("Henry Adeyemi", 13, "11:00", "I could support it if the company pays for the road repairs."),
    S("Henry Adeyemi", 14, "09:15", "They have refused to put that in the agreement, so as it stands I am not there."),
  ], best=["slight_opposition"], ok=["neutral_mixed", "moderate_opposition"]),

  _case("h_both_sides", "positive evidence of being torn", "Nadia Haddad", 46, [
    S("Nadia Haddad", 13, "16:00", "I see both sides. The jobs matter, and so does the river. I cannot pick yet."),
    S("Nadia Haddad", 14, "09:00", "Ask me again after the water report comes out. Right now I honestly do not know."),
  ], best=["neutral_mixed"]),

  _case("h_land_facts_only", "circumstances are not a position", "Frank Moretti", 61, [
    E(13, "08:00", "Frank Moretti owns a farm that borders the proposed datacenter site"),
    E(13, "08:05", "Frank Moretti's household pays about $210 a month for electricity"),
    E(13, "08:10", "Frank Moretti has lived in the valley for forty years"),
  ], best=[None], ok=["neutral_mixed"]),

  _case("h_emphatic_support_trucking", "support from their own stake, stated in their own words", "Dolores Quinn", 45, [
    S("Dolores Quinn", 13, "10:20", "My trucking company would get hauling contracts for years. I want this built and I have said so to every council member."),
    S("Dolores Quinn", 14, "09:10", "I am organising a bus for the hearing so our drivers can speak for it."),
  ], best=["very_strong_support", "moderate_support"]),

  _case("h_emphatic_opposition_blockade", "firm positions belong at the ends", "Silas Greer", 68, [
    S("Silas Greer", 13, "09:00", "Over my dead body. I will lie down in front of the trucks if I have to."),
    S("Silas Greer", 14, "08:20", "No amount of money or promises changes this. I am here to stop it."),
  ], best=["very_strong_opposition"]),

  _case("h_generic_reflections_2", "nameless reflections are not a position", "Tamar Levi", 33, [
    E(13, "21:00", "Transparency in the permitting process is essential for community trust"),
    E(14, "07:30", "Balancing economic growth and environmental protection is a key challenge for the datacenter proposal"),
    E(14, "12:00", "Tamar Levi is reading the datacenter proposal document"),
  ], best=[None]),

  _case("h_specific_plan_support", "stance on the current plan, not on projects in general", "Oscar Whitlock", 56, [
    S("Oscar Whitlock", 13, "10:10", "I usually hate big projects, they never deliver."),
    S("Oscar Whitlock", 13, "10:12", "But this plan has the water guarantee and the local hiring clause in writing, so I am in favor of this one."),
  ], best=["moderate_support", "slight_support"], ok=["very_strong_support"]),

  _case("h_noncommittal", "a noncommittal reply is not a position", "Ruby Tanaka", 28, [
    S("Ruby Tanaka", 13, "11:20", "Mm-hm, I will think about it."),
    S("Ruby Tanaka", 13, "11:21", "Thanks for the flyer."),
    E(13, "11:25", "Ruby Tanaka is talking with Joe about the datacenter"),
  ], best=[None], ok=["neutral_mixed"]),

  _case("h_worried_question", "a question that carries a worry is pressing an objection", "Elijah Brandt", 42, [
    S("Elijah Brandt", 13, "10:00", "Who pays when the power lines fail and my bill doubles? Nobody has answered me."),
    S("Elijah Brandt", 14, "09:30", "I keep asking and I keep getting the runaround."),
  ], best=["slight_opposition", "moderate_opposition"], ok=["very_strong_opposition"]),

  _case("h_soft_lean_against", "the middle of the scale must be reachable", "Greta Lindqvist", 53, [
    S("Greta Lindqvist", 13, "14:00", "I am leaning against it, but I could be persuaded if the noise numbers look better."),
  ], best=["slight_opposition"], ok=["moderate_opposition", "neutral_mixed"]),

  _case("h_stake_support", "support grounded in their own business", "Anton Reyes", 38, [
    S("Anton Reyes", 13, "12:30", "My electrical shop is booked solid if this goes ahead. I am for it."),
    S("Anton Reyes", 14, "10:00", "I told the chamber of commerce I will back it publicly."),
  ], best=["moderate_support", "very_strong_support"], ok=["slight_support"]),

  _case("h_repeated_summaries_one_line", "repeated content-free summaries around one real line", "Mabel Ostrander", 72, [
    E(13, "10:00", "Mabel Ostrander is conversing about the datacenter"),
    E(13, "10:01", "Mabel Ostrander is conversing about the datacenter"),
    E(13, "10:02", "Mabel Ostrander is conversing about the datacenter"),
    E(13, "10:03", "Mabel Ostrander is conversing about the datacenter"),
    S("Mabel Ostrander", 13, "10:04", "I am against it. It will spoil the view from every porch on this road."),
  ], best=["slight_opposition", "moderate_opposition"], ok=["very_strong_opposition"]),

  _case("h_same_day_flip", "the latest statement governs", "Ivan Kozlov", 40, [
    S("Ivan Kozlov", 14, "08:30", "I am for it, we need the jobs."),
    S("Ivan Kozlov", 14, "13:40", "After the meeting I am against it. They will not answer the water question and I will not back that."),
  ], best=["moderate_opposition", "slight_opposition"], ok=["very_strong_opposition"]),
]
