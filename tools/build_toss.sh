#!/usr/bin/env bash
# 토스 미니앱(앱인토스) 번들 만들기: dist/에 사이트를 복사하고 토스 모드를 켠 뒤 ait build로 .ait 파일을 만든다
# 사용: npm install 한 번 뒤 npm run toss:build (결과: whose-fault.ait)
set -euo pipefail
cd "$(dirname "$0")/.."

rm -rf dist && mkdir -p dist
cp -R index.html css js dist/

# 웹 배포와 같은 가벼운 난독화 (연결부를 넣기 전에: 연결부는 esbuild로 이미 압축됨)
bash tools/obfuscate.sh dist

# 토스 연결부 묶기 (SDK가 ESM이라 IIFE 하나로)
npx esbuild toss/bridge.js --bundle --format=iife --minify --target=es2019 --outfile=dist/js/toss-bridge.js

# app.js 앞에 토스 모드 플래그와 연결부를 넣는다
python3 - <<'PY'
import re
p='dist/index.html'; s=open(p,encoding='utf-8').read()
m=re.search(r'<script src="js/app\.js[^"]*"></script>', s)
assert m, 'app.js script tag not found'
inject='<script>window.WF_TOSS=1</script>\n<script src="js/toss-bridge.js"></script>\n'
s=s[:m.start()]+inject+s[m.start():]
open(p,'w',encoding='utf-8').write(s)
PY

npx ait build
