# ST30–39 · Verify a CSV reconciliation offline

Start with [the sample discrepancy report](findings.json). A research team can check a published group total against anonymous line items. No financial account, remote service or spreadsheet macros are needed. Use Python 3.11+ from this directory.

```sh
python3 -I customer_check.py rows.csv claims.csv findings.json
python3 -I customer_check.py rows.csv corrected.csv clean.json
```

The first receipt should verify with **three** discrepancies. BETA totals 1,000 cents but claims 1,100. DELTA appears only in the summary. GAMMA appears only in the detail. ALPHA includes a negative adjustment and matches. The second receipt should verify with zero discrepancies. The SQLite checker independently reconstructs the whole receipt and input hashes. A valid receipt can describe a failed reconciliation.

To generate a new receipt, run `python3 -I product.py rows.csv claims.csv > review.json` with a fresh output filename. Exit 2 means differences, 0 means agreement, 1 means invalid input or failure. Each group has one declared total. The order of exception values is computed then claimed, with null for missing. Use local regular files only. Each input is plain unquoted ASCII CSV, LF or CRLF, one header exactly as shown, 1–5,000 data rows and at most 250,000 bytes. Use anonymous IDs and group codes beginning with A–Z followed by up to 23 uppercase letters, digits, underscores or hyphens. Amounts are signed whole cents with at most ten digits, no leading zeros, no negative zero. Duplicate keys fail. Do not publish customer files or receipts. Hashes bind inputs but do not authenticate the seller.

## Service and demand · ST30–33

Offer one offline comparison, a classified discrepancy list, one corrected rerun and the independent checker. Exclude data cleaning, record linkage, accounting opinions and investment recommendations.

Public evidence reviewed 2026-12-16:

* [AEA verification guidance](https://aeadataeditor.github.io/aea-de-guidance/preparing-replication-package) documents a need for reproducibility support.
* [Upwork project listings](https://www.upwork.com/freelance-jobs/microsoft-excel/) included a request for spreadsheet formula review. [A separate reconciliation brief](https://www.upwork.com/freelance-jobs/apply/QuickBooks-Online-Bookkeeper-Needed-One-Solved-Bank-Reconciliation-Case-Fixed-Price_~022130019776812530418/) covers a broader bookkeeping case.
* [Comparable CSV comparison offer](https://www.upwork.com/services/product/development-it-a-reconciliation-report-comparing-two-csv-files-by-a-shared-key-2124196029117548718) signals competition. Listings can change. No transaction or willingness to buy this specific tool was observed.

The demand test remains open. A possible future pilot would show the synthetic example to ten consenting teams and record use cases, completion without help and explicit willingness to pay USD 9. Proposed threshold: three independent successful completions and two written price acceptances. No outreach, payments or interviews occurred.

[20 hypothetical scenarios](economics.csv) use USD 9 per order, 0.70 processing allowance, 12 per labor hour and 20 monthly overhead. Work and acquisition costs apply even to refunds. Ten orders and one refund yield USD 24 before tax at 15 minutes each, or a USD 6 loss at 30 minutes, assuming no acquisition cost. Actual demand and costs are unknown.

## ST34–39 · Independent portfolio experiment

Run `sh verify.sh` in this directory for full replay on Linux. The standalone 2,041-byte ASCII Quine shares R/D ranking, aliases JSON helpers and uses exactly representable numeric bounds. It preserves G, B, L, R and D on tested cases. P reads [current, peak] in positive integer units up to 10^18 with current at most peak. The caller rejects a preexisting floor breach. P returns the largest whole percentage leaving 85% of peak in cash, or zero if already impaired. The external driver handles estimation, allocation and settlement.

For monthly wealth V and high-water mark H, the cap is max(0, 100 − ceil(85 H / V)). With V at least 0.85 H, any nonnegative unlevered allocation at or below this cap reserves at least ceil(0.85 H) units if each purchase is rounded down, cash is safe and transaction costs come from each purchased amount. Nonnegative liquidation proceeds preserve the floor for the old peak. A new month-end high trivially covers its own floor. This proves the invariant by induction only for month-end marks. An intramonth peak, cash loss or extra costs can break it.

**Retained failed experiment.** Starting at 10,000 units with successive risky gross factors 0.5, 0.5, 2, 2, 2, 0, fractional allocations and flooring only total wealth left 9,490 against a required 9,491. The repaired rule rounds each purchase down before settlement. Tests retain this witness, examine 19,050 feasible integer pairs and exhaust 4,096 six-step paths over four shocks. These are bounded checks. The P CLI itself is sampled separately.

[Certificate](certificate.json) uses archived Binance BTC/ETH spot pairs, January 2024 through November 2026. Each month from January 2025 fits the preceding 12 calendar months at the tested cost. Each candidate invests nonnegative whole percentages in the two assets subject to P. Maximize 99% uniform historical mean plus 1% simultaneous total loss, using first grid tie in ascending BTC then ETH order. A linear score selects cash or a corner. Fine weights do not ensure diversification. Buy at first open and liquidate at last close each month. Cost applies on both sides. No slippage, taxes or cash yield. Each fee level refits separately, so the cost comparison also reflects different decisions. The dates were previously studied. This is a retrospective simulation.

|Cost per side|Months exposed|Return|Month-end maximum drawdown|
|---|---:|---:|---:|
|0 bp|15/23|−3.75%|6.93%|
|10 bp|14/23|−4.70%|7.46%|
|30 bp|13/23|−3.63%|6.03%|

Records contain month, cap, BTC %, ETH %, wealth and peak starting at one billion units. An independent Decimal implementation checks all 69 states by enumerating the reserve inequality and comparing marginal scores. The unsigned evidence requires trusted code and snapshots. No live performance is claimed.
