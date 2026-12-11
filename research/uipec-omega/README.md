# UIPEC–Ω v0.1｜萬有永生路徑等效猜想

**條件式保解定理已證明；人體兩路徑是否等效仍未知。**
`Solution(s)=exp(-s)` 只作共同數學標度。沒有從該函數推導
實際膠囊、精神修持或戒律可令人永生。見 [形式證明](THEOREMS.md)
及 [人體證據與限制](EVIDENCE.md)。

本核心為純 ASCII 單行 Shell Quine，1,175 bytes（含換行），只用 POSIX-style sh
和 Python 3 標準庫。全部執行內容已放在檔案內，`model.py` 提供可核對源碼。
JSON 僅當資料解析，不執行。核心不接觸網路、個人資料、臨床資料或裝置。
這是有限證書工具，不是無限路徑判定器或個人預測器。

## 輸入契約

所有指令的輸入是 JSON。對有限時域，共同正規格間距和整數尺度 (例如每一
單位代表固定有理量) 由外部一致指定；不得把不同尺度或不同 F 單位直接比較。
一個標記 `p=[h,v]`，h 是各段非負整數累積危險量的**增量**，v 是
含起點的 `len(h)+1` 個等維非空整數功能向量。固定起始累積量 0。
例如範例中的 1 為虛擬單位，並非人體參數。空 h 允許，v 仍有起點。

- `compare`：輸入 `[p,q]`；輸出 [同終點時域與累積量、全程累積量等同、功能向量等同、兩者皆等同]。
- `transfer`：輸入 `[A,B]` 為兩組標記；輸出 [A 每項第一個匹配 B 的零基索引或 null、A→B 是否全定義、兩側值域是否相等]。最後一項不是雙射或臨床成立判斷。
- `risk`：`[finite_prefix, nonempty_period]`；輸出 [前綴累積量、無限重複後的累積量（null 為 ∞）、是否為零總危險量]。代表 exp(-s) 的精確指數參數，不做浮點比較；只對給定的週期尾端成立。
- `kernel`：`[bool_mask,edges]`，edges 以零基索引列後繼；輸出最大存在性安全不動點。
- `bisim`：`[A,B,edgesA,edgesB]`；輸出最大等標記雙模擬關係（零基）；不把無後繼視為有無限路徑。
- 無參數：輸出檔案本身，包含結尾 LF。

極大量資料不在測試範圍。有限測試和演算法證明的角色不同；沒有聲稱理論最小或突破停機問題。

## 相容性與範圍

| 研究 | 結果 |
|---|---|
| CL–LIFE–Ω | 對接提案：先固定母群、比較架構和 F，再檢查可達集合。已核對既有 [GM-LIFE 人體證據契約](https://github.com/letsgo0226/The-Ultimate-Sirius-M45-One-Liner/blob/facf8c7576d52af306f746039e53f97f82d45232/research/gm-life/bio-contract.json)，與未知保留、不可將合成證書當成人體證據相容。不是已核對 CL–LIFE 的所有規格，也沒有改動既有主題。 |
| UERC | 擬以標記相等作不變量的比較介面。未找到可唯一定位的規格版本，未聲稱工具級整合。 |
| UPA | 擬以共同標記的存在性見證、反例和未決狀態作介面。已核對 [UDTM 歷史清冊](https://github.com/letsgo0226/Notes/blob/10c568306b359d4bf784416347cf57bd9c468178/research/udtm-omega/st02/historical-map.json) 僅列 UPA/UPEC 為未轉換種子；未核實完整驗收契約，不宣稱已整合。 |
| UHFPC | 與「高階返回不等於原算子固定」一致；雙循環及死路反例已測。對照 [UDTM 的有限 UHFPC 示範](https://github.com/letsgo0226/Notes/blob/10c568306b359d4bf784416347cf57bd9c468178/research/udtm-omega/st02/units/uhfpc-two-cycle.json)：此項只是語義相容，不是對 UHFPC 全部命題的證明。 |
| PUTM–Ω | [Pinned Unified](https://github.com/letsgo0226/Notes/tree/c76c0d7af801cf9c6ddd6dba0ce5836c19bf49eb/research/dream-b612-omega/putm-unified) 的 Gödel 編解碼已獨立重播三筆 UIPEC 封包。此為資料相容，不宣稱已把 UIPEC 編譯成紙帶轉移。 |

## 重現

```sh
sha256sum -c SHA256SUMS
python3 -B build.py
sha256sum -c SHA256SUMS
env -i PATH=/usr/bin:/bin LC_ALL=C python3 -B verify.py
sh UIPEC_Omega.sh | cmp - UIPEC_Omega.sh
printf '%s\n' '[[[1,0],[[2],[2],[2]]],[[0,1],[[2],[2],[2]]]]' | sh UIPEC_Omega.sh compare
# 另有對接測試，非核心依賴：
python3 -B bridge_putm.py /path/to/PUTM_ST_Omega_Unified.sh
```

最後一個 compare 預期 `[true,false,true,false]`。獨立驗證器以總和軌跡、圖遍歷、
以及小圖枚舉全部關係為 oracle。沒有新增 CI、排程、外部服務或部署。
