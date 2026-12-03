from pathlib import Path
d=Path(__file__).resolve().parent
p,e=d.parent/"pmr",d.parent/"eme"
html=(p/"player.tpl").read_text()
html=html.replace('<option value="free">自由樂句</option>',
    '<option value="free">自由樂句</option><option value="eme">EME 質數場</option><option value="emoc">EMOC 黃金旋轉試聽</option>')
html=html.replace("PMR 旋律閱讀室","EMOC / PMR 旋律閱讀室")
scripts=(p/"pmr-engine.js",e/"field.js",e/"pmr-adapter.js",d/"pmr-adapter.js",p/"ui.js")
body="\n".join(s.read_text() for s in scripts)
if "</script" in body.lower():raise ValueError("script terminator")
html=html.replace("/*__ENGINE__*/",body).replace("/*__UI__*/","")
(d/"EMOC-PMR-Reading-Room.html").write_text(html)
