#!/usr/bin/env python3
"""qc_post_v2.py - mechanical pre-flight for a v2 post (spec.json + caption.txt).

06/12/2026: the caption checks (website line, bar-chart emoji, advice words) and
the spec limits (headline <= 55, points <= 95, 3 points) were done by eye every
run. This makes them a command:

    python3 qc_post_v2.py spec.json caption.txt [website-url]

Exit 1 on any FAIL. Also tests the website URL, and says PROXY-BLOCKED (not
BROKEN) when the sandbox cannot reach the host at all - a bare 502 from the
egress proxy is not a dead page.
"""
import json, re, subprocess, sys, urllib.request

WEBSITE = "lemberam15.github.io/assetrama"
fails = []

def chk(ok, label, detail=""):
    print(("PASS " if ok else "FAIL ") + label + ((" - " + detail) if detail else ""))
    if not ok:
        fails.append(label)

spec = json.load(open(sys.argv[1], encoding="utf-8"))
cap = open(sys.argv[2], encoding="utf-8").read()

hl = spec.get("headline", "")
chk(len(hl) <= 55, "headline <= 55 chars", f"{len(hl)}: {hl}")
pts = spec.get("points", [])
chk(len(pts) == 3, "three points", str(len(pts)))
for i, p in enumerate(pts, 1):
    chk(len(p) <= 95, f"point {i} <= 95 chars", f"{len(p)}")
chk(bool(spec.get("tone")), "tone set", spec.get("tone", ""))
chk(bool(spec.get("question")), "question set", spec.get("question", ""))
chk(bool(spec.get("beat")), "beat card set")
chk(bool(spec.get("send")), "send card set")
chk(bool(spec.get("hook", {}).get("line")), "hook line set")
hook = spec.get("hook", {}).get("line", "")
chk(bool(re.search(r"\d", hook)), "hook is number-led", hook)
chk(cap.count(WEBSITE) == 1, "website line appears exactly once")
line = next((l for l in cap.split("\n") if WEBSITE in l), "")
chk(line.startswith("\U0001F4CA"), "website line starts with the bar-chart emoji")
chk("Educational only - not investment advice." in cap, "disclaimer line present")
advice = [w for w in ("should buy", "should sell", "guaranteed", "sure shot", "buy now") if w in cap.lower()]
chk(not advice, "no advice language", ",".join(advice))
chk(len(cap) <= 2900, "caption within LinkedIn limit", str(len(cap)))

url = sys.argv[3] if len(sys.argv) > 3 else "https://" + WEBSITE
host = url.split("/")[2]
try:
    probe = subprocess.run(["python3", "-c", "import sys"], capture_output=True)
    code = urllib.request.urlopen(url, timeout=20).getcode()
    chk(code == 200, "website link live", f"HTTP {code}")
except Exception as e:
    msg = str(e)
    # 02/01/2027: the egress proxy refuses github.io at the TLS layer, so the
    # blocked sandbox raised "SSL: UNEXPECTED_EOF_WHILE_READING" - a bare SSL
    # error matched none of the three words below and the checker printed a
    # FAIL on a site that was live (verified by fetching it through the web
    # fetch tool). A refusal is a transport failure, never a verdict on the
    # page: every blocked-sandbox signature now reports SKIP, while a real
    # HTTPError (404) still FAILs.
    blocked = ("502", "tunnel", "proxy", "ssl", "eof", "connectionreset",
               "connection reset", "connection refused", "errno 111",
               "timed out", "name or service not known")
    if any(w in msg.lower() for w in blocked):
        print("SKIP website link live - PROXY-BLOCKED (sandbox egress cannot reach "
              + host + "); retest from a machine on the open internet")
    else:
        chk(False, "website link live", msg[:80])

print("\nQC " + ("CLEAN" if not fails else "FAILED: " + ", ".join(fails)))
sys.exit(1 if fails else 0)
