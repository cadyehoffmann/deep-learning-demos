"""Demo 1 automatic/manual toolbar, completion and read-only replay regressions."""
import functools,http.server,json,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start();checks=0

def check(name,ok):
 global checks
 assert ok,name
 checks+=1;print('PASS',name,flush=True)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(channel='chrome');page=b.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{server.server_port}/');page.wait_for_function('window.deepseek');page.evaluate('deepseek.playback.speed=8')
  def wait():page.wait_for_function('!deepseek.playback.animating')
  def snapshot():return page.evaluate('JSON.stringify(deepseek.training.snapshot())')
  def start():page.locator('#reset').click();page.locator('#watch').click()
  start()
  check('Only three toolbar buttons, with distinct automatic/manual paths',page.locator('#round-controls button').all_text_contents()==['▶ Play automatically','Start step-by-step →','Reset round'] and page.locator('#pause').count()==0)
  check('Ready means no samples and no active stage',page.locator('#walk-step').inner_text()=='Ready · 5 steps' and page.evaluate('deepseek.walkthroughStep===0&&deepseek.training.current.outcomes.length===0') and page.locator('#walk-stages .active').count()==0)
  check('Initial or is visible',page.locator('#playback-or').evaluate('(e)=>getComputedStyle(e).visibility')=='visible')
  check('Automatic is filled, manual is outlined',page.locator('#play').evaluate('(e)=>getComputedStyle(e).backgroundColor')=='rgb(132, 165, 255)' and page.locator('#next').evaluate('(e)=>getComputedStyle(e).backgroundColor')=='rgba(0, 0, 0, 0)')
  page.locator('.walk-toolbar').screenshot(path='/private/tmp/deepseek-playback-toolbar-desktop.png')
  for width in [760,390,320]:
   page.set_viewport_size({'width':width,'height':900});check('Toolbar buttons fit without overflow '+str(width),page.evaluate('document.documentElement.scrollWidth<=innerWidth') and page.locator('#round-controls button').evaluate_all('(es)=>es.every(e=>e.scrollWidth<=e.clientWidth+1)'))
  page.locator('.walk-toolbar').screenshot(path='/private/tmp/deepseek-playback-toolbar-mobile.png');page.set_viewport_size({'width':1440,'height':1000})
  page.locator('#play').click();check('Automatic toggle pauses, disables manual advancement',page.locator('#play').inner_text()=='Pause' and page.locator('#next').is_disabled())
  stage=page.evaluate('deepseek.walkthroughStep');page.locator('#next').dispatch_event('click');check('Synthetic competing manual click is ignored',page.evaluate('deepseek.walkthroughStep')==stage)
  page.wait_for_function('deepseek.playback.progress>.1');page.locator('#play').click();frozen=page.evaluate('({p:deepseek.playback.progress,s:deepseek.walkthroughStep,y:scrollY,scale:deepseek.camera.scale})');page.wait_for_timeout(150)
  check('Pause label changes to Resume playback and freezes clock/camera',page.locator('#play').inner_text()=='Resume playback' and frozen==page.evaluate('({p:deepseek.playback.progress,s:deepseek.walkthroughStep,y:scrollY,scale:deepseek.camera.scale})') and page.locator('#next').is_enabled())
  page.locator('#play').click();check('Resume continues the same stage',page.evaluate('deepseek.walkthroughStep')==frozen['s']);page.wait_for_function('deepseek.walkthroughStep===2&&deepseek.playback.progress>.1');page.locator('#play').click()
  page.locator('#next').click();check('Paused automatic can switch to manual next stage',page.evaluate('deepseek.walkthroughStep===3&&!deepseek.playback.playing') and page.locator('#walk-step').inner_text()=='Step 3/5');wait()
  page.locator('#next').click();check('Final stage is not yet declared complete',page.locator('#walk-step').inner_text()=='Step 4/5' and 'Round complete.' not in page.locator('#training-status').inner_text() and page.locator('#play').inner_text()!='Replay round');wait();held=snapshot();position=page.evaluate('scrollY');page.wait_for_timeout(200);check('Manual Step 4 holds indefinitely without returning',page.evaluate('deepseek.walkthroughStep===4&&deepseek.activity==="watch"') and position==page.evaluate('scrollY') and snapshot()==held and page.locator('#next').inner_text()=='Next step →');page.locator('#next').click();page.wait_for_function('deepseek.activity==="idle"')
  check('Completion waits for policy update and return animation',page.evaluate('deepseek.playback.progress===1&&deepseek.training.history.length===1') and page.locator('#play').inner_text()=='Replay round' and 'Round complete.' in page.locator('#training-status').inner_text())
  saved=snapshot();page.locator('#play').click();page.wait_for_function('deepseek.activity==="idle"');check('Replay automatically finishes without new samples or optimizer updates',saved==snapshot() and page.evaluate('deepseek.training.rounds.length===1'))
  page.locator('#reset-round').click();check('Reset round restores the manual/automatic choice',page.locator('#next').inner_text()=='Start step-by-step →' and page.locator('#play').inner_text()=='▶ Play automatically' and saved==snapshot())
  for step in range(1,6):
   page.locator('#next').click();check('Manual stage counter/highlight '+str(step),page.locator('#walk-step').inner_text()==f'Step {step}/5' and page.locator('#walk-stages .active').get_attribute('data-walk-stage')==str(step));wait();check('Manual stage stops without starting another stage '+str(step),page.evaluate('deepseek.walkthroughStep')==step and not page.evaluate('deepseek.playback.playing') and page.locator('#play').inner_text()==('Replay round' if step==5 else '▶ Play automatically'))
  check('Full manual replay is read-only',saved==snapshot())
  start();page.locator('#play').click();page.wait_for_function('deepseek.walkthroughStep===5&&deepseek.playback.progress>.2');page.locator('#play').click();saved=snapshot()
  check('Paused final animation offers Finish round',page.locator('#next').inner_text()=='Finish round →' and page.locator('#next').is_enabled() and page.locator('#play').inner_text()=='Resume playback' and 'Round complete.' not in page.locator('#training-status').inner_text())
  page.locator('#next').click();page.wait_for_function('deepseek.activity==="idle"');check('Finish completes existing animation without updating twice',saved==snapshot() and page.locator('#play').inner_text()=='Replay round')
  # Fresh manual round, full reset, and reduced motion retain genuine engine behavior.
  for reduced in ['no-preference','reduce']:
   page.emulate_media(reduced_motion=reduced);start()
   for step in range(1,6):page.locator('#next').click();wait()
   check('Fresh manual completion '+reduced,page.evaluate('deepseek.training.history.length===1&&deepseek.playback.progress===1&&deepseek.activity==="idle"'))
  check('No browser or MathJax errors',not errors and page.locator('mjx-merror').count()==0);page.context.close();b.close()
 print('PASS',checks,'playback controls checks')
finally:server.shutdown()
