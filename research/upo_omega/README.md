# UPO-Ω v0.1
Offline synthetic peace research only. Preserve the original 661-byte reversible simulator (history-assisted rollback, not reversal of physical harm). The separate comparator is not executed by the simulator and does not establish universal optimality or a fixed point.

Rows: (name, lawful, rights, scenarios). Each scenario contains four synthetic integer scores 0–10: ongoing harm, suffering, irreversible loss, recurrence risk. Require externally supplied lawful and rights flags and zero ongoing harm in every scenario; minimize the worst-case unweighted sum of the remaining scores. Return all tied names or an empty list if infeasible. Equal weights and strict zero-harm threshold are provisional modeling choices, not moral or legal findings. No real-world data, targeting, weapons, military planning or autonomous decisions. No network or new dependencies. No workflow added. Independent review required.

Run: cd research/upo_omega && python3 -m unittest -v
Local test result: 6 tests passed. Remote CI not verified. No merge or deployment authorized.
