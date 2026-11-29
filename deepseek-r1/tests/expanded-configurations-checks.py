"""New coefficient controls, metric colors, real graph overlap, and live camera phases."""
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
 b=p.chromium.launch(channel='chrome');ctx=b.new_context(viewport={'width':1366,'height':768},record_video_dir='/private/tmp/deepseek-expanded-video',record_video_size={'width':1366,'height':768});page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{server.server_port}/');page.wait_for_function('window.deepseek')
 page.evaluate('''window.cameraFrames=[];window.capture=true;function sample(t){if(!capture)return;const d=deepseek,bar=document.querySelector('.walk-toolbar').getBoundingClientRect();if(d.activity==='watch'&&d.playback.animating)cameraFrames.push({time:t,step:d.walkthroughStep,p:d.playback.progress,scale:d.camera.scale,offset:d.camera.offset,scroll:scrollY,bar:bar.top,content:d.playback.progress*d.playback.duration()-(d.walkthroughStep===1?650:1750)});requestAnimationFrame(sample)}requestAnimationFrame(sample)''')
 page.locator('#watch').click();page.wait_for_timeout(650)
 # Real-time phase captures, including all intermediate transforms, not forced endpoints.
 for step in range(1,5):
  page.locator('#next').click()
  for name,threshold in [('out',.27),('pan',.48),('in',.82)]:
   page.wait_for_function('(p)=>deepseek.playback.progress*deepseek.playback.duration()/(deepseek.walkthroughStep===1?650:1750)>=p',arg=threshold)
   page.screenshot(path=f'/private/tmp/deepseek-camera-phase-{step}-{name}.png')
  page.wait_for_function('deepseek.playback.progress*deepseek.playback.duration()>1850');(page.locator('#play').click() if page.evaluate('deepseek.playback.playing') else page.evaluate('deepseek.playback.pause()'))
  frozen=page.evaluate('JSON.stringify({p:deepseek.playback.progress,y:scrollY,s:deepseek.camera.scale,o:deepseek.camera.offset,n:deepseek.training.history.length})');page.wait_for_timeout(150);check('Pause freezes every camera coordinate '+str(step),frozen==page.evaluate('JSON.stringify({p:deepseek.playback.progress,y:scrollY,s:deepseek.camera.scale,o:deepseek.camera.offset,n:deepseek.training.history.length})'))
  page.locator('#play').click()
  if step<4:
   # Pause before automatic advancement; manual and auto resume share the same clock.
   page.wait_for_function('deepseek.playback.progress>.94');(page.locator('#play').click() if page.evaluate('deepseek.playback.playing') else page.evaluate('deepseek.playback.pause()'));page.evaluate('deepseek.playback.playing=false');page.locator('#play').click();page.wait_for_function('(s)=>deepseek.walkthroughStep>s',arg=step);(page.locator('#play').click() if page.evaluate('deepseek.playback.playing') else page.evaluate('deepseek.playback.pause()'));page.locator('#reset-round').click()
   # Read-only reset/replay back to the next requested stage.
   for _ in range(step):page.locator('#next').click();page.wait_for_function('!deepseek.playback.animating')
  else:page.wait_for_function('deepseek.activity==="idle"')
 frames=page.evaluate('capture=false;cameraFrames')
 for step in range(1,5):
  subset=[f for f in frames if f['step']==step];phase=[f for f in subset if 500<=f['p']*([0,3050,4050,6750,7750][step])<=1100]
  check('Direct initial focus or moderated overview '+str(step),bool(phase) and (min(f['scale'] for f in subset)>=.88 if step==1 else .5<min(f['scale'] for f in phase)<=.73))
  check('Toolbar remains docked throughout transition '+str(step),all(abs(f['bar'])<2 for f in subset))
 check('Camera replay does not add updates',page.evaluate('deepseek.training.history.length===1'))
 page.locator('#reset').click();page.locator('#reasoning').scroll_into_view_if_needed();page.wait_for_function('window.strategyLabs?.state.candidates&&!reasoningDemo.state.busy')
 for tab in ['A','B','C','D']:
  page.locator('[data-experiment='+tab+']').click();page.wait_for_function('!reasoningDemo.state.busy');intro=page.locator('#reward-hacking .r-investigation' if tab=='D' else '#lab-investigation');check('Prominent original introductory question '+tab,intro.is_visible() and intro.inner_text().endswith('?') and intro.evaluate('(e)=>parseFloat(getComputedStyle(e).fontSize)>=24'))
  if tab=='D':continue
  page.locator('#lab-after').click();page.wait_for_function('!strategyLabs.state.busy');check('Pink aggregate accuracy metric and curve '+tab,page.locator('[data-metric=accuracy] strong').evaluate('(e)=>getComputedStyle(e).color==="rgb(244, 114, 182)"') and page.locator('#lab-accuracy-chart polyline[data-series=overall]').evaluate('(e)=>getComputedStyle(e).stroke==="rgb(244, 114, 182)"'))
  if tab=='B':
   check('KL slider linear with exact midpoint',page.locator('#lab-parameter').evaluate('(e)=>e.min==="0"&&e.max==="1"&&e.step==="0.25"'))
   for value,run in [(0,'strict'),(.25,'beta025'),(.5,'beta050'),(.75,'beta075'),(1,'beta1')]:
    page.locator('#lab-parameter').evaluate('(e,v)=>e.value=v',value);page.locator('#lab-parameter').dispatch_event('input');check('Exact trained beta '+str(value),page.evaluate('strategyLabs.state.run')==run)
   check('Five matched genuine candidate cards',page.locator('#lab-comparison .r-response').count()==5)
  if tab=='C':
   fixed=page.locator('#lab-comparison .r-output').all_text_contents()
   check('Conceptual slider extended with five tick labels',page.locator('#lab-concept-lambda').evaluate('(e)=>e.max==="0.20"&&e.step==="0.01"') and page.locator('.lab-lambda-ticks span').all_text_contents()==['0','0.05','0.10','0.15','0.20'])
   for value in [0,.05,.1,.15,.2]:
    page.locator('#lab-concept-lambda').evaluate('(e,v)=>e.value=v',value);page.locator('#lab-concept-lambda').dispatch_event('input');check('Fixed recordings during conceptual re-score '+str(value),fixed==page.locator('#lab-comparison .r-output').all_text_contents())
   check('Training length slider numeric range and step',page.locator('#lab-parameter').evaluate('(e)=>e.min==="0"&&e.max==="0.2"&&e.step==="0.05"'))
 for run in ['strict','loose']:
  page.locator('[data-rh-verifier='+run+']').click();page.locator('#rh-after').click();page.wait_for_function('!rewardHacking.state.busy');check('Exact overlapping graph order, colors, widths and dash '+run,page.locator('#rh-chart').evaluate('''(svg,run)=>{const a=[...svg.querySelectorAll('polyline')];return a[0].dataset.series==='selectedAcceptance'&&getComputedStyle(a[0]).stroke==='rgb(134, 164, 255)'&&getComputedStyle(a[1]).stroke==='rgb(244, 114, 182)'&&a[0].style.strokeWidth==='7'&&a[1].style.strokeWidth==='4'&&a[1].getAttribute('stroke-dasharray')==='12 9'&&(run!=='strict'||a[0].getAttribute('points')===a[1].getAttribute('points'))}''',run));page.locator('#rh-chart').screenshot(path=f'/private/tmp/deepseek-expanded-{run}-graph.png')
  check('Preserved green correct individual responses '+run,page.locator('#rh-comparison .r-verdict[data-correct=true]').first.evaluate('(e)=>getComputedStyle(e).color==="rgb(66, 201, 154)"'))
 for width in [1440,1024,390,320]:
  page.set_viewport_size({'width':width,'height':900});page.locator('[data-experiment=B]').click();page.wait_for_function('!reasoningDemo.state.busy');check('Readable five-card layout '+str(width),page.locator('#lab-comparison .r-response').evaluate_all('(es)=>es.every(e=>e.getBoundingClientRect().width>=240&&e.scrollWidth<=e.clientWidth+2)') and page.evaluate('document.documentElement.scrollWidth<=innerWidth'));page.locator('.lab-concept').screenshot(path=f'/private/tmp/deepseek-expanded-kl-{width}.png')
 check('No browser exceptions',not errors);video=page.video;ctx.close();video.save_as('/private/tmp/deepseek-expanded-transitions.webm');b.close()
server.shutdown();Path('/private/tmp/deepseek-expanded-browser-results.json').write_text(json.dumps({'checks':checks,'errors':errors,'frames':frames},indent=2));print('PASS',checks,'expanded browser checks')
