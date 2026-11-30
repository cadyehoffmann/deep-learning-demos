"""Uniform genuine evaluations, shared interval preference, question spacing and playback."""
import functools,hashlib,http.server,json,threading,sys,time
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];A=ROOT/'reasoning/assets';data=json.loads((A/'all-checkpoints.json').read_text());meta=json.loads((A/'runs.json').read_text());checks=0
CONFIGS={'A':['strict'],'B':['strict','beta025','beta050','beta075','beta1'],'C':['strict','length005','length01','length015','length020'],'D':['loose','strict']}
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start()
def check(name,ok):
 global checks
 assert ok,name
 checks+=1;print('PASS',name,flush=True)
for name,run in data['runs'].items():
 check('41 genuine checkpoints '+name,[f['step'] for f in run['frames']]==list(range(0,201,5)))
 for f in run['frames']:
  raw=(A/f['asset']['file']).read_bytes();rows=json.loads((A/f['evaluation']).read_text())['rows'];m=f['metrics'];check('Measured source '+name+'/'+str(f['step']),hashlib.sha256(raw).hexdigest()==f['asset']['sha256'] and len(rows)==1000 and sum(r[2] for r in rows)/1000==m['accuracy'] and sum(r[3] for r in rows)/1000==m['loose'] and sum(r[4] for r in rows)/1000==m['scratch'] and sum(r[5] for r in rows)/1000==m['length'])
