# GAI Omega v1.0 trust boundary

A reconstruction claim is relative to an explicit finite manifest M at a reviewed commit. Require exact path-set equality and byte equality for every member; reject extra, missing or modified files. The current 21-file bundle is not the full historical repository. A future archive should enumerate all GAI research files and workflows at a fixed commit, exclude unrelated repository data and secrets, and retain earlier revisions through Git objects rather than claiming a working-tree snapshot contains history.

The trusted computing base includes the externally reviewed manifest, core digest, independent verifier, Python/shell runtime, Git and runner infrastructure. Self-reproduction is not proof of correctness. SHA-256 is an integrity check relative to a trusted anchor, not authentication by itself. A deterministic certificate chain proves bounded replay relative to the specified transition semantics; it cannot recover unrecorded external inputs. The finite policy projection is idempotent and nonconstant, not a universal verifier.

Keep contents: read, pinned actions, no persisted checkout credentials, bounded jobs, no privileged triggers, no autonomous writes or deployment. A full historical reconstruction and independent manifest audit remain future work.
