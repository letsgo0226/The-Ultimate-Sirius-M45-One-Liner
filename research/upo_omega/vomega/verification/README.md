# UPO vΩ：獨立有限證書重播

從 UPO vΩ 目錄：

    python3 -B -m verification.independent problem.json certificate.json
    python3 -B -m unittest -v verification.test_independent

檢查器不匯入最佳化器；由聲明的輸入與資料摘要重建有序的各類候選、各指標精確的最壞有理值，以及在同一張已知可行候選表內的 Pareto 前緣。和前緣向量完全相等的候選都保留，不把最壞各座標誤當作同一情境同時發生。先驗格式驗證涵蓋預算未及的列；未完成枚舉時不出前緣。顯示 REQUIRE_HUMAN_REVIEW 時的前緣只比較已知合格且有齊資料的列，並不等於未知列不合格。若沒有可行列也沒有未知列，NO_FEASIBLE_SOLUTION 只適用本次聲明的有限集合。

SHA-256 綁定的是有序列／無序鍵之 canonical JSON 的輸入內容，不是原始史料真實性、數據採信、身份、倫理許可或人類獨立審閱。測試使用合成紀錄；檢查器不蒐集資料、不執行政策，不把有限表格的證書外推為真實世界結果。CLI 用 Python 標準程式庫，拒絕重複 JSON 鍵、NaN／Infinity、超過 256 KiB 的單份輸入，退出碼 0 表通過、1 表無效。
