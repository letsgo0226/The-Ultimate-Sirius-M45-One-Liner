# GM-FINANCE-Ω · ST02–ST09

Run `cd finance && sh verify.sh` from the repository root on Linux with Python 3.11+, sha256sum and cmp. No credentials or remote requests. See [generated report](report.md) and [monthly decisions](months.csv).

## Results and limitations

During 2025-01-01 to 2026-11-30 UTC, monthly model selection lost 15.692% on BTC and 15.779% on ETH at 10 bps per side. Fixed SMA20 lost 5.735% and 5.619%. Holding lost 36.422% and 50.202%. Cash stayed flat. Even at zero costs both adaptive paths lost money. On ETH the adaptive drawdown was smaller than SMA20, while BTC had a larger drawdown. These observations refute guaranteed superiority on these samples. No live performance is claimed.

## ST02–05 · Method

Use archived Binance spot BTCUSDT and ETHUSDT daily opens and closes in history/GM-FINANCE-ST01.zip, starting 2023-12-12. The original two ZIPs include all prior manifests. Earlier research already examined these dates. This is a retrospective rolling test with chronological splits, with no untouched prospective sample.

For each pair and each of 23 months, use 20 warmup days plus the preceding 365 days. Maximize net return minus absolute maximum drawdown, rounded to 10 decimal places. Ties favor the first of cash, hold, SMA5, SMA20 and 19-day momentum. The last rule compares yesterday's close with the close 19 intervals earlier. SMA requires yesterday's close strictly above the mean ending yesterday. Execute at next open, long or flat. Fit at 10 bps with end-of-training liquidation. Freeze decisions for the next month. Carry units and peak across monthly boundaries, liquidate at final close. Each series starts with 1000 USDT. Multiply by 1 minus cost on each fill. Repeat the same plan at 0 and 30 bps per side. Drawdown uses daily closing equity including final costs. No spread, latency, impact, taxes, lot constraints or cash yield modeled. A close signal and next open may be too close for actual execution.

## ST06–09 · Replay and scope

The ASCII Shell Quine emits itself without arguments. G round-trips up to 4096 bytes in base 257 and prints length. B reads JSON [open_close_pairs,bps,daily_codes] with 20 warmup pairs. Codes -1,0,5,20,-20 follow the order above. L reads synthetic PayPal-style [id,order,type,currency,cents] rows. One demo USD 9 payment, duplicate suppression and partial or full refunds apply within one batch. The offline report generator exercises a synthetic payment replay before producing the sample. No payment authentication, persistent ledger, delivery or public endpoint.

The 2 KiB limit covers core.sh only. The Python driver handles calendar alignment, ranking and report generation. For 230 training and 36 evaluation paths it checks terminal wealth, worst drawdown and fills against an independent open-gap and intraday factor calculation. The two implementations use floating point and can disagree near a tie. tests.py includes a gap loss, flat-market churn checks, invalid fees, malformed prices, conflicting event IDs and over-refunds. A checksum detects changes against a trusted manifest. The manual workflow has read-only repository access. No schedule, publication, trading or payments.
