# The Bell Between Waves — EME-Ω 離線試作

27.206656 秒原創示範：126 BPM、14 小節，有前奏、主歌、器樂間奏、副歌、短再現及尾聲。歌詞與和聲模板為本次原創；具體和弦、旋律、密度與動態由有限複相位和選擇，並非由外部音樂或歌聲取樣。沒有取樣、下載或模仿任何歌手，沒有外部音色庫或權重。

## 歌詞

主歌：

> Cold stones hold heat  
> Blue bells mark time  
> Each wave turns home  
> None stay the same

副歌：

> Let bright rings sing  
> Spill their gold light  
> Bring lost notes back  
> Set them in flight

再現重唱副歌首尾兩行。

## 如何接到 EME

在離散格點 \(t_j=j/11+1/19\) 以 binary64 計算
\[
\Psi_{16}(t_j)=\sum_{k=1}^{16}2^{-k}\exp(2\pi i\sqrt{p_k}\,t_j).
\]
此處 \(t_j\) 是作曲用無因次格點，不等於音訊秒數。分節取實部選和弦序列。每小節再以虛部在三個鍵盤／節奏模板中取捨，以實部改變力度與貝斯時值。逐詞取實部選 E 大調中受和弦限制的旋律（起止音取和弦音）；虛部選詞音時值與部分和聲。第 14 小節固定回主和弦。詞本身不由相位和決定。所有控制、取樣格點與八個領域 L、M、H、R、I、V、A、X 均可在 `score.json` 查核。

相位和之無限尾項的模有一致上界 \(2^{-16}\)；量化選擇本身不連續，**尾界不代表輸出音符不變**。測試以獨立的實數 cos/sin 路徑重算曲譜保存的小節取樣值（分量差小於 5.1×10⁻¹³，此處使用浮點及 12 位小數輸出，不是形式精度證明）。將相位控制全置零、保留其餘規則及渲染種子時，14 小節中和弦改了 13、鍵盤密度樣式改了 7、力度改了 14、貝斯時值改了 9；40 個主唱詞音中音高改了 37、音長改了 23。實際重新渲染的 PCM 雜湊也不同。這驗證運算結果確實影響輸出，並非審美優越性、最優性、物理光子行為或音訊為無限項的證明。

## 檔案與重現
- `exports/the_bell_between_waves.wav`、`.flac`、`.mp3`：同一混音的 PCM、無損和有損輸出。
- `exports/the_bell_between_waves_instrumental.wav`：無人聲版。
- `exports/the_bell_between_waves.mid`：器樂、主唱、和聲與歌詞事件；MIDI 不含歌唱音訊。
- `exports/stems/`：等長、同時間起點的五個立體聲 WAV（鍵盤、貝斯、鼓組、主唱、和聲）；整數 PCM 逐樣本相加精確重建 WAV 混音。
- `audio_metrics.json` 是音訊機械驗證，`eme_metrics.json` 是數值重算與消融驗證。

```sh
python3 make_score.py
python3 render.py
python3 verify_audio.py > audio_metrics.json
python3 verify_eme.py > eme_metrics.json
```

實測 Python 3.12.16、NumPy 2.3.5、FFmpeg 7.1.5（FLAC、libmp3lame）。`--pcm-only` 可在只具 Python/NumPy 的環境輸出 WAV 與 MIDI；完整音訊驗證及格式轉換需要 FFmpeg。無網路、帳號、聲音模型或付費 API；作曲資料、音訊及依賴不計入外部通用自映照核心位元組數。固定種子且同一環境的兩次渲染，WAV 與 MIDI 雜湊相同；跨平台浮點不保證相同。FLAC 解碼與 WAV PCM 一致；MP3 本質上有損。

## 驗證與限制

32 kHz／16-bit／雙聲道、-12.6 LUFS、真峰值 -1.9 dBTP，未削波。40 個主唱詞音的母音核心區音高最大測得誤差為 11.83 cents；和聲 16 音。這只驗證同步、音高、PCM、格式及指定規格，非真人級演唱或音素辨識率的證據。聲源由諧波、英語母音共振峰及粗略輔音合成，沒有歌手身份；混音母帶是聲像、短延遲和線性峰值管理，未宣稱專業商業母帶完成。沒有做真人聽評或藝術品質比較。
