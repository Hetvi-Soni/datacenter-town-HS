"""PROPOSED fix, NOT applied anywhere. Tested offline only.

Problem: in run_gpt_prompt_daily_plan the prompt ends with "1) wake up ... 2)".
gpt-4.1-mini often starts its reply with "2)" again. The current __func_clean_up
splits on ")", the first piece is "2", stripping the digit leaves "", and
i[-1] raises IndexError. The validator then rejects the reply, all 5 retries
fail the same way, and the generic fail-safe plan is used.

Offline replay of the 8 real prompts (32 replies per model):
  gpt-4.1-mini: current parser 1/32 usable, this parser 29/32
  gpt-4o-mini : current parser 30/32 usable, this parser 32/32
Not yet confirmed in a full simulation run.

To apply: replace __func_clean_up in run_gpt_prompt_daily_plan with new_clean_up
(the existing validator already rejects a reply when clean-up raises).
"""
import re


def old_clean_up(gpt_response):
    cr = []
    for i in gpt_response.split(")"):
        if i[-1].isdigit():
            i = i[:-1].strip()
            if i[-1] == "." or i[-1] == ",":
                cr += [i[:-1].strip()]
    return cr


def new_clean_up(gpt_response):
    """The prompt already ends with "1) ... 2)", so a reply may start mid-item
    or with "2)". Cut off any chatter after the list, split on "N)", keep items
    that contain a time, and raise if fewer than 3 items survive so the existing
    retry loop runs."""
    text = gpt_response.strip()
    text = re.split(r"\n\s*\n", text)[0] if re.match(r"^\s*\d+\)", text) else text
    text = text.replace("\n", " ")
    if not re.match(r"^\s*\d+\)", text):
        text = "2) " + text
    parts = re.split(r"\s*\b\d{1,2}\)\s*", text)
    out = [p.strip().rstrip(",.;").strip() for p in parts if p.strip()]
    out = [p for p in out if re.search(r"\d", p) and len(p) < 220]
    if len(out) < 3:
        raise ValueError("not a usable plan")
    return out
