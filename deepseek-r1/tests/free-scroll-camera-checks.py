"""Real wheel/keyboard scrolling wins over camera playback, without changing the round."""
import functools,http.server,threading,json
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];checks=0
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=s.serve_forever,daemon=True).start()
def check(name,value):
 global checks
 assert value,name
 checks+=1;print('PASS',name,flush=True)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(channel='chrome');ctx=b.new_context(viewport={'width':1440,'height':1000},record_video_dir='/private/tmp/free-scroll-video');page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{s.server_port}');page.wait_for_function('window.deepseek')
  def wait():page.wait_for_function('!deepseek.playback.animating')
  def start(auto=False):
   page.locator('#watch').click();page.locator('#play' if auto else '#next').click();page.wait_for_function('(()=>{const r=document.querySelector(".walk-toolbar").getBoundingClientRect();return r.top>=0&&r.top<=12&&document.querySelector(".training-panel").getBoundingClientRect().bottom<0})()');check('Playback focuses toolbar and excludes policy panel',True)
  def wheel(delta,label):
   page.mouse.move(1360,700);y=page.evaluate('scrollY');page.mouse.wheel(0,delta);page.wait_for_timeout(160);after=page.evaluate('scrollY');print('WHEEL',label,y,after,page.evaluate('({step:deepseek.walkthroughStep,reader:deepseek.camera.userControlled,offset:deepseek.camera.offset})'),flush=True);check('Real wheel scroll '+label,after-y>40 if delta>0 else y-after>40);page.wait_for_timeout(170);check('Scroll stays under reader control '+label,abs(page.evaluate('scrollY')-after)<3);check('Reader input yields camera '+label,page.evaluate('deepseek.camera.userControlled'))
  def state():return page.evaluate('JSON.stringify(deepseek.training.snapshot())')
  # Start from the policy panel. Stationary stages must still permit real page movement.
  page.evaluate('deepseek.playback.speed=1');start();wheel(-180,'manual Step 1 up');wheel(160,'manual Step 1 down');wait();page.locator('#next').click();page.wait_for_function('deepseek.walkthroughStep===2');wheel(-180,'manual Step 2 up');wheel(160,'manual Step 2 down');wait()
  page.keyboard.press('PageUp');page.wait_for_timeout(400);y=page.evaluate('scrollY');page.wait_for_timeout(200);check('Keyboard scrolling does not get pulled back',abs(page.evaluate('scrollY')-y)<3)
  page.locator('#reset').click();page.evaluate('deepseek.playback.speed=1');start(True);wheel(-180,'automatic Step 1 up');wheel(160,'automatic Step 1 down');page.wait_for_function('deepseek.walkthroughStep===2');wheel(-180,'automatic Step 2 up');wheel(160,'automatic Step 2 down');check('Manual controls remain disabled during automatic playback',page.locator('#previous').is_disabled() and page.locator('#next').is_disabled());page.locator('#play').click()
  # An uninterrupted complete round records the approved camera transitions and return.
  for g in [4,14]:
   page.locator('#reset').click();page.locator('#group').evaluate('(e,v)=>e.value=v',g);page.locator('#group').dispatch_event('change');page.evaluate('deepseek.playback.speed=2');start();wait();page.locator('#next').click();wait()
   page.evaluate('''()=>{window.transitionFrames=[];function frame(){if(deepseek.walkthroughStep===3&&deepseek.playback.animating){const bar=document.querySelector('.walk-toolbar').getBoundingClientRect(),policy=document.querySelector('.training-panel').getBoundingClientRect(),flow=document.getElementById('flow-space'),bad=[.25,.5,.75].some(f=>document.elementsFromPoint(innerWidth*f,bar.bottom-2).some(e=>e===flow||flow.contains(e)));transitionFrames.push({p:deepseek.playback.progress,top:bar.top,policy:policy.bottom,bad,scale:deepseek.camera.scale});}requestAnimationFrame(frame);}requestAnimationFrame(frame);}''')
   page.locator('#next').click()
   for t in [.025,.06,.1,.15,.3]:
    page.wait_for_function('(t)=>deepseek.playback.progress>=t',arg=t);page.screenshot(path=f'/private/tmp/free-scroll-step3-{g}-{t}.png')
   wait();frames=page.evaluate('transitionFrames');check('Step 2 to 3 remains below sticky controls',len(frames)>10 and all(not f['bad'] and abs(f['top'])<13 and f['policy']<0 for f in frames));check('Zoom and pan remain continuous',any(f['scale']<.9 for f in frames))
   before=state();page.locator('#explore-composition').click();page.wait_for_timeout(450);wheel(-160,'exploration up');page.locator('#explore-composition').click();page.wait_for_timeout(450);check('Exploration does not change training',state()==before)
   page.locator('#next').click();wait();saved=state();page.screenshot(path=f'/private/tmp/free-scroll-step4-{g}.png');check('Step 4 remains paused for inspection',page.evaluate('!deepseek.playback.playing&&deepseek.walkthroughStep===4'))
   page.locator('#previous').click();wait();page.locator('#next').click();wait();check('Back/forward review uses same snapshots',state()==saved);page.locator('#next').click();wait();check('Return loop completes once',page.evaluate('deepseek.activity==="idle"&&deepseek.training.history.length===1') and state()==saved)
   # Replay with reader input during a camera transition: later frames must not fight it.
   page.locator('#reset-round').click();page.evaluate('deepseek.playback.speed=4');page.locator('#next').click();wait();page.locator('#next').click();wait();page.locator('#next').click();page.wait_for_function('deepseek.playback.progress>.03');wheel(-150,'mid-transition');wait();check('Interrupted transition remains read-only',state()==saved)
   page.locator('#reset').click();check('Exit restores article',page.locator('#reasoning').is_visible())
  check('No browser errors',not errors);print('VIDEO',page.video.path(),flush=True);ctx.close();b.close()
 print('PASS',checks,'free scrolling and camera checks')
finally:s.shutdown()
