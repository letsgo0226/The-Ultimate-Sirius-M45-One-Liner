# ST40–49 · Independent reconciliation and reserve stress tests

[Download the standalone kit](CSV-Review-ST49.zip) · [Instructions](START.md) · [Evidence](evidence.json) · [Size search](lengths.csv)

## ST40–43 · Service validation

The local tool automatically produces an independently recomputed, optionally authenticated ZIP receipt for conforming inputs. It needs no buyer credentials or uploaded bank statements. Check the assumptions in START.md before use.

Two distinct public buyer briefs reviewed 2026-12-16 provide adjacent evidence.

* [Immediate Bank CSV Reconciliation](https://www.freelancer.com/projects/data-cleansing/immediate-bank-csv-reconciliation) advertised AUD 10–30 for manual correction against statements. Our aggregate check cannot repair descriptions or dates.
* [Financial Reconciliation Desktop App](https://www.freelancer.com/projects/pandas/financial-reconciliation-desktop-app) advertised USD 30–250 for software including multiple sources and approximate matching. This command-line kit addresses a narrower discrepancy check.
* [Comparable seller listing](https://www.upwork.com/services/product/development-it-a-reconciliation-report-comparing-two-csv-files-by-a-shared-key-2124196029117548718) shows competing supply.

These advertised budgets are not comparable product sales. No interviews, outreach, listings, payments or actual conversion measurements were made. Do not infer willingness to pay. A future opt-in pilot could measure unaided completion on the synthetic files, time spent preparing exports and explicit price acceptance separately. Require at least three unaided completions and two price acceptances among ten consenting teams before treating a price as credible.

## ST44–45 · Scenario pricing

Each scenario in evidence.json is [price cents, orders, full refunds, support minutes per order, acquisition cents per order, monthly net cents before tax]. Assume USD 20 overhead, USD 0.70 processing per order and USD 12 per labor hour. Costs persist after refunds. The zero-minute case ignores setup and maintenance. For ten orders, one refund, USD 2 acquisition and 30 minutes support, monthly net at USD 9, 15 and 25 is respectively −26, +28 and +118. The break-even price is USD 11.89 rounded up. At USD 9 with zero support the same volume yields USD 34. At USD 15 with five orders and one refund it loses USD 3.50. Demand can shrink with price. The model cannot identify an optimal price.

## ST46–47 · Finite description-length search

The standalone Shell Quine needs Python 3 with standard modules. The builder pins the historical ST39 hash and enumerates 64 subsets of six transformations, including sharing integer/list type references and merging assignments. Length includes ASCII quoting, wrapper and final LF. The minimum here is 1,998 bytes (mask 63), saving 43 bytes, leaving 50. This measures one restricted family, without a global minimality claim. All candidates replay themselves. The selected one undergoes 85 comparisons of exit status and stdout, plus historical replay. Error line numbers can differ. Tests cannot establish universal equivalence. The CSV kit and new stress assessor remain external.

## ST48–49 · Cash impairment counterexample

Start at 10,000 units and target 85% of the running period-end peak for six periods. At each step combine cash retention 99% or 100% with risky gross return 0, 1 or 2. The baseline invests everything beyond the immediate rounded-up floor. On a first-step wipeout with 1% cash loss only 8,415 remains. This changes the safe-cash assumption of ST39. It is a separate stress policy, not a replay of the historical trading plan.

The guarded model starts at ceil(0.85 × peak) and applies ceil(100 × reserve / 99) once per remaining period, including the present step. Refuse infeasible states. Allocate only the surplus. The cash after worst-case impairment covers the next required integer reserve for the old peak. A new high is sufficient for the remaining horizon in this tested domain. Round total wealth down after each step. The first reserve is computed by model.py. A longer horizon, inaccessible cash, additional charges or an intraperiod peak may invalidate the bound.

Out of 46,656 paths per policy the baseline breaches on 39,193 and the guarded policy on zero. The minimum wealth-to-peak ratios are 80% and 85%. Counts are not probabilities. Events use codes 0–2 for impaired cash and 3–5 for intact cash, in increasing risky-return order. validate.py independently reconstructs state multiplicities, four evidence mutations and 108 price cases. The certificate is unsigned and depends on trusted inputs. Run sh verify.sh inside this folder with Linux and Python 3.11+.
