# GM-LIFE-Ω v0.1
Bounded PubMed discovery for GlyNAC and ergothioneine. No treatment, dosage, longevity or synergy claims. Search hits are candidates, not verified trials. Raw responses and exact queries are retained for replay. Recent 50 results per query only; indexing and search limitations apply. Human review must establish population, intervention, comparator, outcomes, risk of bias, adverse events and effect sizes. No automatic clinical ranking.
Run offline parser tests: python3 -m unittest discover -s research/gm-life
Run online: python3 research/gm-life/search.py (fresh working directory).
Workflow proposal is intentionally inactive. After independent review and budget approval, copy it to .github/workflows/gm-life.yml. Scheduled runs require default-branch workflow. No paid APIs, no secrets, no personal health data. Runner usage may be subject to GitHub limits. No merge or activation authorized here.

The exact search ranks a supplied finite list against a sufficient global
contraction check. Its independent certificate replays all report fields
(including rejected rows and tied optima). Neither absence of a passing
contraction certificate nor an empty list refutes an unrestricted hypothesis.
For a closed deterministic finite model, `orbit_finite.decide(model, q0)`
checks the reachable cycle for model ELAC and checks both transient and cycle
for model ELMSC; neither check makes a human claim.

After discovery, run `python3 research/gm-life/replay_evidence.py gm-life-results`.
This checks report/snapshot consistency and the conservative claim limits, not source
authenticity, trial quality, or clinical efficacy. See [the human evidence baseline](evidence-baseline.md)
for manually reviewed examples and the unresolved combination question.
