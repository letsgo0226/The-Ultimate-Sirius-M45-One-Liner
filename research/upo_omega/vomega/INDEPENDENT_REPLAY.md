# UPO-Ω vΩ 獨立離線重跑

核對對象為 commit `849ae36f97283b69d0641e2083d0eed39124144c` 的 `research/upo_omega/vomega/`。下載該目錄 43 個 blob，以 Git blob SHA-1 逐檔核對後，在獨立暫存目錄執行 `sh verify_offline.sh`。27 項測試通過，編譯的轉移表、樣本證書及研究收據通過逐 byte 比對。另以 `python3 -B -m verification.independent fixtures/peace.json fixtures/certificate.json` 得到 `verified`。歷史頭 `793d84654c0b2e90b465f40fc41777de99aa62d3` 的 37 項測試也在獨立目錄通過。

樣本前緣包含 `baseline`、`regional_floor`、`priority_caps`。非強制約束排除 `coercive_fixture`，`missing_review` 使整體結果維持 `REQUIRE_HUMAN_REVIEW`。此結果受合成候選域、情境表及輸入倫理判斷範圍約束。

從 2026 年修訂版官方英文 PDF 的文字擷取細項與指標編號、PDF 頁碼及擷取行號。依細項將指標編號分組，與 `sources/sdg_framework_2026.json` 的 `goal_target_indicator` 比較，169 細項及 251 筆掛載逐筆相符。PDF 抽取在 13.1.1 處發生雙欄併行，已按第 14 頁人工核對後補入。[官方 PDF](https://unstats.un.org/sdgs/indicators/Global-Indicator-Framework-after-2026-refinement_Eng.pdf)

目前目錄所索引的第 1 集為 `XtgmjjZdeak`。本次用公開索引及 Cloud Desktop 嘗試開啟播放頁，桌面回報連線通道失敗。影音、音訊、字幕及片內哲學主張仍待核對。[第 1 集播放頁](https://www.youtube.com/watch?v=XtgmjjZdeak)

以上為工具重跑及來源索引比對。現實政策效果、來源主張與實質倫理判斷仍需外部審查。
