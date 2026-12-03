# UPO-Ω vΩ 第一個可執行離線里程碑

原始 [Draft PR #80](https://github.com/letsgo0226/The-Ultimate-Sirius-M45-One-Liner/pull/80)
的 v0.1–v0.8 程式保留，從上一個可驗證 head 原樣取回跑完整 37 項
測試。新程式為隔離路徑，不接既有 Schumann 機基準、不開新部署。

    sh verify_offline.sh
    python3 -B research_session.py fixtures/peace.json
    python3 -B -m verification.independent fixtures/peace.json fixtures/certificate.json
    mkdir checkpoints
    python3 -B research_session.py fixtures/peace.json --checkpoint-directory checkpoints

## 已有的完整小閉環

1. 讀取凍結的官源索引與明確標為 synthetic 的水資源兩地區協商模型（地區只是數字，不代表真實居民）。
2. Validate 整個候選輸入，含還沒執行到的列；無效 JSON 或非正規有理數不入研究。
3. 只將八項倫理旗標折疊編為真正的有限 byte δ，資料／規則分離。分別跑 低階圖靈機輸出與獨立有限證書。
4. 以三種情境、六個損失分量找不受支配集合。不確定旗標或資料送人工審查；拒絕倫理 F 不受成本影響。
5. 產生含 machine SHA、來源、逐步轉移、狀態、資源計數和可查有限前緣的報告。核對後可手動存成雜湊命名不可覆寫的本機 checkpoint。新 checkpoint 可點向已核實舊檔；不保證異地持久與抗未授權修改，重開時再核對。
6. 轉移由 offline replay 核對；另一路 \`verification/independent.py\` 不匯入最佳化器，重算可行性、最壞向量、支配與狀態。哲學論證用 \`logic/\` 另一路真值樹及核對器，不因推論有效就接受前提為真。

## 有結果，不把模型當現實

公開示例中的強制案例（即使選項成本寫為零）不進可行域；
缺少證據的候選待審，不補零。三個方案在目前可比較的合成集合中
不受其他候選支配，回報仍是 \`REQUIRE_HUMAN_REVIEW\`，不是推薦
採行任何方案。正式政策需要本地利害關係人與合法程序。

官方 [UNSD 指標列表](https://unstats.un.org/sdgs/indicators/indicators-list/online)的
2026 年修訂活頁簿與公開 API 完全交叉核對：17 目標、169 細項、251 筆
配置、234 個官方去重後指標。UNSD C-code 有 235 種，因一組官方在
去重等同上帶修訂，兩者方法並不必然等同。來源、版本、日期與雜湊
在 \`sources/sdg_framework_2026.json\`。這是索引，沒有地區實測
指標值或目標門檻，不能據此計算世界 169 維缺口。列缺值為 unknown。
原始 [777ALAJE 索引](https://github.com/letsgo0226/The-Ultimate-Sirius-M45-One-Liner/pull/88)
已鎖 27 集官方中繼資料；沒有逐集觀看或聆聽，第 1／15 集的完整
原片與字幕仍未驗證。不將標題、縮圖或倫理類比當經驗證據。

六個損失維度使用玩具用量、個體短缺、相對短缺差與成本代理；沒有
預測現實衝突、詮釋任一族群，或選擇方式操縱任何人。公平與權利
只是資料中明示的硬約束，實質倫理判定獨立於程式及審查。

程式的期望進入點為 POSIX sh、Python 3.12 標準庫。本地核算、讀檔
與報表都有明確上限；索引刷新工具只讀公開資料，是可選手動步驟，
不是這個 CLI 的副作用。沒有額外費用、秘密憑證、Actions 啟動、公開
部署或合併。新版人類獨立審查、真實世界模型校正皆未完成。
