from pathlib import Path
eme=Path(__file__).resolve().parent
pmr=eme.parent/"pmr"
template=(pmr/"player.tpl").read_text()
template=template.replace('<option value="free">自由樂句</option>',
  '<option value="free">自由樂句</option><option value="eme">EME 質數場</option>')
template=template.replace('<title>PMR 旋律閱讀室</title>','<title>EME / PMR 旋律閱讀室</title>')
for token,files in (("/*__ENGINE__*/",(pmr/"pmr-engine.js",eme/"field.js",eme/"pmr-adapter.js")),
                    ("/*__UI__*/",(pmr/"ui.js",))):
    text="\n".join(p.read_text() for p in files)
    if "</script" in text.lower():raise ValueError("script terminator")
    template=template.replace(token,text)
(eme/"EME-PMR-Reading-Room.html").write_text(template)
