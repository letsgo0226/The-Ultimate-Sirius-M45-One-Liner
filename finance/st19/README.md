# GM-FINANCE-Ω · ST10–ST19

Run `sh verify.sh` here with Linux, Python 3.11+, sha256sum and cmp. Run the historical suite in the parent directory separately. [Read the sample report](report.md). No network, credentials, payment action or trade is needed.

## ST10–12 · Allocation and abstention

The 1,770-byte ASCII Quine preserves the original no-argument, G, L and B modes. Its 325-byte extension R reads five [return, maximum drawdown magnitude] integer basis-point pairs in the order below. It rejects malformed input. Among candidates with training drawdown at most 1,500 bp, maximize return minus drawdown, taking the earliest tie. A nonpositive best score or an empty feasible set selects cash. Output is [BTC, ETH] in quarters of equity. Training, data checks, certification and report generation are external.

|Candidate|BTC|ETH|Cash|
|---|---:|---:|---:|
|btc|50%|0%|50%|
|eth|0%|50%|50%|
|half|25%|25%|50%|
|4|50%|25%|25%|
|5|25%|50%|25%|

## ST13–15 · Evidence

These are exploratory assumptions selected after earlier research on the same dates. Binance ST01 UTC spot snapshots cover two correlated pairs on one venue. Each month uses the preceding 365 completed days. Fit each allocation by buying at the first training open and liquidating at the last training close at 10 bp per side. Round training return and drawdown to the nearest basis point before ranking. Test the frozen choice from the first open to the last close of the next calendar month. Liquidate monthly even when weights repeat. Compound the proceeds starting at one unit. Fixed portfolios use the same monthly resets. Cash earns zero. No spread, impact, tax, execution delay or intraday drawdown modeled. Drawdown uses daily closes and initial capital. These results do not establish future performance or generalize to other exchanges.

The risk rule lost 1.16% at 10 bp and stayed in cash 22 months. Low exposure explains much of the smaller drawdown. The all-cash baseline did better. Training and test holding periods differ. A synthetic rising year followed by a one-day 60% fall in both assets selects 50% BTC and 25% ETH and loses 45.06% including costs. Historical eligibility provides no hard loss bound.

## ST16–19 · Verification and service

certificate.json records source and core SHA-256, all 115 training pairs, 23 decisions, and daily equity in millionths of starting capital plus [return, drawdown magnitude] in bp for 15 paths. audit.py reconstructs canonical bytes independently with Decimal and calendar dates. This verifies simulation arithmetic against trusted code and inputs. It is unsigned and cannot certify actual earnings. Rounding near boundaries could produce a mismatch on different fixtures.

service.py replays synthetic PayPal-style event batches for two USD 9 orders. Each event is [unique ID, order, PAID or REFUND, USD, positive integer cents]. Supply complete history each time. Duplicate IDs must agree globally. The sample-A report requires exactly 900 net cents and a valid certificate. The included sample is public. No persistent account record, webhook verification, actual payment or delivery. checks.py exercises rejection, event conflicts, refunds, four certificate mutations and adverse paths.
