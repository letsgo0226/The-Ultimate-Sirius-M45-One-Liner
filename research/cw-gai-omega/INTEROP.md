# CW–GAI–Ω: offline cross-project compatibility gate

**Gate: DO NOT CONNECT.** Compatibility of checksums and bounded replay does
not establish compatibility of success, failure, authority, or completion.

## Fixed remote evidence

| Source | Commit | Actual local result |
|---|---|---|
| [Notes #55](https://github.com/letsgo0226/Notes/pull/55) GAI–UMMS | `10c568306b359d4bf784416347cf57bd9c468178` | 13 upstream tests passed. Exhausting retries is terminal failure, and the dependent task stays blocked. |
| [Notes #50](https://github.com/letsgo0226/Notes/pull/50) DORA–NET | `9e021d7ec3568572c3e64f2103b42dd528d3a939` | Exact source regeneration and eight-node ZIP verified. The topology is not a CW checkpoint. |
| [M45-Doraemon #4](https://github.com/letsgo0226/M45-Doraemon/pull/4) DORA–EDU | `02c6beece43edf5328d3c8ecb2b90a317540c132` | v0.1/v0.2 test suites independently reran, respectively 6 and 7 tests passed. Those models are offline and do not attest to real educational outcomes. |
| [M45 #93](https://github.com/letsgo0226/The-Ultimate-Sirius-M45-One-Liner/pull/93) CW | `531fe0c7da448b1052b1ec5ab57534a649f149d8` | Additional 8 explicit cross-project checks include a confirmed unsafe *mapping*, not execution of a real resident task. |

The counterexample uses the public synthetic GAI–UMMS fixture's 2 failed attempts.
A naive mapping from two upstream attempts to two CW work units reaches zero
remaining work and releases its dependent; the upstream GAI–UMMS verifier
correctly does not release that dependent. Future adapters must model
`succeeded`, `failed`, `stopped`, and `unknown` separately and require a verified
success receipt from every prerequisite. The current numeric Quine is unchanged
and cannot authorize real jobs. SHA-256 only attests equality to supplied bytes;
the tested claims are limited to these pinned offline artifacts.

## Existing schedule evidence

Notes default branch pin `a8ceb72b1ac49d6f7c64e5854115d081236eb326` has a
[cosmic-love-tm workflow](https://github.com/letsgo0226/Notes/blob/a8ceb72b1ac49d6f7c64e5854115d081236eb326/.github/workflows/cosmic_love_tm.yml)
with a five-minute cron. The same-head API reports a completed successful
scheduled run of that named workflow. It is a legacy check suite, not a
general scheduler. The draft #55 file proposes a bounded extra synthetic check
within the existing job; do not confuse this draft with what default-branch
cron actually ran. No resource admission, workflow invocation, change or
increased execution was attempted. M45 #91 is a separate PR validation suite.

## Reproduce

Extract only the pinned paths into scratch folders:
`runnotes/research/gai-umms`, `rundnet/research/dora-net-omega`, and
`runedu/dora-edu`. From their parent, verify
`sha256sum -c /path/to/UPSTREAM-SHA256SUMS`. Run
`python3 -B /path/to/verify_interop.py runnotes/research/gai-umms rundnet/research/dora-net-omega`
with the verifier adjacent to the original CW core and model. Run
`python3 -B test_offline.py` in the extracted GAI–UMMS directory and
`python3 -B -m unittest -v` separately in each extracted DORA–EDU version.
Only stdout, scratch ZIP output and temporary test files are involved.
