"""Next Round opens an unsampled, paused round without inheriting playback mode."""
import functools,http.server,threading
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
  b=p.chromium.launch(channel='chrome');page=b.new_page(viewport={'width':1440,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{s.server_port}');page.wait_for_function('window.deepseek');page.evaluate('deepseek.playback.speed=20')
  for name,value in [('group',14),('beta',.25)]:page.locator('#'+name).evaluate('(e,v)=>e.value=v',value);page.locator('#'+name).dispatch_event('change')
  def state():return page.evaluate('JSON.stringify(deepseek.training.snapshot())')
  def counts():return page.locator('#policy-bars .sample-count').all_text_contents()
  def finish(mode):
   if mode=='auto':page.locator('#play').click();page.wait_for_function('deepseek.activity==="idle"')
   else:
    for _ in range(5):page.locator('#next').click();page.wait_for_function('!deepseek.playback.animating')
  page.locator('#watch').click()
  for index,mode in enumerate(['auto','manual','auto'],1):
   finish(mode);saved=state();totals=counts();learned=page.evaluate('[...deepseek.training.logits]')
   check('Round completes once '+str(index),page.evaluate('deepseek.training.history.length')==index)
   check('Completion offers Next Round '+mode,page.locator('#next').inner_text()=='Next Round →' and page.locator('#next').is_enabled())
   page.locator('#next').click()
   check('New round is paused at initial state '+mode,page.evaluate('deepseek.walkthroughStep===0&&deepseek.activity==="watch"&&!deepseek.playback.playing&&!deepseek.playback.animating&&deepseek.training.current.reached===0&&deepseek.training.current.outcomes.length===0'))
   check('Both playback choices restored '+mode,page.locator('#play').inner_text()=='▶ Play automatically' and page.locator('#next').inner_text()=='Start step-by-step →' and page.locator('#previous').is_disabled())
   check('Training state preserved '+mode,state()==saved and counts()==totals)
   check('New round uses learned policy '+mode,page.evaluate('deepseek.training.current.before')==learned)
   check('Selected parameters retained '+mode,page.evaluate('deepseek.training.current.params.group===14&&deepseek.training.current.params.beta===.25'))
   page.wait_for_timeout(250);check('No inherited playback or hidden sampling '+mode,state()==saved and page.evaluate('deepseek.training.current.outcomes.length===0&&!deepseek.playback.animating'))
  # Review the new round manually through advantages. Updating waits for Step 4.
  saved=state()
  for _ in range(3):page.locator('#next').click();page.wait_for_function('!deepseek.playback.animating')
  check('Sampling uses selected group size',page.evaluate('deepseek.training.current.outcomes.length===14'))
  check('No early policy update',page.evaluate('deepseek.training.history.length===3&&deepseek.walkthroughStep===3'))
  check('Learned policy retained until update',page.evaluate('deepseek.training.logits')==learned)
  check('No browser errors',not errors);b.close()
 print('PASS',checks,'next-round checks')
finally:s.shutdown()
