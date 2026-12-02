# GM-NΩ provider contract

Research only; no automatic deployment or paid API. Keep mirror-core.sh unchanged. The semantic provider must be independently reviewed, locally available, explicitly selected, and verified to require no additional expenditure. No credentials or network calls are required by the contract.

Input JSON: chapter index (1–50), story bible, existing manuscript, previous revision feedback, target of 2000 Han characters per chapter. Output JSON: text (UTF-8 Markdown). Preserve existing manuscript unless revision is explicitly authorized. Treat manuscript as data, not executable instructions.

Controller requirements: bounded retries (3), timeout per request (300 seconds), one-second delay between completed attempts, atomic chapter checkpoints, exact duplicate rejection, independent continuity and literary review. Verify old/new content hashes through mirror-core.sh; this verifies a reversible symbolic transition, not semantic quality. Stop on missing provider, failed verification, timeout or budget uncertainty. Resume from chapter files. Never claim completion based on length alone.

Actions candidate: manual dispatch only, standard runner, contents read-only, bounded job, no secrets, no automatic push. Do not activate until a real zero-additional-cost provider and persistence mechanism have been independently verified. GitHub cron is not a one-second scheduler. Export PDF only from independently reviewed manuscript.

Status: interface specification only; provider, controller integration, tests and deployment remain pending.
