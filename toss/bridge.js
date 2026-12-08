// 토스 미니앱 안에서만 쓰는 연결부. esbuild로 dist/js/toss-bridge.js(IIFE)로 묶여 window.WFToss가 된다
import { Share, getOperationalEnvironment } from '@apps-in-toss/web-framework';

let env = 'toss';
try { env = getOperationalEnvironment(); } catch (_) { /* 오래된 토스 앱 */ }

// text: 공유 문구, path: 앱 안에서 열 쿼리 (예: '?q=q07&f=40')
async function share(text, path) {
  const link = await Share.createLink({ path: 'intoss://whose-fault' + (path || '') });
  await Share.sendMessage({ message: text + '\n' + link });
}

window.WFToss = { env, share };
