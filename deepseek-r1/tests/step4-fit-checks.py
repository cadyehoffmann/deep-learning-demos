"""Step 4 expands into page flow and frames all four policy categories at readable scale."""
import functools,http.server,threading,json
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=s.serve_forever,daemon=True).start();checks=0
def check(name,ok):
 global checks
 assert ok,name
 checks+=1;print('PASS',name,flush=True)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(channel='chrome');ctx=b.new_context(record_video_dir='/private/tmp/step4-fit-video');page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{s.server_port}');page.wait_for_function('window.deepseek')
  def step():page.locator('#next').click();page.wait_for_function('!deepseek.playback.animating')
  def snapshot():return page.evaluate('JSON.stringify(deepseek.training.snapshot())')
  for width,height,g,prior in [(1440,768,4,0),(1280,800,32,0),(1440,900,32,25),(390,844,32,25)]:
   page.set_viewport_size({'width':width,'height':height});page.locator('#reset').click();page.locator('#group').evaluate('(e,g)=>e.value=g',g);page.locator('#group').dispatch_event('change')
   if prior:page.locator('#train').click();page.wait_for_function('deepseek.activity==="idle"&&deepseek.training.history.length===25')
   page.evaluate('deepseek.playback.speed=20');page.locator('#watch').click()
   for _ in range(3):step()
   page.evaluate('deepseek.playback.speed=5');page.locator('#next').click();page.wait_for_function('deepseek.camera.plan?.finished');initial=page.locator('#update-node').evaluate('e=>e.clientHeight');page.wait_for_function('deepseek.playback.progress>.77');page.screenshot(path=f'/private/tmp/step4-reframing-{width}-{g}-{prior}.png');page.wait_for_function('!deepseek.playback.animating');saved=snapshot()
   label=str((width,height,g,prior))
   check('Stage expands beyond initial constrained height '+label,page.locator('#update-node').evaluate('e=>e.clientHeight')>initial+100)
   check('Full stage is available without nested scrolling '+label,page.locator('#update-node').evaluate('e=>e.scrollHeight<=e.clientHeight+3&&e.scrollTop===0'))
   check('Readable final scale '+label,page.evaluate('deepseek.camera.scale>=.88'))
   check('Four response categories '+label,page.locator('#update-policy-bars .candidate').count()==4)
   check('Samples match main visualization '+label,page.evaluate('document.getElementById("update-policy-bars").querySelectorAll(".sample-count").length===4&&[...document.querySelectorAll("#update-policy-bars .sample-count")].every((e,i)=>e.textContent===document.querySelectorAll("#policy-bars .sample-count")[i].textContent)'))
   if width>=1100:
    check('All four categories fully framed '+label,page.locator('#update-policy-bars .candidate').evaluate_all('es=>es.every(e=>{const r=e.getBoundingClientRect(),bar=document.querySelector(".walk-toolbar").getBoundingClientRect();return r.top>=bar.bottom&&r.bottom<=innerHeight-8})'))
    check('Desktop two-by-two layout '+label,page.locator('#update-policy-bars .candidate').evaluate_all('es=>Math.abs(es[0].getBoundingClientRect().top-es[1].getBoundingClientRect().top)<1&&es[2].getBoundingClientRect().top>es[0].getBoundingClientRect().top'))
   if width==1440 and not prior:
    page.set_viewport_size({'width':1366,'height':800});page.wait_for_timeout(150);check('Resize retains complete policy framing',page.locator('#update-policy-bars').evaluate('e=>e.getBoundingClientRect().bottom<innerHeight&&e.getBoundingClientRect().top>document.querySelector(".walk-toolbar").getBoundingClientRect().bottom'));page.set_viewport_size({'width':width,'height':height});page.wait_for_timeout(150)
   page.screenshot(path=f'/private/tmp/step4-fit-{width}-{g}-{prior}.png')
   old=page.evaluate('scrollY');page.mouse.wheel(0,-200);page.wait_for_timeout(250);check('Page remains freely scrollable '+label,page.evaluate('scrollY')<old-50)
   page.evaluate('deepseek.playback.speed=20');page.locator('#previous').click();page.wait_for_function('!deepseek.playback.animating');step();check('Backward review applies no update '+label,snapshot()==saved);step();check('Return uses same policy snapshot '+label,snapshot()==saved)
  # Automatic playback includes the expanded update and the existing return loop.
  page.set_viewport_size({'width':1440,'height':768});page.locator('#reset').click();page.locator('#watch').click();page.evaluate('deepseek.playback.speed=8');page.locator('#play').click();page.wait_for_function('deepseek.playback.holding');check('Automatic inspection frames complete policy comparison',page.locator('#update-policy-bars').evaluate('e=>e.getBoundingClientRect().bottom<innerHeight'));page.wait_for_function('deepseek.activity==="idle"');check('Automatic return commits exactly once',page.evaluate('deepseek.training.history.length===1'))
  check('No browser errors',not errors);print('VIDEO',page.video.path(),flush=True);ctx.close();b.close()
 print('PASS',checks,'Step 4 fit checks')
finally:s.shutdown()
