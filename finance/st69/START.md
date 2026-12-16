# CSV Review ST69 · 離線核對 / Offline review

解壓後以支援 Web Crypto 的現代瀏覽器開啟 CSV-Review.html。按「試用範例」應顯示 5 筆明細、3 組差異。改選 rows.csv 與 corrected.csv 應為零差異。可切換英文並下載 JSON。檔案不會上傳。若無法使用 SHA-256，請更換支援本機檔案安全內容的瀏覽器。請勿關閉瀏覽器安全機制。

Open CSV-Review.html locally in a modern browser with Web Crypto. Try the example for five rows and three discrepancies. Select rows.csv and corrected.csv for zero. Results are calculated locally. Use anonymous data. Keep downloaded receipts private. They contain group totals and original file hashes.

- Detail header / 明細欄名 `id,group,cents`
- Claims header / 彙總欄名 `group,cents`
- One currency, integer cents up to ten digits, negative adjustments allowed. No leading zeroes, negative zero, quoting or formulas. Use 1 to 5,000 rows, at most 250,000 bytes per file. LF or CRLF, optional UTF-8 BOM. Codes must match [A-Z][A-Z0-9_-]{0,23}. Each detail ID and each claim group must be unique.
- 金額以分為單位，可為負整數，最多十位。無引號，單一幣別。明細 ID 和彙總群組各自不可重複。核對的是群組金額，不比對日期或敘述。群組總額正確仍可能存在互相抵銷的逐筆錯誤。

Optional independent check / 選用獨立驗算 (Python 3.11+ with SQLite)

```sh
python3 -I customer_check.py rows.csv claims.csv receipt.json
```

Use exactly the files selected for the receipt. A verified discrepancy report can still contain differences. Results are unsigned. The signed release record covers the ZIP digest. Verify with the separate release tools before opening. The public test files contain no customer data. No bank or payment service is connected.

This build was checked using JavaScript with a DOM adapter. Actual browser download behavior and native macOS, Windows and iOS compatibility remain unconfirmed.
