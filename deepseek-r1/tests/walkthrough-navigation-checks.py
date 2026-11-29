"""Walkthrough isolation, reversible review, camera frames and exactly-once updates."""
import functools,http.server,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];checks=0
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start()
def check(name,value):
 global checks
 assert value,name
 checks+=1;print('PASS',name,flush=True)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(channel='chrome');page=b.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{server.server_port}/');page.wait_for_function('window.deepseek')
  page.evaluate('''()=>{window.audit={frames:0,leaks:0};function frame(){if(deepseek.activity==='watch'){audit.frames++;for(const e of document.querySelectorAll('.under-visual,.experiment,.lesson-transition,#reasoning,footer'))if(!e.hidden||!e.inert||e.getClientRects().length||[...e.querySelectorAll('*')].some(c=>c.getClientRects().length))audit.leaks++;}requestAnimationFrame(frame);}requestAnimationFrame(frame);}''')
  def wait():page.wait_for_function('!deepseek.playback.animating')
  def step(n,button='next'):
   page.locator('#'+button).click();wait();check('Selected step '+str(n),page.evaluate('deepseek.walkthroughStep')==n)
  def saved():return page.evaluate('JSON.stringify({snapshot:deepseek.training.snapshot(),outcomes:deepseek.training.current.outcomes,stats:deepseek.training.current.stats})')
  def restored():return page.evaluate("[...document.querySelectorAll('.under-visual,.experiment,.lesson-transition,#reasoning,footer')].every(e=>!e.hidden&&!e.inert&&e.getClientRects().length)")
  for width,g in [(1440,4),(390,14),(1440,32)]:
   page.set_viewport_size({'width':width,'height':1000});page.locator('#reset').click();page.locator('#group').evaluate('(e,g)=>e.value=g',g);page.locator('#group').dispatch_event('change');page.evaluate('deepseek.playback.speed=12');page.locator('#watch').click()
   for n in [1,2,3,4]:step(n)
   original=saved();check('One update before review',page.evaluate('deepseek.training.history.length===1'))
   for n in [3,2,1]:step(n,'previous')
   check('Previous disabled at Step 1',page.locator('#previous').is_disabled());check('Pre-update policy restored',page.evaluate("[...document.querySelectorAll('#policy-bars .probability')].every((e,i)=>e.textContent===(100*deepseek.training.current.beforeMetrics.p[i]).toFixed(1)+'%')&&document.getElementById('completed').textContent==='0'"))
   for n in [2,3]:step(n)
   for _ in range(2):
    page.locator('#explore-composition').click();page.locator('#hypothetical-correct').evaluate('(e)=>e.value=1');page.locator('#hypothetical-correct').dispatch_event('input');page.locator('#explore-composition').click();step(4);step(3,'previous')
   step(4);check('Review never changes actual training state',saved()==original)
   check('No future content visible on reverse',page.locator('#comparison-node').is_visible())
   page.screenshot(path=f'/private/tmp/navigation-step4-{width}-{g}.png');step(5);check('Article restored on completion',restored());check('Final count unchanged',saved()==original)
   step(4,'previous');check('Backward from completion isolates again',not restored());step(3,'previous');check('Step 4 wholly removed',page.locator('#update-node').evaluate('(e)=>e.hidden&&e.getClientRects().length===0&&[...e.querySelectorAll("*")].every(c=>!c.getClientRects().length)'))
   page.locator('#reset-round').click();step(1);step(2);step(3);step(4);step(5);check('Replay read-only',saved()==original)
   page.locator('#reset').click();check('Exit restores article and closes walkthrough',restored() and page.locator('#round-view').is_hidden())
  # Automatic playback pauses at the policy update, and either manual direction stops it.
  page.set_viewport_size({'width':1440,'height':1000});page.evaluate('deepseek.playback.speed=4');page.locator('#watch').click();page.locator('#play').click();page.wait_for_function('deepseek.walkthroughStep===3&&deepseek.playback.progress>.2');check('Manual controls locked during automatic playback',page.locator('#previous').is_disabled() and page.locator('#next').is_disabled());page.locator('#play').click();page.locator('#previous').click();wait();check('Backward navigation pauses automatic playback',page.evaluate('!deepseek.playback.playing&&deepseek.walkthroughStep===2'))
  page.locator('#play').click();page.wait_for_function('deepseek.walkthroughStep===3&&deepseek.playback.progress>.2');page.locator('#play').click();page.locator('#next').click();wait();check('Forward navigation pauses automatic playback',page.evaluate('!deepseek.playback.playing&&deepseek.walkthroughStep===4'))
  original=saved();page.locator('#reset-round').click();page.evaluate('deepseek.playback.speed=12');page.locator('#play').click();page.wait_for_function('deepseek.walkthroughStep===4&&!deepseek.playback.animating');check('Automatic playback holds at Step 4',page.evaluate('!deepseek.playback.playing&&deepseek.activity==="watch"'));page.locator('#play').click();page.wait_for_function('deepseek.activity==="idle"');check('Automatic replay does not update twice',saved()==original)
  check('All animation frames isolated',page.evaluate('audit.frames>100&&audit.leaks===0'));print('Audited frames',page.evaluate('audit.frames'),flush=True)
  page.emulate_media(reduced_motion='reduce');page.locator('#previous').click();wait();step(3,'previous');step(4);step(5);check('Reduced-motion review read-only',saved()==original)
  check('No browser errors',not errors);b.close()
 print('PASS',checks,'walkthrough navigation checks')
finally:server.shutdown()
