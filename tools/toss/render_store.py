"""앱인토스 콘솔에 올릴 이미지를 만든다 (store/ 폴더, 커밋 안 함).
- logo.png, logo-dark.png 600x600, thumb.png 1932x828 : tools/toss/store-assets.html
- shot1~4.png 636x1048 : 토스 번들(dist/)을 휴대폰 화면으로 찍은 미리보기
준비: pip install playwright && python3 -m playwright install chromium, npm run toss:build
실행: python3 tools/toss/render_store.py"""
import asyncio,os,threading,http.server,functools
HERE=os.path.dirname(os.path.abspath(__file__))
ROOT=os.path.abspath(os.path.join(HERE,'..','..'))
OUT=os.path.join(ROOT,'store'); os.makedirs(OUT,exist_ok=True)
from playwright.async_api import async_playwright

def serve(d,port):
  h=functools.partial(http.server.SimpleHTTPRequestHandler,directory=d)
  h.log_message=lambda *a:None
  s=http.server.ThreadingHTTPServer(('127.0.0.1',port),h)
  threading.Thread(target=s.serve_forever,daemon=True).start(); return s

async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch()
    tpl='file://'+os.path.join(HERE,'store-assets.html')
    pg=await b.new_page(viewport={'width':300,'height':300},device_scale_factor=2)
    for k in ['logo','logo-dark']:
      await pg.goto(tpl+'?kind='+k); await pg.wait_for_timeout(200)
      await pg.screenshot(path=os.path.join(OUT,k+'.png'))
    pg=await b.new_page(viewport={'width':1200,'height':514},device_scale_factor=1.61)
    await pg.goto(tpl+'?kind=thumb'); await pg.wait_for_timeout(200)
    await pg.screenshot(path=os.path.join(OUT,'thumb.png'))

    # 미리보기: 390x643 화면을 636/390 배로 찍고 636x1048로 맞춘다
    s=serve(os.path.join(ROOT,'dist'),8799)
    ctx=await b.new_context(viewport={'width':390,'height':643},device_scale_factor=636/390,is_mobile=True,has_touch=True)
    pg=await ctx.new_page()
    U='http://127.0.0.1:8799/index.html'
    ans="(()=>{const a=document.querySelector('#qReveal .bar .ba');return Math.round(parseFloat(a.style.flexGrow))||0})()"
    title="document.getElementById('qTitle').textContent"
    async def guess(v):
      await pg.evaluate("v=>{const r=document.getElementById('gRange');r.value=String(v);r.dispatchEvent(new Event('input',{bubbles:true}));}",v)
    # 정답표 모으기: 여러 번 풀며 제목별 정답을 모은다 (결과 화면을 좋게 찍으려고)
    key={}
    for run in range(8):
      await pg.goto(U); await pg.wait_for_timeout(500)
      for i in range(10):
        t=await pg.evaluate(title); await pg.click('#qSubmit'); await pg.wait_for_timeout(80)
        key[t]=await pg.evaluate(ans); await pg.click('#qNext'); await pg.wait_for_timeout(120)
    # 1: 문제 화면, 충돌 순간 근처를 여러 장 찍어 그중 하나를 쓴다
    await pg.evaluate("localStorage.clear()"); await pg.goto(U)
    for k in range(8):
      await pg.wait_for_timeout(700)
      await pg.screenshot(path=os.path.join(OUT,'_s1_%d.png'%k))
    # 2: 답을 고른 뒤 해설
    await guess(50); await pg.click('#qSubmit'); await pg.wait_for_timeout(500)
    await pg.evaluate("document.getElementById('qGuess').scrollIntoView({block:'start'});window.scrollBy(0,-12)"); await pg.wait_for_timeout(300)
    await pg.screenshot(path=os.path.join(OUT,'shot2.png'))
    # 3: 결과 화면 (10문제 중 8개 정답, 2개 아깝게)
    await pg.goto(U); await pg.wait_for_timeout(500)
    for i in range(10):
      t=await pg.evaluate(title); a=key.get(t,50)
      if i in (3,7): a=a+10 if a<=90 else a-10
      await guess(a); await pg.click('#qSubmit'); await pg.wait_for_timeout(80); await pg.click('#qNext'); await pg.wait_for_timeout(150)
    await pg.evaluate("document.getElementById('quizEnd').scrollIntoView({block:'start'});window.scrollBy(0,-12)"); await pg.wait_for_timeout(300)
    await pg.screenshot(path=os.path.join(OUT,'shot3.png'))
    print('answer key', len(key))
    await ctx.close(); s.shutdown(); await b.close()
asyncio.run(main())
from PIL import Image
for f in os.listdir(OUT):
  if f.startswith(('shot','_s1_')):
    im=Image.open(os.path.join(OUT,f)); im.crop((0,0,636,1048)).save(os.path.join(OUT,f))
