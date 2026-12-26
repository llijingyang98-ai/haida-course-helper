import json
from pathlib import Path

root = Path(__file__).resolve().parent
script = (root / 'haida.user.js').read_text(encoding='utf-8-sig')
demo = (root / 'demo.template.html').read_text(encoding='utf-8-sig')
demo = demo.replace('/* SOURCE_JS */', json.dumps(script,ensure_ascii=False).replace('<', '\\u003c'))
start, end = script.index(' const isCourse='), script.index(' const visible=')
script = script[:start] + ' const isCourse=d=>d===document;\n' + script[end:]
# Only the demo adapter uses the local file as a course document.
start, end = script.index('  const getKind='), script.index('  const classDocs=')
script = script[:start] + "  const getKind=d=>'getBxxkxx'; const isList=d=>d===document;\n" + script[end:]
assert demo.count('/* LOCAL_DEMO */') == 1
(root / "demo.html").write_text(demo.replace("/* LOCAL_DEMO */", script), encoding="utf-8")
