"""Genuine provisional examples, conditional metrics, sliders, and common recorded playback."""
import functools,hashlib,http.server,json,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];A=ROOT/'reasoning/assets';meta=json.loads((A/'runs.json').read_text());dense=json.loads((A/'all-checkpoints.json').read_text());candidates=json.loads((A/'concept-candidates.json').read_text());derived=json.loads((ROOT/'reasoning/strategy-metrics-validation.json').read_text());checks=0
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
def check(name,ok):
 global checks
 assert ok,name
 checks+=1;print('PASS',name,flush=True)
for tab in ['A','B','C']:
 sets=candidates['tabs'][tab];check(tab+' twenty provisional sets',len(sets)==20 and candidates['status']=='provisional-awaiting-user-approval')
 for i,item in enumerate(sets):
  for r in item['responses']:
   raw=(A/r['evaluation']).read_bytes();row=json.loads(raw)['rows'][r['rowIndex']]
   check(f'{tab} candidate {i+1} {r["run"]}: source-exact',row[0]==item['prompt']==r['prompt'] and row[1]==r['completion'] and bool(row[2])==r['correct'] and row[5]==r['tokens']==len(r['completion']) and hashlib.sha256(raw).hexdigest()==r['evaluationSha256'])
  if tab=='B':check('B consistent checkpoint and all genuine betas '+str(i),{r['step'] for r in item['responses']}=={200} and [r['beta'] for r in item['responses']]==[0,.25,.5,.75,1])
 if tab in ['A','C']:check(tab+' all four correctness pairings',all(sum(tuple(r['correct'] for r in item['responses'])==pair for item in sets)==5 for pair in [(True,True),(False,True),(True,False),(False,False)]))
