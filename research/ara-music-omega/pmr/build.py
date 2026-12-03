"""Inline the original engine and UI into one offline HTML file."""
from pathlib import Path
here=Path(__file__).resolve().parent
template=(here/'player.tpl').read_text()
for token,name in (("/*__ENGINE__*/","pmr-engine.js"),("/*__UI__*/","ui.js")):
    code=(here/name).read_text()
    if "</script" in code.lower():
        raise ValueError("script terminator in source")
    template=template.replace(token,code)
(here/'PMR-Reading-Room.html').write_text(template)
