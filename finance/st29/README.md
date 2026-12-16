# GM-FINANCE-Ω · ST20–ST29

[Results and service scenarios](report.md) · [Simulation certificate](certificate.json)

Run `sh verify.sh` in this directory with Linux, Python 3.11+, sha256sum and cmp. All data are archived. No external accounts, execution venues or payment endpoints are involved.

## ST20–23 · Decision and proof

The 2,018-byte ASCII Shell Quine adds 248 bytes to ST19. It retains B, G, L, R and shares the candidate order, input guards and output table between R and D. The offline driver builds scenarios outside the core. Run `sh core.sh D` with JSON [budget, rows]. Budget is 0–10,000 bp. Supply five rows of 12 historical monthly net returns plus one stress return, each an integer in [-10000, 1000000000] bp. Output gives BTC and ETH weights in quarters, in priority order (2,0), (0,2), (1,1), (2,1), (1,2). The remainder is cash.

Let m be a row minimum and S the sum of the first 12 entries. The ambiguity set puts 99% on uniform historical months and lets 1% follow any distribution on the 13 scenarios. The smallest expectation in bp is (99 S + 12 m)/1200 because an adversary can concentrate the free mass at a minimum. Exclude a row if m < -budget. Maximize the remaining lower expectation against cash at zero. Cash wins zero ties, then input order resolves positive ties. For valid inputs, refusal is necessary and sufficient exactly when every row either violates the budget or satisfies 99 S + 12 m <= 0. An admissible positive score strictly beats cash, and without one no row beats cash. Invalid data fail separately.

## ST24–26 · Limits and counterexamples

Use archived Binance BTCUSDT and ETHUSDT daily opens and closes, January 2024 to November 2026 UTC. Each decision uses the previous 12 full calendar months at 10 bp per side, buying at first open and selling at final close. Floor net scenario returns to whole bp. Stress both assets down 60% or 100% with the same costs. The 1% mixture, candidate grid and budgets are exploratory assumptions. Apply each frozen plan at 0, 10 and 30 bp per side, resetting weights monthly and compounding. Drawdowns use closing equity and starting capital. Excludes slippage, taxes, delays, custody failures and changes in cash value. Prior studies used these data. This is retrospective and limited to two pairs on one exchange.

With nonnegative asset prices, unlevered holdings and safe cash, total loss of risky assets leaves the cash share intact for one month. At 15% budget the smallest risky weight of 50% fails this test. Smaller positions might be feasible on another grid. Budget compliance does not bound multi-month drawdown. At 35% budget, a 50% position survives a modeled 60% decline but loses 50% if only the selected asset goes to zero. A repeat of the 60% shock after rebalancing also breaks 35% cumulatively. Tests check both directions and rejection when the omitted collapse is included.

## ST27–29 · Independent replay and report service

The Fraction simulator and separate Decimal audit compare the full canonical certificate including input hashes, month labels, scenarios, decisions, daily equity rounded to millionths of initial wealth and [return, drawdown magnitude] rounded to bp. Audit enumerates extreme distributions. The unsigned certificate supports reproducibility only. Independent review requires trusted code and data. The tests mutate five fields and reuse earlier CLI fixtures in temporary directories.

The sample product is an offline provenance and arithmetic review. Its illustrative net USD before tax is 5.30 times monthly orders minus 9 times full refunds minus 20. ST19 simulated PayPal-style events include duplicate delivery and one full refund on two fictional orders. Assumptions exclude marketing and customer acquisition. No demand, fee schedule or profit is established.
