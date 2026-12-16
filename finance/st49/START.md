# CSV Review · offline kit

Compare a detail export with stated totals. No installation beyond Python 3.11+ with SQLite. Unpack the kit on a local filesystem supporting hard links. Use a private folder with trusted code and stable, regular input files. Do not open untrusted programs, spreadsheet macros or customer keys. No network or account is needed.

## Quick acceptance

From the unpacked folder run the following. Windows users can substitute py -3 for python3.

```sh
python3 -I delivery.py verify rows.csv claims.csv sample.zip
python3 -I delivery.py issue rows.csv corrected.csv review.zip
python3 -I delivery.py verify rows.csv corrected.csv review.zip
```

Expect three discrepancies first (exit 2), then zero twice (exit 0). Exit 1 means failure. For automated runs, handle 2 separately from failure. The initial claim overstates BETA by 100 cents, omits GAMMA and adds DELTA. A valid receipt can report differences. Use a new output name per issue. The program runs a second computation in SQLite before publishing the completed ZIP. Existing targets are refused. Verify never extracts the supplied ZIP. Run python3 -I kit_tests.py to exercise the synthetic cases.

## Data contract

Use anonymous data. The first header is id,group,cents and the second is group,cents. Use 1 to 5,000 records per file, at most 250,000 bytes each. ASCII only with optional UTF-8 BOM, LF or CRLF. No quotes or blank rows. Unique detail IDs and unique claim groups must match [A-Z][A-Z0-9_-]{0,23}. Use whole cents with up to ten digits and optional minus. No plus, negative zero or leading zeros. Use one currency. Duplicate keys fail. The included examples define the exact layout.

The receipt lists computed and claimed cents in that order. Null means absent. Raw digests bind original bytes. The internal receipt hashes normalized inputs. ZIP contents include group names, totals and digests. No encryption is provided. Keep both receipts and source files private.

## Trust and limits

Obtain the kit digest through a trusted channel before executing it. Verify against independently held original inputs. For shared-secret authentication append the same private 32-byte random key file path to both commands. Provision it separately outside the kit and never include it in the output. Require keyed verification for authenticated jobs. A holder of the shared secret can also issue receipts. There is no public signature or replay prevention. A receipt proves reproducibility for these bytes, not the accuracy of the source records.

No account linking, automatic billing, emailing, tax advice, foreign exchange or fuzzy matching. A prepared input pair runs unattended. Data preparation, correction and delivery to a customer remain outside the program. Linux CPython 3.12 and 3.13 tested. Native macOS and Windows testing remains open. Unsupported hard links fail closed.
