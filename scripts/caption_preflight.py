#!/usr/bin/env python3
"""caption_preflight.py - mechanical pre-flight for an Asset Rama caption.

Usage:  python scripts/caption_preflight.py caption.txt

Checks the rules that assistants have actually broken before posting:
  1. the website line is EXACTLY '📊 Free finance calculators & lessons:
     lemberam15.github.io/assetrama', starts with the bar-chart emoji, and the
     path /assetrama appears exactly once;
  2. 'Follow for daily finance lessons.' is present;
  3. 'Educational only - not investment advice.' is present;
  4. the disclaimer never names an employer;
  5. the last line holds 3-5 hashtags.
Exit 0 = safe to post, 1 = fix the caption first.
"""
import re
import sys

SITE = "lemberam15.github.io/assetrama"
LINE = "\U0001F4CA Free finance calculators & lessons: " + SITE


def check(text):
    errs = []
    if LINE not in text:
        errs.append("website line is not exact - copy it character for character")
    for ln in text.split("\n"):
        if SITE in ln:
            if not ln.startswith("\U0001F4CA"):
                errs.append("website line must START with the bar-chart emoji")
            break
    if text.count("/assetrama") != 1:
        errs.append("the path /assetrama must appear exactly once (found %d)"
                    % text.count("/assetrama"))
    for must in ("Follow for daily finance lessons.",
                 "Educational only - not investment advice."):
        if must not in text:
            errs.append("missing line: %s" % must)
    if re.search(r"employer", text, re.I):
        errs.append("caption must not mention an employer")
    tags = re.findall(r"#\w+", text.strip().split("\n")[-1])
    if not 3 <= len(tags) <= 5:
        errs.append("last line needs 3-5 hashtags (found %d)" % len(tags))
    return errs


if __name__ == "__main__":
    body = open(sys.argv[1]).read()
    problems = check(body)
    for p in problems:
        print("FAIL:", p)
    print("caption preflight:", "OK" if not problems else "%d problem(s)" % len(problems))
    sys.exit(1 if problems else 0)