def recorded_metrics(frame):
 rows=json.loads((A/frame['evaluation']).read_text())['rows'];direct=[r for r in rows if not r[4]];scratch=[r for r in rows if r[4]]
 return dict(step=frame['step'],directCount=len(direct),scratchCount=len(scratch),directAccuracy=sum(r[2] for r in direct)/len(direct) if direct else None,scratchAccuracy=sum(r[2] for r in scratch)/len(scratch) if scratch else None,accuracy=frame['metrics']['accuracy'],directUsage=len(direct)/len(rows),scratchUsage=len(scratch)/len(rows),meanLength=frame['metrics']['length'],meanFinalReward=frame['metrics']['trainingReward'])
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome');page=b.new_page(viewport={'width':1440,'height':1000},reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{server.server_port}/');page.locator('#reasoning').scroll_into_view_if_needed();page.wait_for_function('window.strategyLabs?.state.candidates&&!reasoningDemo.state.busy')
 def idle():page.wait_for_function('!strategyLabs.state.busy&&!reasoningDemo.state.busy')
 def choose(tab):page.locator('[data-experiment='+tab+']').click();idle()
 for tab in ['A','B','C']:
  choose(tab);check(tab+' intended sections and initially hidden training card',page.locator('#strategy-labs section:visible').count()==2 and page.locator('#lab-response').is_hidden() and page.locator('.lab-provisional').count()==0 and page.locator('.curated-disclosure').is_visible())
  for i,item in enumerate(candidates['tabs'][tab]):
   if i:page.locator('#lab-next').click()
   check(f'{tab} candidate navigation {i+1}: exact recordings',page.locator('#lab-comparison .r-output').all_text_contents()==[r['completion'][:-1] for r in item['responses']] and page.locator('#lab-counter').inner_text()==f'{i+1} / 20')
  page.locator('#lab-next').click();check(tab+' next wraps',page.locator('#lab-counter').inner_text()=='1 / 20');page.locator('#lab-previous').click();check(tab+' previous wraps',page.locator('#lab-counter').inner_text()=='20 / 20')
  page.locator('#lab-reset').click();page.locator('#lab-before').click();idle();check(tab+' before shortcut shows real initial evaluation',page.evaluate('strategyLabs.frame.step===0&&strategyLabs.state.started&&!!strategyLabs.state.response'))
  page.locator('#lab-after').click();idle();check(tab+' after shortcut loads real final evaluation',page.evaluate('strategyLabs.frame.step===200&&!!strategyLabs.stats'))
  before=page.evaluate('JSON.stringify(strategyLabs.state.response)')
  page.locator('#lab-next').click();check(tab+' curated navigation independent of training',page.evaluate('JSON.stringify(strategyLabs.state.response)')==before)
 choose('A');page.locator('#lab-after').click();idle();snap=page.evaluate('JSON.stringify({run:strategyLabs.state.run,index:strategyLabs.state.index,response:strategyLabs.state.response,stats:strategyLabs.stats})')
 for mode,expected in [('direct',['direct','overall']),('scratchpad',['scratchpad','overall']),('both',['direct','scratchpad','overall'])]:
  page.locator('[data-strategy='+mode+']').click();check('A strategy view '+mode,page.locator('#lab-accuracy-chart polyline').evaluate_all('(es)=>es.map(e=>e.dataset.series)')==expected and snap==page.evaluate('JSON.stringify({run:strategyLabs.state.run,index:strategyLabs.state.index,response:strategyLabs.state.response,stats:strategyLabs.stats})') and page.locator('#lab-usage').is_visible())
 check('A flags final direct n=5', 'n = 5' in page.locator('#lab-count-caution').inner_text() and page.evaluate('strategyLabs.stats.directAccuracy===.4&&strategyLabs.stats.directCount===5'))
 for tab,runs in [('A',['strict']),('B',['strict','beta025','beta050','beta075','beta1']),('C',['strict','length005','length01','length015','length020'])]:
  choose(tab)
  for index,run in enumerate(runs):
   if tab!='A':page.locator('#lab-parameter').evaluate('(e,v)=>e.value=v',meta['runs'][run]['beta' if tab=='B' else 'lambda_']);page.locator('#lab-parameter').dispatch_event('input');idle()
   page.locator('#lab-before').click();idle()
   expected_frames=[f for f in dense['runs'][run]['frames'] if f['step']%10==0]
   for i in range(len(expected_frames)):
    if i:page.locator('#lab-step').click();idle()
    got=page.evaluate('strategyLabs.stats');expected=recorded_metrics(expected_frames[i])
    check(f'{tab}/{run}/{expected["step"]}: exact strategy counts and rates',all(got[k]==expected[k] for k in ['directCount','scratchCount','directAccuracy','scratchAccuracy','accuracy','directUsage','scratchUsage','meanLength']))
    check('Weighted mixture reconciles '+run+str(i),abs(got['accuracy']-got['directUsage']*(got['directAccuracy'] or 0)-got['scratchUsage']*(got['scratchAccuracy'] or 0))<1e-12)
    r=page.evaluate('strategyLabs.state.response');rows=json.loads((A/r['evaluation']).read_text())['rows'];check('Unfiltered response source '+run+str(i),rows[r['rowIndex']][:2]==[r['prompt'],r['completion']] and page.locator('#lab-response .r-output').text_content()==r['completion'])
    check('Usage widths target real counts '+run+str(i),abs(page.locator('#lab-direct-fill').evaluate('(e)=>parseFloat(e.style.width)')-100*got['directUsage'])<1e-9 and abs(page.locator('#lab-scratch-fill').evaluate('(e)=>parseFloat(e.style.width)')-100*got['scratchUsage'])<1e-9)
   if tab=='B':check('B separate KL units '+run,page.locator('#lab-secondary-title').inner_text()=='KL divergence over training' and 'nats/token' in page.locator('#lab-secondary-chart').text_content())
   if tab=='C':check('C separate length/final reward '+run,page.locator('#lab-secondary-title').inner_text()=='Mean response length over training' and f'{expected["meanFinalReward"]:.3f}' in page.locator('#lab-metrics').inner_text())
  page.locator('#lab-reset').click();check(tab+' reset hides response',page.locator('#lab-response').is_hidden())
 choose('C');original=page.locator('#lab-comparison .r-output').all_text_contents();tokenCounts=[r['tokens'] for r in candidates['tabs']['C'][0]['responses']];training=page.evaluate('JSON.stringify({run:strategyLabs.state.run,index:strategyLabs.state.index})')
 for j in range(21):
  value=j/100;page.locator('#lab-concept-lambda').evaluate('(e,v)=>e.value=v',value);page.locator('#lab-concept-lambda').dispatch_event('input')
  check('Continuous conceptual lambda '+str(value),page.locator('#lab-comparison .r-output').all_text_contents()==original and training==page.evaluate('JSON.stringify({run:strategyLabs.state.run,index:strategyLabs.state.index})') and all(float(e)==round(1-value*t,2) for e,t in zip(page.locator('#lab-comparison .lab-reward-calculation').evaluate_all('(es)=>es.map(e=>e.dataset.finalReward)'),tokenCounts)))
 for _ in range(5):page.locator('#lab-next').click()
 check('Negative final rewards are not clamped',float(page.locator('#lab-comparison .lab-reward-calculation').first.get_attribute('data-final-reward'))<0)
 check('Existing math typesetter renders requested formulas',page.locator('#lab-length-formula mjx-container').count()>0)
 zero=page.evaluate("async()=>{const {strategyMetrics}=await import('./reasoning/recorded-labs-core.js');return strategyMetrics([['1+1+1=','3.',1,1,0,2]])}")
 check('Zero conditional denominator is unavailable',zero['scratchCount']==0 and zero['scratchAccuracy'] is None)
 gap=page.evaluate("""async()=>{const {drawRecordedGraph}=await import('./reasoning/recorded-labs-core.js'),svg=document.createElementNS('http://www.w3.org/2000/svg','svg');drawRecordedGraph(svg,[{step:0,v:.2},{step:25,v:null},{step:50,v:.7}],[{key:'test-only',label:'Synthetic gap unit fixture',color:'green',value:f=>f.v}]);return {segments:svg.querySelectorAll('polyline').length,points:svg.querySelectorAll('circle').length,missing:!svg.querySelector('[data-step="25"]')}}""")
 check('Null conditional rate creates a gap, never a zero point',gap=={'segments':2,'points':2,'missing':True})
 choose('A');page.locator('#lab-play').click();page.wait_for_function('strategyLabs.frame.step===10');page.locator('#lab-pause').click();idle();step=page.evaluate('strategyLabs.frame.step');page.wait_for_timeout(2700);check('Pause freezes synchronized checkpoint',page.evaluate('strategyLabs.frame.step')==step)
 page.locator('#lab-play').click();choose('B');page.locator('#lab-parameter').evaluate('(e)=>e.value=1');page.locator('#lab-parameter').dispatch_event('input');page.wait_for_timeout(2700);check('Config switch cancels stale playback',page.evaluate('strategyLabs.state.run==="beta1"&&!strategyLabs.state.started&&!strategyLabs.state.playing'))
 for width in [1440,1024,390,320]:
  page.set_viewport_size({'width':width,'height':1000})
  for tab in ['A','B','C','D']:
   choose(tab)
   if tab=='D':page.wait_for_function('window.rewardHacking?.state.manifest&&!rewardHacking.state.busy');page.locator('#rh-after').click();page.wait_for_function('!rewardHacking.state.busy')
   else:page.locator('#lab-after').click();idle()
   page.wait_for_timeout(150);check(f'No page overflow {tab}/{width}',page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
   if width in [1440,390]:page.locator('#reasoning').screenshot(path=f'/private/tmp/deepseek-unified-{tab}-{width}.png')
 check('No browser errors',not errors);b.close()
server.shutdown();Path('/private/tmp/deepseek-four-tabs-results.json').write_text(json.dumps({'checks':checks,'errors':errors}));print('PASS',checks,'four-tab checks')
