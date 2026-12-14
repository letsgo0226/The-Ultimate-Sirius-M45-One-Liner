# CW–GAI–Ω: verified-success gate, offline candidate

This addresses the failed-retry counterexample in INTEROP.md. A resident's
local steps reaching zero, or its log being terminal, is not evidence of
success. The new sidecar exchanges only a decision, never an executable task.

`decision(Authority(...), receipt_bytes, stop=...)` returns
`ELIGIBLE_OFFLINE` exactly when a validated, terminal receipt explicitly
marks each required upstream task `ok`, no stop is in force, and all bindings
match. A failure, blocked task, missing result, stopped task, pending retry,
unknown outcome, nonterminal report, or mismatched binding blocks eligibility.
A successful prerequisite can still be used when a different, nonrequired task
failed; terminal does not imply all tasks succeeded. The staged Quine planner
remains separate and unchanged.

## Trust boundary

The worker does not write the Authority. The caller must obtain the current
scope, dependent job, epoch, registry digest, independent verifier version,
latest trusted tip, allowlisted dependency IDs, stop signal and exact receipt
digest from a trusted source independent of workers. An issuer must **first**
independently replay the upstream log against the expected tip, **then** bind
the resulting typed outcome report to the authorized scope and job, and record
the receipt digest through that separate authority. A self-supplied checksum
or the receipt's own claim of its origin does not qualify. The proof is
conditional on the caller having current, trustworthy authority data: this
module does not implement issuance, signing, revocation storage, an atomic
consume-once ledger, or remote authentication. It will not detect a common
rollback of both authority and receipt if the caller supplies both as current.
Eligibility can be read again with the same trusted input and is never itself
authorization to execute. Real cross-run/budget/identity safeguards and human
review remain gates before any Actions connection.

## Reproduce

Run `python3 -B verify_success_gate.py PATH_TO_PINNED_GAI_UMMS` using
the `research/gai-umms` directory extracted from
[Notes Draft #55](https://github.com/letsgo0226/Notes/pull/55) at
`10c568306b359d4bf784416347cf57bd9c468178`. The harness copies only the
three digest-pinned offline fixture files into a fresh temp directory before
calling their pinned CLI entry points. It anchors the real verifier to the
fixture's existing terminal tip; it tests a truncated prefix and a worker
claiming success on a known failure, then tests the gate on verified output
and enumerates a synthetic two-prerequisite matrix. Invalid, forged, wrong-
scope, wrong-epoch, wrong-tip and stop cases are included. No cloud jobs,
network execution, workflow changes, merges or deployment are part of the
tests. `SUCCESS-GATE-TESTS.txt` contains the observed count, not a CI result.
