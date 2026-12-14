"""Run against public Notes #55 fixture, pinned to 10c568306b359d4bf784416347cf57bd9c468178."""
from dataclasses import replace
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from success_gate import Authority, canonical, decision

PINS = {
    "verify.py": "35239599c86a313999aa06d796c7a793b77ecae0d7c07b1d711ac594be81bdbb",
    "fixture.json": "01e84f3b66405f85dabc83095eab3a0188d04ccb1ab09f6b9e6bd009221f9f88",
    "runner.py": "f4dc55b7ac4c3c09e491983baf6e3c5bf60b7b880df10f09e72d82886aaa0972",
}
TIP = "a1a7736d2e61cd66a932067b538fd8f94f1df3bd818d1136339d670143c466ac"
CAMPAIGN = "cw-gai-fixture"
EPOCH = 7
count = 0


def digest(b):
    return sha256(b).hexdigest()


def eq(actual, expected, label):
    global count
    if actual != expected:
        raise AssertionError((label, actual, expected))
    count += 1


def cert(report, job):
    # Demo of a separate issuer. Production trust is not furnished by this test.
    return dict(schema=1, scope=CAMPAIGN, job=job, epoch=EPOCH,
                registry=report["registry"], verifier=PINS["verify.py"],
                tip=report["tip"], status=report["status"], tasks=report["tasks"])


def auth(report, job, raw, deps):
    return Authority(CAMPAIGN, job, EPOCH, report["registry"], PINS["verify.py"], TIP, digest(raw), deps)


root = Path(sys.argv[1]).resolve()
with TemporaryDirectory() as d:
    d = Path(d)
    for filename, pin in PINS.items():
        source = (root / filename).read_bytes()
        eq(digest(source), pin, filename)
        (d / filename).write_bytes(source)
    runner = [sys.executable, "-IB", str(d/"runner.py"), str(d/"fixture.json")]
    verifier = [sys.executable, "-IB", str(d/"verify.py"), str(d/"fixture.json")]
    for budget, name in ((48, "full.json"), (3, "short.json")):
        subprocess.run([*runner, str(budget), str(d/name)], check=True, capture_output=True, timeout=5)
    full = subprocess.run([*verifier, str(d/"full.json"), TIP], check=True, capture_output=True, timeout=5)
    report = json.loads(full.stdout)
    eq(report["status"], "TERMINAL", "terminal verifier result")
    short = subprocess.run([*verifier, str(d/"short.json"), TIP], capture_output=True, timeout=5)
    eq(short.returncode != 0, True, "terminal pin rejects prefix")
    check = json.loads((d/"full.json").read_bytes())
    for ev in check["events"]:
        if ev["task"] == "exhaust" and ev["outcome"] == "failed":
            ev["outcome"] = "ok"
    (d/"untrue.json").write_bytes(canonical(check))
    eq(subprocess.run([*verifier,str(d/"untrue.json"),TIP],capture_output=True,timeout=5).returncode != 0,
       True, "independent verifier rejects false success")

r = cert(report, "child")
raw = canonical(r)
a = auth(report, "child", raw, ("retry", "compose"))
eq(decision(a, raw, stop=False), "ELIGIBLE_OFFLINE", "confirmed successes")
eq(decision(replace(a, prerequisites=("retry","exhaust")), raw, stop=False), "BLOCK_PREREQUISITE", "known failure")
eq(decision(replace(a, prerequisites=("blocked",)), raw, stop=False), "BLOCK_PREREQUISITE", "blocked task")
eq(decision(replace(a, prerequisites=("not-in-registry",)), raw, stop=False), "BLOCK_PREREQUISITE", "missing evidence")
eq(decision(a, raw, stop=True), "STOPPED", "stop veto")
eq(decision(a, raw, stop=None), "BLOCK_AUTHORITY", "unknown stop")
eq(decision(a, raw, stop=0), "BLOCK_AUTHORITY", "ambiguous stop")
eq(decision(None, raw, stop=False), "BLOCK_AUTHORITY", "absent authority")
eq(decision(a, b"", stop=False), "BLOCK_RECEIPT", "empty receipt")
eq(decision(a, b"x"*8193, stop=False), "BLOCK_RECEIPT", "oversized receipt")
eq(decision(a, raw + b" ", stop=False), "BLOCK_DIGEST", "changed bytes")
for field, value in (("scope","alternate"), ("job","neighbor"), ("epoch",EPOCH+1),
                     ("registry","1"*64), ("verifier","2"*64), ("tip","3"*64)):
    eq(decision(replace(a, **{field:value}), raw, stop=False), "BLOCK_SCOPE", "changed " + field)
for deps in ((), ("retry","retry"), ("!",), ("retry",)*33):
    eq(decision(replace(a, prerequisites=deps), raw, stop=False), "BLOCK_AUTHORITY", "bad requirement list")
for data in (raw+b"\n", b'{"schema":1,"schema":1}', b"\xff", b"["*4000, b"null",
             canonical(dict(r, action="execute")), canonical(dict(r,tasks={"retry":True}))):
    eq(decision(replace(a, receipt_sha256=digest(data)), data, stop=False), "BLOCK_RECEIPT", "bad receipt")
for field, value in (("schema",True),("epoch",True)):
    data = canonical(dict(r, **{field:value}))
    eq(decision(replace(a, receipt_sha256=digest(data)), data, stop=False), "BLOCK_SCOPE", "bool version/epoch")

all_states = ("ok", "failed", "blocked", "unknown", "stopped", "retry", "pending", None)
for x, y, phase in product(all_states, all_states, ("TERMINAL","BUDGET_PREFIX","unknown")):
    statuses = {k:v for k,v in {"retry": x, "compose": y, "other":"failed"}.items() if v is not None}
    strict = x == y == "ok" and phase == "TERMINAL"
    data = canonical(dict(r,tasks=statuses,status=phase))
    # This oracle enumerates even synthetic receipts trusted solely for this test.
    eq(decision(replace(a,receipt_sha256=digest(data)),data,stop=False),
       "ELIGIBLE_OFFLINE" if strict else "BLOCK_PREREQUISITE", (x,y,phase))
forged = canonical(dict(r,tasks=dict(r["tasks"],exhaust="ok")))
eq(decision(replace(a, prerequisites=("exhaust",)), forged, stop=False), "BLOCK_DIGEST", "self-hashed false success is not pinned")
print(f"PASS: {count} success-gate checks; no jobs dispatched")
