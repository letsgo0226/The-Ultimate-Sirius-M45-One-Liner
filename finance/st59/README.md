# GM-FINANCE-Ω ST50–59

[Offline kit](CSV-Review-ST59.zip) · [Bilingual guide](START.md) · [Public key](release.pub) · [Signature](release.sig) · [Pricing evidence](pricing.json)

## ST50–53 · Verify before opening

Pin the SHA-256 of the exact PEM file from an independent trusted channel. The expected value for this build is f7aa05abbac27523c41696a9291097d75faaf0f5d69a1e231c818b0c8da811a6. An attacker controlling this page could replace all files together. Compare against the value supplied separately. Then run in a trusted environment with OpenSSL 3.

```sh
openssl dgst -sha256 release.pub CSV-Review-ST59.zip
openssl pkeyutl -verify -rawin -pubin -inkey release.pub -sigfile release.sig -in CSV-Review-ST59.zip
```

ZIP SHA-256 is e2e2a71b849c7930fdfbc5e6b2ee76291716dbd2733b0fd051372682e60262e4. A fresh Ed25519 key signed the exact ZIP bytes in memory. The private key was never serialized. This demonstrates integrity relative to a pinned key. No CA identity, continuity across releases, trusted timestamp, customer signature or revocation service is claimed. Future builds need fresh independent pinning. The contents are reproducible via pack.py.

## ST54–55 · Compatibility and operations

The standalone local page supports Traditional Chinese and English. After two file selections the comparison runs automatically. The user saves the result locally. No network calls, external libraries, account access, payment, notifications or customer delivery. The prior ST49 CLI remains available for unattended workflows. The browser exports JSON over original bytes; use this folder's checker, not the ST49 ZIP checker. The checker hashes original bytes before decoding the optional UTF-8 BOM.

The host Chromium launcher had no underlying executable. browser_test.py is a pending real browser test for Playwright with Chromium. Node executed the inline script with a small DOM adapter against the extracted kit and compared receipts against independent SQLite aggregates. No native macOS, Windows, iOS or browser UI acceptance is claimed. File API, layout, secure context and download compatibility require real browser checks. The Node run first exposed the old checker's BOM decoding failure. ST59 fixes it without altering the archived tool.

## ST56–57 · Buyer evidence and pricing

The [historical buyer brief](https://www.fr.freelancer.com/projects/excel/app-compare-two-excel-files) asked for a Windows application to compare SKU quantities and distinguish unequal and absent keys. Its USD 30–250 development budget is not a per-report sale or current conversion signal. [A free comparator](https://useme4.com/spreadsheet-reconciliation/) illustrates competing supply. The next validation question is whether independent rechecking adds enough value beyond free comparison. No buyer interviews, outreach, sales or commitments occurred. The ST39 pilot threshold remains untested.

pricing.json groups results by minutes per order / acquisition cents per order / full refunds. Vary monthly orders at USD 9, 15 and 25 using flat (10,10,10), moderate (12,9,5) and steep (15,6,2) assumptions. Retain USD 20 monthly overhead, USD 12 hourly labor and USD 0.70 processing per order even on refunds. Each record holds a price-to-net-cents table, the price maximizing the worst of the three outcomes, that lower outcome, and a proposed price or zero if nonpositive. Prefer lower prices on ties. Decimal arithmetic independently verifies all 108 cells and 12 decisions. USD 15 wins 11 cases, USD 9 wins one. With 30 minutes, USD 2 acquisition and one refund the USD 15 worst case is only USD 2.80 monthly before tax. Zero orders would lose USD 20 under overhead. No actual conversion data supports those curves. Do not use the simulated optimum as a sales forecast.

## ST58–59 · Core and verification

The 2,036-byte self-contained Shell Quine needs Python 3 and its standard library. H reuses the input bound to hash up to 100,000 raw bytes, returning lowercase SHA-256. It rejects larger inputs. The net change from ST49 is 38 bytes after joining statements. The web product, signing and pricing scripts remain outside this core. The CLI differential compares status and stdout on 85 cases. This is finite evidence, not universal equivalence.

Run sh verify.sh from this folder on Linux with Python 3.11+, Node 20+, OpenSSL 3, bash, dash, sha256sum and cmp. The manual workflow runs earlier suites first. The local run used the five historical steps and new suite separately. The first historical launcher expected only four steps, so its list was corrected to match the existing five before replay. No hosted job was dispatched.
