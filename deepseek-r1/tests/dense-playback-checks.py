"""Genuine dense records, synchronized interval selection and persistent graph reveals."""
import functools,http.server,json,threading,hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];A=ROOT/'reasoning/assets';dense=json.loads((A/'kl-checkpoints.json').read_text());old=json.loads((A/'runs.json').read_text());runs=['strict','beta025','beta050','beta075','beta1'];colors=['#BAE6FD','#38BDF8','#5271FF','#A78BFA','#D946EF'];checks=0
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start()
def check(name,ok):
 global checks
 assert ok,name
 checks+=1;print('PASS',name,flush=True)
for name in runs:
 fs=dense['runs'][name]['frames'];check(name+' all 41 actual frames',list(range(0,201,5))==[f['step'] for f in fs] and dense['runs'][name]['optimizerHistoryIdentical'])
 for f in fs:
  raw=(A/f['asset']['file']).read_bytes();data=json.loads((A/f['evaluation']).read_text());rows=data['rows'];m=f['metrics'];check(name+'/'+str(f['step'])+' weights, actual source rates and lengths',hashlib.sha256(raw).hexdigest()==f['asset']['sha256'] and len(rows)==1000 and sum(r[2] for r in rows)/1000==m['accuracy'] and sum(r[4] for r in rows)/1000==m['scratch'] and sum(r[5] for r in rows)/1000==m['length'])
 for f in old['runs'][name]['frames']:check('Original checkpoint/metrics preserved '+name+'/'+str(f['step']),f==next(x for x in fs if x['step']==f['step']))
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome');page=b.new_page(viewport={'width':1440,'height':1000},reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{server.server_port}/');page.locator('#reasoning').scroll_into_view_if_needed();page.wait_for_function('window.strategyLabs?.state.candidates&&!reasoningDemo.state.busy');page.locator('[data-experiment=B]').click();page.wait_for_function('!reasoningDemo.state.busy');
 def idle():page.wait_for_function('!strategyLabs.state.busy&&!reasoningDemo.state.busy')
 def graph_check(step,interval):
  expected=list(range(0,step+1,interval));check('All curves synchronized at '+str((step,interval)),page.locator('#lab-secondary-chart polyline').count()==5 and all(page.locator('#lab-secondary-chart circle[data-series='+name+']').evaluate_all('(es)=>es.map(e=>Number(e.dataset.step))')==expected for name in runs))
  check('Selected accuracy shares actual checkpoint schedule',page.locator('#lab-accuracy-chart circle').evaluate_all('(es)=>es.map(e=>Number(e.dataset.step))')==expected)
  check('Reveal only uses actual point values',page.locator('#lab-secondary-chart circle').evaluate_all('(es)=>es.every(e=>Number.isInteger(Number(e.dataset.step)))'))
 check('Default interval is ten updates',page.locator('[data-evaluation-interval][aria-pressed=true]').inner_text()=='10 updates')
 for interval in [5,10,25,50]:
  page.locator('[data-evaluation-interval="'+str(interval)+'"]').click();idle();page.locator('#lab-reset').click();
  count=200//interval+1
  check('Both static comparisons use one shared interval '+str(interval),all(page.locator('#kl-compare-'+metric+' circle').count()==5*count for metric in ['kl','accuracy']))
  for name,color in zip(runs,colors):
   check('Coefficient palette '+name+'/'+str(interval),page.locator('#kl-compare-kl polyline[data-series='+name+']').get_attribute('stroke')==color and page.locator('#kl-compare-accuracy polyline[data-series='+name+']').get_attribute('stroke')==color)
  for name in runs:
   page.locator('#lab-parameter').evaluate('(e,v)=>e.value=v',dense['runs'][name]['beta']);page.locator('#lab-parameter').dispatch_event('input');page.locator('#lab-before').click();idle();graph_check(0,interval)
   for step in [interval,2*interval]:
    page.locator('#lab-step').click();idle();graph_check(step,interval);f=next(x for x in dense['runs'][name]['frames'] if x['step']==step);r=page.evaluate('strategyLabs.state.response');rows=json.loads((A/f['evaluation']).read_text())['rows'];check('Metrics/card/usage source '+str((name,step,interval)),page.evaluate('strategyLabs.frame.step')==step and page.evaluate('strategyLabs.stats.accuracy')==f['metrics']['accuracy'] and rows[r['rowIndex']][1]==r['completion'] and abs(page.locator('#lab-scratch-fill').evaluate('(e)=>parseFloat(e.style.width)')-100*f['metrics']['scratch'])<1e-8)
   page.locator('#lab-after').click();idle();graph_check(200,interval)
   check('Budget remains 200 optimizer updates',page.locator('#lab-updates').inner_text()=='Completed optimizer updates: 200 / 200')
 # Tooltip borders and markers use coefficient colors, including the playback graph.
 for name,color in zip(runs,colors):
  point=page.locator('#lab-secondary-chart circle[data-series='+name+'][data-step="200"]');point.focus();tooltip=page.locator('#kl-playback-tooltip');check('Colored genuine playback tooltip '+name,tooltip.is_visible() and tooltip.evaluate('(e)=>getComputedStyle(e).borderColor')==page.evaluate('(c)=>{const e=document.createElement("span");e.style.color=c;document.body.append(e);const color=getComputedStyle(e).color;e.remove();return color}',color) and point.get_attribute('fill')==color);page.keyboard.press('Escape')
 # Interval change at an unavailable checkpoint selects a genuine earlier measurement.
 page.locator('[data-evaluation-interval="10"]').click();idle();page.locator('#lab-before').click();idle()
 for _ in range(3):page.locator('#lab-step').click();idle()
 page.locator('[data-evaluation-interval="25"]').click();idle();check('Interval change maps 30 to actual checkpoint 25',page.evaluate('strategyLabs.frame.step===25&&!strategyLabs.state.playing'))
 page.locator('#lab-math').click();check('Frequency and methodology moved into Math Details',all(x in page.locator('#r-math-methodology').inner_text() for x in ['every 5 optimizer updates','1,000 question draws','training RNG','visual only']));page.keyboard.press('Escape');check('Density explanation removed', 'checkpoint density differs' not in page.locator('#lab-kl-comparisons').inner_text())
 # Real-time playback, without reduced motion. SVG and all numerical measurements stay stable.
 page.emulate_media(reduced_motion='no-preference');page.locator('[data-evaluation-interval="10"]').click();idle();page.locator('#lab-before').click();idle()
 page.evaluate('''window.oldAxes=document.querySelector('#lab-secondary-chart [data-layer=axes]');window.oldLine=document.querySelector('#lab-secondary-chart polyline');window.oldPoint=document.querySelector('#lab-secondary-chart circle');''')
 page.locator('#lab-step').click();idle();page.wait_for_function('strategyLabs.motion.value>0&&strategyLabs.motion.value<10');
 check('Existing axes, line and marker nodes retained',page.evaluate('oldAxes===document.querySelector("#lab-secondary-chart [data-layer=axes]")&&oldLine===document.querySelector("#lab-secondary-chart polyline")&&oldPoint===document.querySelector("#lab-secondary-chart circle")'))
 values=page.locator('#lab-secondary-chart polyline').evaluate_all('(es)=>es.map(e=>e.getAttribute("points"))');metrics=page.locator('#lab-metrics').inner_text();page.wait_for_timeout(250)
 check('Only the reveal moves, not measured values or metrics',values==page.locator('#lab-secondary-chart polyline').evaluate_all('(es)=>es.map(e=>e.getAttribute("points"))') and metrics==page.locator('#lab-metrics').inner_text())
 check('KL and individual accuracy use exactly the same reveal clock',page.evaluate('document.getElementById("lab-secondary-chart").dataset.visualUpdate===document.getElementById("lab-accuracy-chart").dataset.visualUpdate'))
 check('New checkpoint markers hidden until their true location is reached',page.locator('#lab-secondary-chart circle[data-step="10"]').evaluate_all('(es)=>es.every(e=>e.style.visibility==="hidden")'))
 page.locator('#lab-pause').click();frozen=page.evaluate('JSON.stringify({visual:strategyLabs.motion.value,step:strategyLabs.frame.step,clip:document.querySelector("#lab-secondary-chart clipPath rect").getAttribute("width")})');page.wait_for_timeout(300);check('Pause freezes reveal and recorded state',frozen==page.evaluate('JSON.stringify({visual:strategyLabs.motion.value,step:strategyLabs.frame.step,clip:document.querySelector("#lab-secondary-chart clipPath rect").getAttribute("width")})'))
 page.locator('#lab-play').click();page.wait_for_function('strategyLabs.motion.value>2');check('Resume completes the same checkpoint before advancing',page.evaluate('strategyLabs.frame.step===10'));page.wait_for_function('strategyLabs.frame.step===20');page.locator('#lab-pause').click();idle();page.locator('#lab-reset').click();page.wait_for_timeout(2700);check('Reset cancels all reveal and playback callbacks',page.evaluate('!strategyLabs.state.started&&!strategyLabs.motion.running&&strategyLabs.motion.value===0&&strategyLabs.frame.step===0'))
 # Pausing during the final segment must resume that segment, not restart training.
 page.locator('[data-evaluation-interval="50"]').click();idle();page.evaluate('strategyLabs.inspect(strategyLabs.frames.findIndex(f=>f.step===150))');idle();page.locator('#lab-play').click();page.wait_for_function('strategyLabs.frame.step===200&&strategyLabs.motion.running');page.locator('#lab-pause').click();check('Final segment stays resumable at update 200',page.locator('#lab-play').inner_text()=='Play' and page.evaluate('strategyLabs.motion.pending'))
 page.locator('#lab-play').click();page.wait_for_function('!strategyLabs.state.playing&&!strategyLabs.motion.pending');check('Final reveal completes once at 200',page.evaluate('strategyLabs.frame.step===200&&strategyLabs.motion.value===200'));page.wait_for_timeout(2700);check('No post-completion checkpoint or restart',page.evaluate('strategyLabs.frame.step===200&&!strategyLabs.state.playing'))
 # Other training plots also share the continuous renderer and retain their metric colors.
 for tab in ['A','C']:
  page.locator('[data-experiment='+tab+']').click();idle();page.locator('#lab-before').click();idle();page.locator('#lab-step').click();idle();page.wait_for_function('strategyLabs.motion.value>0&&strategyLabs.motion.value<25');check('Smooth graph reveal on tab '+tab,page.evaluate('strategyLabs.motion.running') and page.locator('#lab-accuracy-chart polyline[data-series=overall]').evaluate('(e)=>getComputedStyle(e).stroke==="rgb(244, 114, 182)"'));page.locator('#lab-pause').click()
 page.locator('[data-experiment=D]').click();page.wait_for_function('!reasoningDemo.state.busy');page.locator('[data-rh-verifier=strict]').click();page.locator('#rh-before').click();page.wait_for_function('!rewardHacking.state.busy');page.locator('#rh-step').click();page.wait_for_function('!rewardHacking.state.busy&&rewardHacking.motion.value>0&&rewardHacking.motion.value<10');check('Reward Hacking has a genuine smooth reveal and aligned strict curves',page.locator('#rh-chart polyline').evaluate_all('(es)=>es.length===2&&es[0].getAttribute("points")===es[1].getAttribute("points")') and page.evaluate('rewardHacking.motion.running'));page.locator('#rh-pause').click();snapshot=page.evaluate('rewardHacking.motion.value');page.wait_for_timeout(200);check('Reward Hacking pause freezes graph',snapshot==page.evaluate('rewardHacking.motion.value'))
 page.locator('[data-experiment=B]').click();idle();page.locator('#lab-parameter').evaluate('(e)=>e.value=.5');page.locator('#lab-parameter').dispatch_event('input');page.locator('#lab-after').click();idle()
 for width in [1440,1024,390,320]:
  page.set_viewport_size({'width':width,'height':1000});page.wait_for_timeout(150);check('Readable interval control and graphs '+str(width),page.evaluate('document.documentElement.scrollWidth<=innerWidth') and page.locator('#lab-evaluation-interval button').evaluate_all('(es)=>es.every(e=>e.scrollWidth<=e.clientWidth+2)&&new Set(es.map(e=>e.getBoundingClientRect().top)).size===1'));page.locator('#lab-secondary').screenshot(path=f'/private/tmp/deepseek-dense-kl-{width}.png')
 check('No browser exceptions',not errors);page.context.close();b.close()
server.shutdown();Path('/private/tmp/deepseek-dense-browser-results.json').write_text(json.dumps({'checks':checks,'errors':errors}));print('PASS',checks,'dense playback checks')
