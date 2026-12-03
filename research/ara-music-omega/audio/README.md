# A Door for Dawn — ARA-MUSIC-Ω 離線試作

25.288 秒原創示範：116 BPM、12 小節，包含短前奏、聲部呼應、器樂間奏與尾聲。歌詞、旋律、和弦、編曲及合成程序均為本次從頭創作。沒有錄製、取樣、下載或模仿任何歌手的聲音，沒有使用外部音色庫或權重。

`score.json` 有八個領域：L 歌詞、M 旋律、H 和聲、R 節奏、I 樂器、V 歌唱、A 編曲、X 混音。混音器讀取此譜，音訊依賴本機算法及工具版本，不是通用核心本身生成聲音。這是參考譜與指定渲染器；不能據此假設所有任意音色或語言可用。

## 歌詞
> Small lights rise slow  
> Through the glass now  
> Bright threads cross time  
> Leave a door wide  
> Keep one note warm  
> Sing it back home  
> Day breaks like gold  
> We can start new

## 檔案與重現
- `exports/a_door_for_dawn.wav`、`.flac`、`.mp3`：同一混音的 PCM、無損及有損輸出。
- `exports/a_door_for_dawn_instrumental.wav`：無人聲版。
- `exports/a_door_for_dawn.mid`：器樂、主唱旋律、和聲音符及歌詞事件；MIDI 不含歌唱音訊。
- `exports/stems/`：等長、同時間起點的 5 個立體聲 WAV（鍵盤、貝斯、鼓組、主唱、和聲）；以原音量在 DAW 中加總可逐樣本重建 WAV 混音。輸出皆為 32 kHz、16-bit；對照 `audio_metrics.json` 的散列。

```sh
python3 make_score.py
python3 render.py
python3 verify_audio.py > audio_metrics.json
```

實測 Python 3.12.16、NumPy 2.3.5、FFmpeg 7.1.5（FLAC、libmp3lame）。`--pcm-only` 可在只具 Python/NumPy 的環境輸出 WAV 與 MIDI；驗證有損／無損編解碼和響度時仍須 FFmpeg。不需要網路、帳號、模型或付費 API。碼量、NumPy、FFmpeg、Python 及作品資料不計入 2 KiB 生成核心，並非「整套」小於 2 KiB。固定隨機種子、相同工具與硬體環境時，實測 WAV 與 MIDI 二次生成逐位元相同；其他平台的浮點、FFT 實作與編碼器可能不同。MP3 本質有損。

## 驗證與限制
歌聲用週期性諧波、母音共振峰、英語雙母音掃頻、若干清／濁輔音近似與顫音合成；主唱 32 個按譜詞音，和聲 10 個按譜長音。是辨識度有限的**合成歌聲**，並非真人、授權聲優模型、真人級多語演唱或專業商業母帶完成品。母帶僅用等功率聲像、短延遲與線性峰值管理，不做商業響度／音色保證。未以聽評或歌詞辨識率驗證自然度，無藝術品質最優性主張。

實測：混音 -11.9 LUFS，真峰值 -1.7 dBTP，未削波；32 個主唱母音中央窗口的 FFT 音高最大誤差 9.14 cents；這是音高與對齊檢查，並非逐音素準確度證明。FLAC 解碼後與 WAV PCM 相同，五軌相加與 WAV 混音精確吻合。
