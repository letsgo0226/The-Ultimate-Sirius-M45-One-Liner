# CW–GAI–Ω: bounded digital clockwork (offline research)
 
This candidate is a discrete model, not a deployment, general-purpose job runner,
or implementation of fictional technology. The ethical motto is an orientation,
not a theorem. The permissible uses are offline nonviolent research that respects
human rights and seeks verifiable reductions in harm. No effects in the world or
progress on any SDG are inferred from the test fixtures.

## Run locally

```sh
sh CW_GAI_Omega.sh > /tmp/cw-quine.sh
cmp CW_GAI_Omega.sh /tmp/cw-quine.sh
sha256sum -c SHA256SUMS
python3 verify.py
python3 verify_baseline.py # requires the two pinned Git commits, no network
```

The 1,221-byte ASCII Shell Quine includes the bounded planner and a reversible
base-257 byte codec. Encoding uses the sentinel 1 and digits 1–256; decoding
extracts a positive digit with `divmod(N-1,257)` and checks for the sentinel.
This compression target applies only to the core, not the controller, data,
manifest or tests. Quine output goes to stdout, never another machine. No external
library, service, identity, secrets, or scheduled start is required.

The planner accepts a CPU-independent *logical* budget (at most 128 reductions)
and up to 32 residents represented by remaining work and precedences. This is
not a meter of cloud minutes. It does not import, evaluate, or shell out to
resident data. The offline model compiles a closed typed catalog into jobs;
repeated `(pinned content digest, task ID)` is rejected even under another name.
Predecessors must have lower indices, so cycles are refused. Ready jobs use
round-robin selection. A completed prerequisite exposes only the model's
completion fact; no remote outputs are read or written.

The controller protects the budget across slices, binds each checkpoint to the
core, controller and catalog digests, and independently replays each trace.
A stop signal prevents progress in that invocation and in subsequent *trusted*
continuations. Resume requires the latest SHA-256 from an independent trusted
caller. Read-only SHA does not authenticate anyone, guarantee freshness, prove
consent, or make a writable store tamper-proof. No trusted latest store, private
records, real authority, external effect, physical control, or concurrency
protocol is implemented. Existing capsules must not be auto-imported as jobs.
Fresh starts are permitted only as explicit offline fixtures; a live host would
need to enforce the stop decision outside both workers and their snapshots.

## Evidence and safeguards

A valid step decreases both budget and the sum of remaining work by one. Moving
the cursor to the successor ensures a continuously ready resident is serviced
within at most the resident count of executed steps, provided enough budget
remains and no stop occurs. No bound is claimed for unknown work outside this
model. Admissible terminal states are fixed points; they need not be unique.
For example, the same resident set with initial budget zero can terminate with
incomplete work; with sufficient budget it can terminate completed. This is a
counterexample to an inference from termination to global optimality or to
convergence to an identical terminal state. Stop authority and validation are
outside the transition rule; no reflection or retry may rewrite them.

Composer and verifier paths differ: the shell implementation scans offsets;
the black-box regression uses a rotating deque, and the controller reconstructs
a trace from eligible sets and distances. Tests cover exhaustive small
transition/dependency cases, 32-resident load, budget slices, scope change,
rollback, hash mismatch, forged history, cycle attempts, duplicate identities,
unexpected schema fields, and persistent stop. Cross-shell testing is on a
single Linux platform and does not establish general cross-platform behavior.

## Integration evidence

- [GAI draft #91](https://github.com/letsgo0226/The-Ultimate-Sirius-M45-One-Liner/pull/91),
  pinned head `c6be8d56406e2a9a655f375ed96d62eeead03b58`: 26 GAI workflows use
  only pull-request validation. The separate ATGC workflow uses dispatch
  and checks the G257 entropy selector, not a general scheduler. No cron
  appears at this pin. The GAI producer/consumer proves a particular
  checkpoint format, not a shared live latest-tip store.
- [NPP draft #93](https://github.com/letsgo0226/The-Ultimate-Sirius-M45-One-Liner/pull/93),
  pinned starting head `b934f0f50a6782bc3bdc367c58157395e58fdd87`: NPP charter
  and DORA–POCKET nonviolent tool proposal. The proposal is not an executable
  interface. The simulator's dependency facts are not access to that tool
  library. `baseline-sha256.json` contains exactly the two snapshots' relevant
  research directories and workflows, not all historical repositories.
- GAI's actual `recover.py consume` reproduced 30 steps and rejected three
  examples. Its historical checks reproduced the 51-file/53-commit snapshot
  and the 1,409-entry manifest with 159 negative cases. Invoke those existing
  checks from their Git checkout using their documented command. In particular
  `python3 -I recover.py` does not see its adjacent `continuity.py`; the
  workflow's non-isolated invocation passes. CW uses its own separate schema,
  and does not claim binary interchange with upstream checkpoints.
- Same-head PR runs were not returned for the two audited heads. This is an
  offline result. No workflow was changed or dispatched, and no permissions
  or runner quota were changed. [GitHub workflow events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)
  and [Actions pricing and usage](https://docs.github.com/en/actions/concepts/billing-and-usage)
  are separate constraints; nominal free runner eligibility is not a measured
  allocation or authorization for a cross-repository execution service.

## Stages and gates

| Stage | Reproducible result / open limit |
|---|---|
| ST00 | Scope and original pinned versions; no original replacement |
| ST01 | Audited the two draft heads and trigger types; no compatible found Actions schedule |
| ST02 | One-line exact Quine and local reversible encoding |
| ST03 | Bounded deterministic planner and precedence graph |
| ST04 | Finite resident cooperation and model results; real tool-library adapters pending |
| ST05 | External-tip checkpoint design and tested replay; durable/latest cross-run authority pending |
| ST06 | Duplicate, stop, false checkpoint and malformed-input tests; no live scheduler integration |
| ST07 | Local GAI history, manifest and resume replay; wider provenance and per-module compatibility pending |
| ST08 | Independent finite oracle, bounded termination and non-unique terminal counterexample; higher-order and mirror-tableau research not complete |
| ST09 | Draft review candidate, no independent human sign-off or full-system acceptance |
| STΩ | Add only pinned, authorized modules with independent regression and known zero incremental resources; stop on conflicts or unknown authorization. No new schedules, merge, network dispatch or deployment. |
