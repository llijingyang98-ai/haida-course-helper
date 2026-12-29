import json
from pathlib import Path

root = Path(__file__).resolve().parent
script = (root / 'haida.user.js').read_text(encoding='utf-8-sig')
demo = (root / 'demo.template.html').read_text(encoding='utf-8-sig')
demo = demo.replace('/* SOURCE_JS */', json.dumps(script,ensure_ascii=False).replace('<', '\\u003c'))
start, end = script.index(' const isCourse='), script.index(' const visible=')
script = script[:start] + ' const isCourse=d=>d===document;\n' + script[end:]
# The local simulation has its own DOM and no connection to the university.
# Use the center mode so the practice timer stays inside the offline HTML.
start, end = script.index(' const phaseOf='), script.index(' const flat=')
script = script[:start] + " const phaseOf=d=>'center';\n" + script[end:]
script = script.replace("const pathKey=d=>d.location.pathname.split('/').pop();","const pathKey=d=>'demo';")
assert demo.count('/* LOCAL_DEMO */') == 1
(root / "demo.html").write_text(demo.replace("/* LOCAL_DEMO */", script), encoding="utf-8")