check('Shared runs reuse identical assets',len({f['asset']['file'] for r in data['runs'].values() for f in r['frames']})==401)
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome');page=b.new_page(viewport={'width':1440,'height':1000},reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{server.server_port}/');page.locator('#reasoning').scroll_into_view_if_needed();page.wait_for_function('window.strategyLabs?.state.candidates&&!reasoningDemo.state.busy')
 def idle():page.wait_for_function('!reasoningDemo.state.busy&&!strategyLabs.state.busy&&!rewardHacking.state.busy')
 def choose(tab):page.locator('[data-experiment='+tab+']').click();idle()
 def interval(n):page.locator('[data-evaluation-interval="'+str(n)+'"]').click();idle()
 def step_value(tab):return page.evaluate('rewardHacking.frame.step' if tab=='D' else 'strategyLabs.frame.step')
 check('Shared control defaults to ten and exists only once',page.locator('.evaluation-interval').count()==1 and page.locator('.evaluation-interval [aria-pressed=true]').inner_text()=='10 updates')
 # Test all four presets against every genuinely trained configuration in every tab.
 for value in [5,10,25,50]:
  for tab,names in CONFIGS.items():
   choose(tab);interval(value);prefix='rh' if tab=='D' else 'lab'
   check('Shared control placement '+str((tab,value)),page.locator('.evaluation-interval').evaluate('(e)=>e.nextElementSibling.matches(".r-playback,#rh-visualization")'))
   for name in names:
    if tab=='D':page.locator('[data-rh-verifier='+name+']').click()
    elif tab!='A':page.locator('#lab-parameter').evaluate('(e,v)=>e.value=v',meta['runs'][name]['beta' if tab=='B' else 'lambda_']);page.locator('#lab-parameter').dispatch_event('input')
    idle();page.locator('#'+prefix+'-before').click();idle();check('Initial checkpoint remains zero '+str((tab,name,value)),step_value(tab)==0)
    for expected in [value,2*value]:
     page.locator('#'+prefix+'-step').click();idle();f=next(f for f in data['runs'][name]['frames'] if f['step']==expected);response=page.evaluate('rewardHacking.state.response' if tab=='D' else 'strategyLabs.state.response');rows=json.loads((A/f['evaluation']).read_text())['rows']
     check('Step, metrics and response source '+str((tab,name,value,expected)),step_value(tab)==expected and rows[response['rowIndex']][:2]==[response['prompt'],response['completion']] and response['evaluation']==f['evaluation'])
     chart=page.locator('#rh-chart' if tab=='D' else '#lab-accuracy-chart');series='accuracy' if tab=='D' else 'overall';check('Accuracy checkpoint schedule '+str((tab,name,value,expected)),chart.locator('circle[data-series='+series+']').evaluate_all('(es)=>es.map(e=>[Number(e.dataset.step),Number(e.dataset.value)])')==[[g['step'],g['metrics']['accuracy']] for g in data['runs'][name]['frames'] if g['step']<=expected and (g['step']%value==0 or g['step'] in [0,200])])
     if tab!='D':check('Usage bars use same evaluation '+str((tab,name,value,expected)),abs(page.locator('#lab-scratch-fill').evaluate('(e)=>parseFloat(e.style.width)')-100*f['metrics']['scratch'])<1e-9)
     if tab in ['B','C']:
      metric='kl' if tab=='B' else 'length'
      for curve in CONFIGS[tab]:check('Comparison source '+str((tab,name,curve,value,expected)),page.locator('#lab-secondary-chart circle[data-series='+curve+']').evaluate_all('(es)=>es.map(e=>[Number(e.dataset.step),Number(e.dataset.value)])')==[[g['step'],g['metrics'][metric]] for g in data['runs'][curve]['frames'] if g['step']<=expected and g['step']%value==0])
    page.locator('#'+prefix+'-after').click();idle();check('Final checkpoint always included '+str((tab,name,value)),step_value(tab)==200)
   check('Shared interval persists '+str((tab,value)),page.locator('.evaluation-interval [aria-pressed=true]').inner_text()==str(value)+' updates' and page.locator('.evaluation-interval').count()==1)
 # Hidden-tab state also maps to a real checkpoint when the shared preference changes.
 choose('D');interval(10);page.locator('#rh-before').click();idle()
 for _ in range(3):page.locator('#rh-step').click();idle()
 choose('C');interval(25);choose('D');check('Hidden verifier checkpoint remapped from 30 to 25',step_value('D')==25 and page.locator('.evaluation-interval [aria-pressed=true]').inner_text()=='25 updates')
 # Inspect all curated questions and training headers at desktop and narrow widths.
 for width in [1440,1024,390,320]:
  page.set_viewport_size({'width':width,'height':1000})
  for tab in CONFIGS:
   choose(tab);prefix='rh' if tab=='D' else 'lab';page.locator('#'+prefix+'-after').click();idle();question=page.locator('#rh-lesson-question' if tab=='D' else '#lab-concept-question');training=page.locator('#rh-response .rh-question' if tab=='D' else '#lab-response .rh-question');page.wait_for_function('''()=>[...document.querySelectorAll('#reasoning .rh-question')].filter(e=>e.offsetParent).every(e=>e.querySelector('mjx-container'))''')
   for kind,node in [('curated',question),('training',training)]:
    check('Question/answer separation '+str((tab,width,kind)),node.evaluate('''e=>{const q=e.querySelector('h3').getBoundingClientRect(),a=e.querySelector('.r-correct-answer').getBoundingClientRect(),box=e.getBoundingClientRect();return (a.left>=q.right+18||a.top>=q.bottom+6)&&q.left>=box.left-1&&q.right<=box.right+1&&a.right<=box.right+1}'''));node.screenshot(path='/private/tmp/deepseek-question-'+tab+'-'+kind+'-'+str(width)+'.png')
   check('No viewport overflow '+str((tab,width)),page.evaluate('document.documentElement.scrollWidth<=innerWidth'));check('Identical one-row segmented controls '+str((tab,width)),page.locator('.evaluation-interval button').evaluate_all('(es)=>new Set(es.map(e=>e.getBoundingClientRect().top)).size===1&&es.every(e=>e.scrollWidth<=e.clientWidth+2)'))
 # Cadence plus final reveal is exactly the same presentation budget for every preset.
 totals=[]
 for value in [5,10,25,50]:
  interval(value);timing=page.evaluate('async()=>{const e=await import("./reasoning/evaluation-checkpoints.js");return {cadence:e.playbackCadence(),duration:e.revealDuration("play"),hold:e.initialPlaybackHold()}}');totals.append(timing['hold']+(200/value-1)*timing['cadence']+timing['duration']);check('Smooth reveal fits its cadence '+str(value),0<timing['duration']<=timing['cadence'])
 check('Approximately consistent full playback duration',all(abs(t-50000)<1e-6 for t in totals))
 # Real animation on all four tabs, including both dense verifier configurations.
 page.set_viewport_size({'width':1440,'height':1000});page.emulate_media(reduced_motion='no-preference')
 for tab in CONFIGS:
  choose(tab);interval(5);prefix='rh' if tab=='D' else 'lab';controller='rewardHacking' if tab=='D' else 'strategyLabs';page.locator('#'+prefix+'-before').click();idle();page.locator('#'+prefix+'-play').click();page.wait_for_function(controller+'.frame.step===0&&'+controller+'.motion.value>0&&'+controller+'.motion.value<5');page.locator('#'+prefix+'-pause').click();idle();saved=page.evaluate(controller+'.motion.value');page.wait_for_timeout(150);check('Smooth animation and pause '+tab,page.evaluate(controller+'.motion.value')==saved);interval(25);check('Interval change pauses and maps to actual checkpoint '+tab,step_value(tab)==0 and not page.evaluate(controller+'.state.playing'))
 if '--full-playback' in sys.argv:
  elapsed=[]
  for tab,value in [('A',5),('D',50)]:
   choose(tab);interval(value);prefix='rh' if tab=='D' else 'lab';controller='rewardHacking' if tab=='D' else 'strategyLabs';page.locator('#'+prefix+'-before').click();idle();start=time.perf_counter();page.locator('#'+prefix+'-play').click();page.wait_for_function(controller+'.frame.step===200&&!'+controller+'.state.playing&&!'+controller+'.motion.pending',timeout=70000);elapsed.append(time.perf_counter()-start);check('Complete real-time automatic playback '+str((tab,value)),step_value(tab)==200);print('REAL_TIME',tab,value,elapsed[-1],flush=True)
  check('Real-time durations remain approximately consistent',max(elapsed)/min(elapsed)<1.15 and all(45<t<65 for t in elapsed))
 # The same singleton must survive a rapid tab switch while a new page loads records.
 race=b.new_page(viewport={'width':1024,'height':900});race.goto(f'http://127.0.0.1:{server.server_port}/');race.locator('#reasoning').scroll_into_view_if_needed();race.wait_for_function('window.strategyLabs?.state.candidates&&!reasoningDemo.state.busy');race.evaluate("document.querySelector('[data-experiment=C]').click();document.querySelector('[data-experiment=D]').click()");race.wait_for_function('!reasoningDemo.state.busy&&reasoningDemo.state.experiment==="D"');check('Rapid tab switching preserves visible shared control',race.locator('#reward-hacking .evaluation-interval').is_visible() and race.locator('.evaluation-interval').count()==1);race.context.close()
 check('No browser or MathJax exceptions',not errors and page.locator('mjx-merror').count()==0 and page.evaluate('deepseek.mathStatus.errors.length===0'));page.context.close();b.close()
server.shutdown();Path('/private/tmp/deepseek-shared-interval-results.json').write_text(json.dumps({'checks':checks,'errors':errors}));print('PASS',checks,'shared interval and layout checks')
