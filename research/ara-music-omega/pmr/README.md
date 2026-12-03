# PMR／UOPC：離線旋律閱讀室

以瀏覽器開啟 \`PMR-Reading-Room.html\`，親自點「開始」。不用帳號、網路或外部音源。瀏覽器若只用檔案預覽而不執行 HTML，請改由支援本機 HTML 的瀏覽器開啟；iPhone 的檔案預覽和 Safari 實機尚未驗證。切到背景會暫停，不承諾鎖屏或背景播放。桌機則可用下列 Node 指令匯出之後任意播放的 WAV。

- 靜默、純器樂、無詞合成吟唱、選用本機歌詞音檔；開唱條件不是自然人聲合成。可用原版 ZIP 中的〈A Door for Dawn〉測試歌詞模式，或自己選擇有權使用的音檔。
- 1–40 分鐘、預設低音量、可重新開始、暫停、靜音、恢復或停止；不自動開始下一輪。不讀取電子書、不存閱讀資料、無遙測。偏好與閱讀活動均由使用者選擇。
- 試作將三層閱讀活動區分為釐清字句、論證重構與跨文本反思。這是本原型的操作方式，不假定概括了使用者全部哲學閱讀方法。「論證重構」使用較稀疏的旋律；不是保證更易理解。
- 固定 F 和種子，輸入分段序號、近 8 段旋律及風格偏好，產生新的短段；不寫回 F。生成器對每次候選檢查近 8 段實際旋律音高。最多探查 9 個互異候選，因此必有一個不在長至 8 的記錄內。這是局部新穎保證，不保證終生不重複或愈來愈好。播放先擇一段再排下一段，緩衝有界，段間約 0.7 秒淡接；切換到另一條件使用短淡出、淡入。F 的程式位元組保持不變，是固定法則實例，不是 UOPC 或任意 \`Mirror(F)=F\` 的證明。
- 處理設定、合成振盪器、音頻緩衝、瀏覽器與 Node 都不計入原來 1,620-byte 核心。另輸出八欄 \`W\` 的原創樂句並經該核心及專屬自映照程式往返驗證；聲音仍由 PMR 自身的渲染器產生。未以此取代 Love Is Blue、ESF、HSI 或 UTO 的任何歷史生成法則。

## 命令列

Node 24 實測；播放可用本機播放器或 ffplay，無需下載模型。WAV 為 24 kHz/16-bit mono，輸出檔不覆寫；40 分鐘最多約 115 MB。中斷後的不完整 WAV 需自行移除。命令列可輸出靜默、器樂、吟唱；有歌詞的檔案直接用瀏覽器模式或本機播放器。

    node pmr-cli.js --mode instrumental --activity argument --style felt --minutes 10 --seed 444 --out reading.wav
    ffplay -nodisp -autoexit reading.wav
    node pmr-cli.js --mode hum --spec alternate.json
    python3 -B ../core/canonical_spec.py < alternate.json > work.json
    sh ../core/ARA-MUSIC-Omega.sh pack < work.json > work.sh
    sh work.sh run | cmp work.json -
    sh work.sh quine | cmp work.sh -

重建單檔：\`python3 -B build.py\`。引擎測試：\`node --test test-engine.js\`。
可選本機瀏覽器測試：\`node test-browser.js /path/to/A-Door-for-Dawn.mp3\`（另需本機 Playwright 和 Chromium）。不啟用 GitHub Actions 或任何伺服器。

## 閱讀效益如何檢驗

[Vasilev 等人的四項閱讀實驗](https://doi.org/10.1080/20445911.2023.2209346)有三項在歌詞背景下讀得較慢。[Souza 與 Barbosa 的實驗](https://journalofcognition.org/articles/10.5334/joc.273)沒有給出器樂可靠優於靜默的閱讀理解證據；有歌詞條件和靜默有小幅差異。[Sun 等人的雙語閱讀實驗](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2024.1363562/full)指出該實驗中，與文章同語言的歌詞干擾較大。不能把這些結果當成無詞吟唱、所有書籍、所有個人或長期學習成效。哲學論證密集處可先試靜默或低音量器樂，不需忍受干擾來完成測試。

若自願做私人小比較：找八段難度與語言相近的短文，以四條件洗牌成兩組，每天一段、每段 15 分鐘，盡可能固定時段及音量。即時分開記當次的愉悅、疲勞與再讀意願（1–5）；不看筆記寫出前提、推論、結論（各 1 分）及一項反對或跨文本聯繫。隔天重讀前記三個要點。記錄中止或切換並反映自主選擇，不當失敗。聽感可另外記旋律吸引力與干擾程度；樣本太小，僅供調整自己的閱讀環境，不做醫療或因果宣稱。

## 歷史參照：UTO 可選呼應

「UTO 呼應（新適配）」取材自 [UTO 原始固定版本](https://github.com/letsgo0226/UTO-Omega-Music/blob/262f1190ad6da358987e09bedbf5175bd2562517/music.py#L16-L46) 可查的結構：第 1、3 小節重現相對和聲音級的動機，另兩小節回應，末音收於主音。此處使用 PMR 的音源、聲部密度、選種和簡化規則，不重放舊錄音、不覆寫舊程式，也不將此法則歸因於〈Gödel Loop〉的音訊生成。CLI 用 \`--form uto\`。其他尚未比對成功的歷史素材未進入播放核心。

測試層次：Node 引擎 7 項測試，包含兩種構造各 400 段的近期重複檢查；同一生成規格經 Meta-Quine 來回位元組驗證；Node 生成 60 秒、24 kHz mono 合成音訊。另以 \`node test-ui-logic.js\` 執行打包後 HTML 的事件／狀態程式（替身 DOM、Web Audio），測試有聲／靜默切換、暫停、恢復、靜音、換段和停止。這不是實際瀏覽器音訊驗證；環境無可用的本機 Chromium 執行檔，瀏覽器與 iOS 實機仍待測。
