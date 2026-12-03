<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'">
<title>PMR 旋律閱讀室</title>
<style>
:root{color-scheme:dark;--paper:#14241e;--ink:#f3ead8;--moss:#b3cbb7;--line:#3d5849;--accent:#e6b878}
*{box-sizing:border-box}
body{background:#101a15;color:var(--ink);font:16px/1.6 system-ui,sans-serif;margin:0;padding:clamp(18px,6vw,64px) 16px}
main{max-width:650px;margin:auto}
.tag{color:var(--accent);font-size:.8rem;letter-spacing:.2em;font-weight:700}
h1{font:700 clamp(2rem,8vw,3.2rem)/1.1 Georgia,serif;margin:.18em 0}
p{color:var(--moss);margin:.4rem 0 1.2rem}
section{background:var(--paper);border:1px solid var(--line);border-radius:18px;padding:clamp(15px,4vw,25px);margin:1rem 0}
.top,.buttons,.row{display:flex;gap:12px;flex-wrap:wrap;align-items:center}
.top{justify-content:space-between}
#timer{font:600 clamp(1.4rem,6vw,2.5rem) ui-monospace,monospace;color:var(--accent)}
label{display:block}
.row>label{flex:1;min-width:min(170px,100%);margin:.6rem 0}
select,button,input[type=number]{font:inherit;border:1px solid var(--line);background:#1b3126;color:var(--ink);border-radius:9px;padding:.5rem;width:100%;min-height:44px;}
input[type=range]{vertical-align:middle;max-width:100%;accent-color:var(--accent)}
input[type=file]{font:inherit;width:100%}
.buttons>*{flex:1;width:auto;min-width:80px}
button{cursor:pointer;font-weight:700}
button:disabled{opacity:.5;cursor:default}
#start:not(:disabled){background:var(--accent);color:#1a1e17}
details summary{cursor:pointer;color:var(--accent)}
small{color:var(--moss)}
</style>
</head>
<body><main>
<div class="tag">ARA MUSIC Ω　/　PMR</div>
<h1>旋律閱讀室</h1>
<p>把文本留給自己。旋律只在你按下開始時響起。</p>
<section>
  <div class="top"><span id="state" role="status" aria-live="polite">尚未播放</span><time id="timer" aria-label="剩餘時間">0:00</time></div>
  <div class="row">
    <label>聲音條件<select id="mode"><option value="silent">靜默</option><option value="instrumental" selected>柔和器樂</option><option value="hum">無詞合成吟唱</option><option value="lyrics">歌詞音樂（本機檔案）</option></select></label>
    <label>閱讀活動<select id="activity"><option value="argument" selected>論證重構</option><option value="clarify">釐清字句</option><option value="reflect">跨文本反思</option></select></label>
    <label>器樂色彩<select id="style"><option value="felt">毛氈鍵盤</option><option value="glass">玻璃鈴音</option><option value="warm">暖弦音色</option></select></label>
  </div>
  <div class="buttons"><button id="start">開始</button><button id="pause" disabled>暫停</button><button id="stop" disabled>停止</button></div>
  <div class="row">
    <label>音量 <input id="volume" type="range" min="0" max="100" value="27"></label>
    <label><input type="checkbox" id="mute"> 靜音（保留計時）</label>
  </div>
</section>
<section><details open><summary>時長與本機素材</summary>
  <div class="row">
    <label>樂句構造<select id="form"><option value="free">自由樂句</option><option value="uto">UTO 呼應（新適配）</option></select></label>
    <label>分鐘（1–40）<input id="minutes" type="number" min="1" max="40" value="20"></label>
    <label>重現種子<input id="seed" type="number" step="1" value="444"></label>
  </div>
  <label>歌詞音樂檔（選用）<input id="clip" type="file" accept="audio/*"></label>
  <p><small>已排入樂句／音軌次數：<span id="count">0</span>。不存取書籍，不儲存閱讀紀錄。切到背景時暫停；不保證鎖屏播放。音色和吟唱皆為本機合成，歌詞模式只播放你選的檔案。</small></p>
</details></section>
</main>
<script>
/*__ENGINE__*/
/*__UI__*/
</script>
</body>
</html>
