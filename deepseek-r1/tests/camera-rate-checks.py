"""Small camera refinements, first-step entry, and source-verified fixed rate labels."""
import functools,http.server,json,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];checks=0;views=[]
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start()
def check(name,ok):
 global checks
 assert ok,name
 checks+=1;print('PASS',name,flush=True)
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome');page=b.new_page(viewport={'width':1366,'height':768});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{server.server_port}/');page.wait_for_function('window.deepseek')
 check('Demo 1 fixed actual learning rate',page.locator('.fixed-learning-rate').inner_text()=='Learning rate: η = 0.3' and page.locator('.fixed-learning-rate input').count()==0)
 page.locator('.training-panel').screenshot(path='/private/tmp/deepseek-learning-rate-panel-desktop.png')
 page.locator('#watch').click();page.wait_for_timeout(750)
 check('Watch prepares initial focus without sampling or training',page.evaluate('deepseek.walkthroughStep===0&&deepseek.training.current.outcomes.length===0&&deepseek.training.history.length===0&&deepseek.camera.scale>=.97') and page.locator('#sampling-heading').is_visible())
 page.screenshot(path='/private/tmp/deepseek-camera-rate-ready.png')
 page.evaluate('''window.cameraTrace=[];window.record=true;function sample(t){if(!record)return;const d=deepseek;if(d.playback.animating)cameraTrace.push({time:t,step:d.walkthroughStep,progress:d.playback.progress,scale:d.camera.scale,offset:d.camera.offset,scroll:scrollY,bar:document.querySelector('.walk-toolbar').getBoundingClientRect().top});requestAnimationFrame(sample)}requestAnimationFrame(sample)''')
 for step in range(1,5):
  page.locator('#next').click()
  if step<4:page.wait_for_function('!deepseek.playback.animating')
  else:page.wait_for_function('deepseek.playback.progress>.61');(page.locator('#play').click() if page.evaluate('deepseek.playback.playing') else page.evaluate('deepseek.playback.pause()'))
  state=page.evaluate('''()=>{const d=deepseek,box=d.camera.bounds(d.walkthroughStep),base=document.getElementById('flow-space').getBoundingClientRect(),bar=document.querySelector('.walk-toolbar').getBoundingClientRect();return {step:d.walkthroughStep,scale:d.camera.scale,top:base.top+box.top*d.camera.scale,bottom:base.top+box.bottom*d.camera.scale,toolbar:bar.bottom,fit:document.getElementById('flow-space').dataset.viewportFit}}''')
  check('Complete active panel fits, step '+str(step),state['top']>=state['toolbar']-1 and state['bottom']<=768-12)
  if step==2:check('Step 2 retains preceding sampling heading when space permits',page.locator('#sampling-heading').evaluate('(e)=>e.getBoundingClientRect().top>=document.querySelector(".walk-toolbar").getBoundingClientRect().bottom'))
  if step==4:check('Return bend remains visible before feedback starts',page.evaluate('''()=>{const p=document.querySelector('.feedback-path'),r=p.getBBox(),flow=document.getElementById('flow-space').getBoundingClientRect();return flow.top+(r.y+r.height)*deepseek.camera.scale<innerHeight-10}'''))
  page.screenshot(path=f'/private/tmp/deepseek-camera-rate-step{step}.png');views.append(state)
 trace=page.evaluate('record=false;cameraTrace')
 initial=[f for f in trace if f['step']==1];check('Initial sampling has no zoom-out excursion',min(f['scale'] for f in initial)>.97)
 for step in [2,3,4]:
  phase=[f for f in trace if f['step']==step and 500<=f['progress']*([0,3050,4050,6750,7750][step])<=1100]
  check('Consecutive-stage overview remains pronounced but gentler '+str(step),phase and (.69<=min(f['scale'] for f in phase)<=.70 if step==2 else .66<=min(f['scale'] for f in phase)<=.68))
 check('Toolbar stationary during actual motion',all(abs(f['bar'])<2 for f in trace))
 snapshot=page.evaluate('JSON.stringify(deepseek.training.snapshot())');page.wait_for_timeout(200);check('Pause freezes update and return',snapshot==page.evaluate('JSON.stringify(deepseek.training.snapshot())'))
 page.locator('#play').click();page.wait_for_function('deepseek.activity==="idle"');check('Return ends at question with exactly one update',page.evaluate('deepseek.training.history.length===1&&deepseek.camera.scale===1') and page.locator('#question-node').evaluate('(e)=>e.getBoundingClientRect().top>=document.querySelector(".walk-toolbar").getBoundingClientRect().bottom'))
 page.locator('#reset').click();page.locator('#reasoning').scroll_into_view_if_needed();page.wait_for_function('window.strategyLabs?.state.candidates&&!reasoningDemo.state.busy')
 check('Recorded RL rate remains 0.0003',page.evaluate('reasoningDemo.state.data.training.learningRate===.0003'))
 note='The reinforcement learning learning rate follows the HW 5.1 implementation (η = 3 × 10⁻⁴) and is held constant across all experiments.'
 for tab in ['A','B','C','D']:
  page.locator('[data-experiment='+tab+']').click();page.wait_for_function('!reasoningDemo.state.busy')
  check('Shared fixed training rate visible '+tab,'Learning rate: 3 × 10⁻⁴' in page.locator('#rh-compact-conditions' if tab=='D' else '#lab-shared-conditions').inner_text())
  page.locator('#rh-details' if tab=='D' else '#lab-math').click();check('HW rate explanation in modal '+tab,page.locator('#r-learning-rate-note').inner_text()==note)
  details=page.locator('#r-math-methodology').inner_text();check('Detailed AdamW and pretraining rate '+tab,'AdamW' in details and 'Pretraining learning rate: 10⁻³' in details);page.keyboard.press('Escape')
 for width in [1440,1024,390,320]:
  page.set_viewport_size({'width':width,'height':900});page.locator('#reset').click();check('Fixed parameter remains readable without overflow '+str(width),page.evaluate('document.documentElement.scrollWidth<=innerWidth') and page.locator('.fixed-learning-rate').evaluate('(e)=>e.scrollWidth<=e.clientWidth+1'))
 page.locator('.training-panel').screenshot(path='/private/tmp/deepseek-learning-rate-panel-mobile.png')
 check('No browser exceptions',not errors);page.context.close();b.close()
server.shutdown();Path('/private/tmp/deepseek-camera-rate-results.json').write_text(json.dumps({'checks':checks,'views':views,'trace':trace,'errors':errors},indent=2));print('PASS',checks,'camera/rate checks')
