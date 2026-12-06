# GAI-Ω vΩ reproducible research report

Verified commit: 4840384be2f1d66b0e3bb84355b092d630c2588e
Date: 2026-12-06 UTC
Scope: bounded historical continuity research, not AGI or unbounded persistence.

## Reproduction
Checkout the verified commit in an authorized local clone. Python 3 and POSIX sh required.
```sh
python3 research/gai-omega/omega/continuity.py
python3 research/gai-omega/omega/recover.py consume
python3 research/gai-omega/omega/restore_quine.py
```
The final command uses the versioned base64/zlib payload, not historical Git objects, and invokes the recovered archive verifier in a temporary directory with PATH=/nonexistent. This is not an OS sandbox.

## Observed evidence
All 26 workflows succeeded at the verified commit.
- GAI Omega checkpoint producer: [47617126789](https://github.com/letsgo0226/The-Ultimate-Sirius-M45-One-Liner/actions/runs/47617126789) — success
- GAI Omega v0.3 research: [47617126873](https://github.com/letsgo0226/The-Ultimate-Sirius-M45-One-Liner/actions/runs/47617126873) — success
- GAI Omega v1.1 historical snapshot: [47617126923](https://github.com/letsgo0226/The-Ultimate-Sirius-M45-One-Liner/actions/runs/47617126923) — success
- GAI Omega vOmega continuity: [47617126870](https://github.com/letsgo0226/The-Ultimate-Sirius-M45-One-Liner/actions/runs/47617126870) — success
- GAI Omega v0.6 versioned memory: [47617126961](https://github.com/letsgo0226/The-Ultimate-Sirius-M45-One-Liner/actions/runs/47617126961) — success
- GAI Omega v1.1 stored manifest: [47617126767](https://github.com/letsgo0226/The-Ultimate-Sirius-M45-One-Liner/actions/runs/47617126767) — success
- GAI Omega v0.7 anchored continuity: [47617126882](https://github.com/letsgo0226/The-Ultimate-Sirius-M45-One-Liner/actions/runs/47617126882) — success
- GAI Omega v1.2 historical quine: [47617126769](https://github.com/letsgo0226/The-Ultimate-Sirius-M45-One-Liner/actions/runs/47617126769) — success
- GAI Omega v1.1 historical replay: [47617126941](https://github.com/letsgo0226/The-Ultimate-Sirius-M45-One-Liner/actions/runs/47617126941) — success
- GAI Omega v1.2 offline archive: [47617126844](https://github.com/letsgo0226/The-Ultimate-Sirius-M45-One-Liner/actions/runs/47617126844) — success
- GAI Omega versioned quine recovery: [47617126876](https://github.com/letsgo0226/The-Ultimate-Sirius-M45-One-Liner/actions/runs/47617126876) — success
- GAI Omega v0.8 chain: [47617126921](https://github.com/letsgo0226/The-Ultimate-Sirius-M45-One-Liner/actions/runs/47617126921) — success
- GAI Omega v0.6 bundle: [47617126774](https://github.com/letsgo0226/The-Ultimate-Sirius-M45-One-Liner/actions/runs/47617126774) — success
- GAI Omega v0.9 expanded bundle: [47617126821](https://github.com/letsgo0226/The-Ultimate-Sirius-M45-One-Liner/actions/runs/47617126821) — success
- GAI Omega checkpoint consumer: [47617126983](https://github.com/letsgo0226/The-Ultimate-Sirius-M45-One-Liner/actions/runs/47617126983) — success
- GAI Omega v0.6 research: [47617126775](https://github.com/letsgo0226/The-Ultimate-Sirius-M45-One-Liner/actions/runs/47617126775) — success
- GAI Omega checkpoint anchor: [47617126906](https://github.com/letsgo0226/The-Ultimate-Sirius-M45-One-Liner/actions/runs/47617126906) — success
- GAI Omega v0.8 versioned recovery: [47617126863](https://github.com/letsgo0226/The-Ultimate-Sirius-M45-One-Liner/actions/runs/47617126863) — success
- GAI Omega versioned quine export: [47617126981](https://github.com/letsgo0226/The-Ultimate-Sirius-M45-One-Liner/actions/runs/47617126981) — success
- GAI Omega v0.7 zero scope: [47617126901](https://github.com/letsgo0226/The-Ultimate-Sirius-M45-One-Liner/actions/runs/47617126901) — success
- GAI Omega v0.9 policy projection: [47617127003](https://github.com/letsgo0226/The-Ultimate-Sirius-M45-One-Liner/actions/runs/47617127003) — success
- GAI Omega v0.5 continuity: [47617126810](https://github.com/letsgo0226/The-Ultimate-Sirius-M45-One-Liner/actions/runs/47617126810) — success
- GAI Omega v1.0 candidate: [47617126777](https://github.com/letsgo0226/The-Ultimate-Sirius-M45-One-Liner/actions/runs/47617126777) — success
- GAI Omega bounded CI: [47617126945](https://github.com/letsgo0226/The-Ultimate-Sirius-M45-One-Liner/actions/runs/47617126945) — success
- GAI Omega v0.2 continuity: [47617126845](https://github.com/letsgo0226/The-Ultimate-Sirius-M45-One-Liner/actions/runs/47617126845) — success
- GAI Omega v0.4 unified: [47617126868](https://github.com/letsgo0226/The-Ultimate-Sirius-M45-One-Liner/actions/runs/47617126868) — success

Recovery log: PASS: 53 offline snapshots, 1409 entries, 53 unique blobs, 3 counterexamples, exact archive repack.
PASS: versioned quine exact recovery, fixed SHA-256, 2 export counterexamples.
Earlier consumer run 47616995449: PASS: versioned checkpoint, fixed tip, 30-step resume, 3 counterexamples.
Earlier continuity run 47616790285: PASS: 15 compatible maps, 4 fixed maps; anchored core, bounded chain, 3 counterexamples, nondegenerate projection.

## Fixed anchors
Core: 1637 bytes (limit 2048), SHA-256 17026a7bb31beade7bf0fd6edbad6639a99b76eadcfd6206122c6fce4c422c91.
Historical quine: 470100 bytes, SHA-256 047909f589f6069e1f421ee86cd4ffccf37bed5df0cfd885a3fd7fc6f6ecb395.
Checkpoint tip: 8a03a5b74293cda6e9c8a8890b0800f5a385c0c2d5a5cfbbedf9796f9f421ba3.

## Limits and safety
53 scoped snapshots are not a complete Git object graph or all later versions. The 1409 entries are digest records, not unique files. The core is a finite bounded simulator, not a proven universal machine. The 2 KiB limit applies only to the core, not archive or verifier. The fixed anchors share repository trust; no third-party signature or external trust root established. Git storage is not permanent or immutable against deletion. Cross-workflow transfer was mediated by reviewed Git commits, not autonomous scheduling. No paid services, expanded permissions, merge, production deployment or new schedule authorized. Existing Actions consumption is subject to GitHub limits. This report records the verified commit, not CI results for the report commit itself.
