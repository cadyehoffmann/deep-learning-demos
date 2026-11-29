"""Recorded five-curve playback and bounds-based stationary verification stage."""
import functools,http.server,json,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];A=ROOT/'reasoning/assets';meta=json.loads((A/'runs.json').read_text());runs=['strict','beta025','beta050','beta075','beta1'];checks=0;cameraViews=[]
dense=json.loads((A/'kl-checkpoints.json').read_text());frames={name:[f for f in dense['runs'][name]['frames'] if f['step']%10==0] for name in runs}

class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start()
def check(name,ok):
 global checks
 assert ok,name
 checks+=1;print('PASS',name,flush=True)
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome');page=b.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{server.server_port}/');page.wait_for_function('window.deepseek')
 # Camera: same content and state, different genuinely measured viewport/group bounds.
 for width,height,g in [(1440,1200,4),(1440,1000,4),(1366,768,4),(1024,700,14)]:
  page.set_viewport_size({'width':width,'height':height});page.locator('#reset').click();page.locator('#group').evaluate('(e,g)=>e.value=g',g);page.locator('#group').dispatch_event('change');page.locator('#watch').click();page.wait_for_timeout(700);page.evaluate('deepseek.playback.speed=3');page.locator('#next').click();page.wait_for_function('!deepseek.playback.animating')
  before=page.evaluate('''()=>{const bar=document.querySelector('.walk-toolbar').getBoundingClientRect();return {scroll:scrollY,scale:deepseek.camera.scale,offset:deepseek.camera.offset,fit:['sampling-heading','responses','verifier'].every(id=>{const r=document.getElementById(id).getBoundingClientRect();return r.top>=bar.bottom&&r.bottom<=innerHeight&&r.left>=0&&r.right<=innerWidth})}}''')
  page.evaluate('''window.stageFrames=[];window.captureStage=true;const original=window.scrollTo;window.scrollCalls=[];window.scrollTo=function(...args){scrollCalls.push(args);return original.apply(this,args)};window.restoreScroll=()=>window.scrollTo=original;function record(){if(!captureStage)return;stageFrames.push({s:deepseek.walkthroughStep,p:deepseek.playback.progress,scale:deepseek.camera.scale,offset:deepseek.camera.offset,scroll:scrollY});requestAnimationFrame(record)}requestAnimationFrame(record)''')
  page.locator('#next').click();page.wait_for_function('!deepseek.playback.animating');trace=page.evaluate('captureStage=false;restoreScroll();stageFrames');trace=[f for f in trace if f['s']==2];skip=page.evaluate('deepseek.camera.stationary')
  check(f'Bounds determine stationary or fallback {width}/{height}/G{g}',skip==before['fit'])
  if before['fit']:
   check('Stationary stage has no scroll/scale/translation writes',all(abs(f['scroll']-before['scroll'])<.5 and abs(f['scale']-before['scale'])<1e-8 and abs(f['offset']-before['offset'])<.5 for f in trace) and page.evaluate('scrollCalls.length===0'))
   check('Stationary stage retains original computation duration without camera delay',page.evaluate('deepseek.playback.durations[2]===2300'))
  else:check('Non-fitting step retains the existing camera transition',min(f['scale'] for f in trace)<before['scale']*.9 and page.evaluate('deepseek.playback.durations[2]===4050'))
  check('Reward verification is genuine and complete',page.evaluate('deepseek.training.history.length===0&&deepseek.training.current.rewards.length===deepseek.training.current.params.group'))
  cameraViews.append(dict(width=width,height=height,group=g,stationary=skip,before=before))
  page.screenshot(path=f'/private/tmp/deepseek-stationary-{width}-{height}-g{g}.png')
  for stage in [3,4]:
   page.locator('#next').click()
   if stage==3:page.wait_for_function('!deepseek.playback.animating')
   else:page.wait_for_function('deepseek.activity==="idle"')
   check('Later camera and return stages remain active '+str((width,g,stage)),page.evaluate('!deepseek.camera.stationary'))
  check('Exactly one model update and no extra group',page.evaluate('deepseek.training.history.length===1&&deepseek.training.rounds.length===1'))
 check('A fitting and a fallback configuration were actually exercised',any(v['stationary'] for v in cameraViews) and any(not v['stationary'] for v in cameraViews))
 page.set_viewport_size({'width':1440,'height':1000});page.locator('#reset').click();page.locator('#reasoning').scroll_into_view_if_needed();page.wait_for_function('window.strategyLabs?.state.candidates&&!reasoningDemo.state.busy');page.locator('[data-experiment=B]').click();page.wait_for_function('!reasoningDemo.state.busy');chart=page.locator('#lab-secondary-chart')
 check('Requested training graph title and readable size',page.locator('#lab-secondary-title').inner_text()=='KL divergence over training' and chart.evaluate('(e)=>e.clientHeight===400'))
 def verify(step,selected):
  check(f'Five curves and five labels at update {step}/{selected}',chart.locator('polyline').count()==5 and page.locator('#lab-secondary-legend span').all_text_contents()==['β = 0.00','β = 0.25','β = 0.50','β = 0.75','β = 1.00'])
  for name in runs:
   expected=[(f['step'],f['metrics']['kl']) for f in frames[name] if f['step']<=step]
   got=chart.locator('circle[data-series='+name+']').evaluate_all('(es)=>es.map(e=>[Number(e.dataset.step),Number(e.dataset.value)])')
   check(f'{selected}/{step}/{name}: genuine synchronized checkpoints',got==[list(v) for v in expected])
  check('Only selected coefficient is thicker '+selected,chart.locator('polyline').evaluate_all('(es,selected)=>es.every(e=>Number(e.style.strokeWidth)===(e.dataset.series===selected?4.5:3))',selected))
  check('Shared, fixed axis scale '+selected,chart.evaluate('''e=>{const grids=[...e.querySelectorAll('.r-grid')],lo=Number(grids[0].getAttribute('y1')),hi=Number(grids.at(-1).getAttribute('y1')),max=reasoningDemo.state.data.runs.strict.frames.at(-1).metrics.kl*1.1;return [...e.querySelectorAll('circle')].every(p=>Math.abs((lo-Number(p.getAttribute('cy')))/(lo-hi)*max-Number(p.dataset.value))<1e-12)}'''))
 verify(0,'strict')
 for selected in runs:
  value=meta['runs'][selected]['beta'];page.locator('#lab-parameter').evaluate('(e,v)=>e.value=v',value);page.locator('#lab-parameter').dispatch_event('input');page.locator('#lab-before').click();page.wait_for_function('!strategyLabs.state.busy');verify(0,selected)
  for step in list(range(10,201,10)):
   page.locator('#lab-step').click();page.wait_for_function('!strategyLabs.state.busy');verify(step,selected)
   check('Responses and metrics still follow selected beta '+selected,page.evaluate('strategyLabs.state.run')==selected and page.evaluate('strategyLabs.stats.accuracy')==next(f['metrics']['accuracy'] for f in frames[selected] if f['step']==step))
  if selected=='beta050':chart.screenshot(path='/private/tmp/deepseek-sync-kl-final.png')
 page.locator('#lab-before').click();page.wait_for_function('!strategyLabs.state.busy');verify(0,'beta1');page.locator('#lab-after').click();page.wait_for_function('!strategyLabs.state.busy');verify(200,'beta1')
 # The old independent comparison's toggles cannot hide a playback curve.
 page.locator('#lab-kl-comparisons .kl-comparison-legend').first.locator('[data-run=beta050]').click();check('Full-comparison toggles cannot hide training curves',chart.locator('polyline').count()==5);page.locator('#lab-kl-comparisons .kl-comparison-legend').first.locator('[data-run=beta050]').click()
 page.locator('#lab-reset').click();verify(0,'beta1');page.locator('#lab-play').click();page.wait_for_function('strategyLabs.frame.step===10');page.locator('#lab-pause').click();page.wait_for_function('!strategyLabs.state.busy');verify(10,'beta1');signature=chart.inner_html();page.wait_for_timeout(2700);check('Pause freezes all curves together',signature==chart.inner_html());page.locator('#lab-play').click();page.wait_for_function('strategyLabs.frame.step===20');page.locator('#lab-pause').click();page.wait_for_function('!strategyLabs.state.busy');verify(20,'beta1')
 page.locator('#lab-after').click();page.wait_for_function('!strategyLabs.state.busy')
 for width in [1440,1024,390,320]:
  page.set_viewport_size({'width':width,'height':1000});page.wait_for_timeout(150);check('Readable responsive comparison '+str(width),chart.evaluate('(e)=>e.clientHeight>=340&&e.clientWidth>200') and page.evaluate('document.documentElement.scrollWidth<=innerWidth'));chart.screenshot(path=f'/private/tmp/deepseek-sync-kl-{width}.png')
 check('No redundant single-curve KL series remains',page.locator('#strategy-labs [data-series=kl]').count()==0)
 check('No browser exceptions',not errors);page.context.close();b.close()
server.shutdown();Path('/private/tmp/deepseek-sync-kl-camera-results.json').write_text(json.dumps({'checks':checks,'cameraViews':cameraViews,'errors':errors},indent=2));print('PASS',checks,'synchronized KL/camera checks')
