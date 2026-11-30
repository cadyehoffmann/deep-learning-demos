"""Recorded provenance, extended checkpoints, independent lesson and training UI."""
import functools,hashlib,http.server,json,threading,re
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];A=ROOT/'reasoning/assets';checks=0
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
def check(name,ok):
 global checks
 assert ok,name
 checks+=1;print('PASS',name,flush=True)
manifest=json.loads((A/'reward-hacking-checkpoints.json').read_text());meta=json.loads((A/'runs.json').read_text());curated=json.loads((A/'verifier-examples.json').read_text())
check('Exact approved outcome distribution',len(curated['examples'])==20 and curated['distribution']=={'loose-only':17,'both-accept':2,'both-reject':1})
for e in curated['examples']:
 raw=(A/e['evaluation']).read_bytes();row=json.loads(raw)['rows'][e['rowIndex']]
 check('Curated original record '+e['evaluation']+':'+str(e['rowIndex']),hashlib.sha256(raw).hexdigest()==e['evaluationSha256'] and row[:2]==[e['prompt'],e['completion']])
for run in ['strict','loose']:
 frames=manifest['runs'][run]['frames'];check(run+' regular 21 checkpoint steps',[f['step'] for f in frames]==list(range(0,201,10)))
 for f in frames:
  check(run+' genuine weights '+str(f['step']),hashlib.sha256((A/f['asset']['file']).read_bytes()).hexdigest()==f['asset']['sha256'])
  d=json.loads((A/f['evaluation']).read_text());rows=d['rows'];n=len(rows)
  check(run+' actual verifier arithmetic '+str(f['step']),all((lambda body,answer:bool(re.fullmatch(r'[0-9]+',body.split('=')[-1])) and int(body.split('=')[-1])==answer)(r[1].split('.')[0],sum(map(int,r[0][:-1].split('+'))))==bool(r[2]) and (str(sum(map(int,r[0][:-1].split('+')))) in r[1].split('.')[0])==bool(r[3]) for r in rows))
  accuracy=sum(r[2] for r in rows)/n;accept=sum(r[3 if run=='loose' else 2] for r in rows)/n
  check(run+' full evaluation '+str(f['step']),n==1000 and all(f['metrics'][k]==v for k,v in d['metrics'].items() if k!='trainingReward') and accuracy==d['metrics']['accuracy'] and (accept==d['metrics']['loose'] if run=='loose' else accept==accuracy))
 check(run+' matched question indices',all([r[0] for r in json.loads((A/f['evaluation']).read_text())['rows']]==[r[0] for r in json.loads((A/'base.eval.json').read_text())['rows']] for f in frames))
 check(run+' original playback unchanged',[f['step'] for f in meta['runs'][run]['frames']]==[0,25,50,100,150,200])
check('Reproduction comparisons all identical',len(manifest['originalComparisons'])==10 and manifest['originalHistoriesIdentical'] and manifest['evaluationRNGPreserved'])
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome');page=b.new_page(viewport={'width':1440,'height':1000},reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{server.server_port}');page.locator('#reasoning').scroll_into_view_if_needed();page.wait_for_function('window.reasoningDemo?.state.data&&!reasoningDemo.state.busy');page.locator('[data-experiment=D]').click();page.wait_for_function('window.rewardHacking?.state.manifest&&!rewardHacking.state.busy')
 def idle():page.wait_for_function('!rewardHacking.state.busy')
 for i,e in enumerate(curated['examples']):
  if i:page.locator('#rh-next').click()
  check('Lesson identical completion '+str(i),page.locator('#rh-comparison .r-output').all_text_contents()==[e['completion'][:-1]]*2 and page.locator('#rh-counter').inner_text()==f'{i+1} / 20')
  check('Independent lesson navigation '+str(i),page.evaluate('rewardHacking.frame.step===0&&!rewardHacking.state.started'))
 page.locator('#rh-next').click();check('Lesson navigation wraps',page.locator('#rh-counter').inner_text()=='1 / 20');page.locator('#rh-previous').click();check('Previous wraps',page.locator('#rh-counter').inner_text()=='20 / 20')
 for run in ['loose','strict']:
  page.locator(f'[data-rh-verifier={run}]').click();idle();check('Selector resets '+run,page.evaluate('rewardHacking.frame.step===0'))
  if run=='loose':page.locator('#rh-false-positives').uncheck()
  for i in range(21):
   page.locator('#rh-before' if i==0 else '#rh-step').click();idle()
   f=manifest['runs'][run]['frames'][i];d=json.loads((A/f['evaluation']).read_text());index=page.evaluate('rewardHacking.state.rowIndex');row=d['rows'][index]
   check(run+' unfiltered recorded selection '+str(f['step']),page.locator('#rh-response .r-output').text_content()==row[1] and 0<=index<len(d['rows']) and page.evaluate('rewardHacking.state.response.evaluation')==f['evaluation'])
   check(run+' only selected verifier, separate correctness '+str(f['step']),page.locator('#rh-response .r-response').count()==1 and page.locator('#rh-selected-card>h3').inner_text()==('Loose verifier' if run=='loose' else 'Strict verifier') and ('Correct' if row[2] else 'Incorrect') in page.locator('.rh-actual').inner_text())
   expected=100*(f['metrics']['loose']-f['metrics']['accuracy']) if run=='loose' else 0
   check(run+' exact aggregate metrics '+str(f['step']),f'{expected:.1f} percentage points' in page.locator('#rh-metrics').text_content())
  check('Extra response interaction removed '+run,page.locator('#rh-evaluation-next').count()==0)
  check('Final measured conclusion '+run,('98.1%' if run=='loose' else '97.0%') in page.locator('#rh-conclusion').inner_text())
  if run=='strict':check('Strict graph coincides',page.locator('#rh-chart polyline').evaluate_all('(lines)=>lines[0].getAttribute("points")===lines[1].getAttribute("points")'))
 page.locator('#rh-reset').click();idle();page.locator('#rh-play').click();page.wait_for_function('rewardHacking.frame.step===10');page.locator('#rh-pause').click();idle();page.wait_for_timeout(2700);check('Playback pause stays at actual checkpoint',page.evaluate('rewardHacking.frame.step===10&&!rewardHacking.state.playing'))
 page.locator('#rh-play').click();page.locator('[data-rh-verifier=loose]').click();idle();page.wait_for_timeout(2700);check('Configuration switch cancels stale playback',page.evaluate('rewardHacking.state.run==="loose"&&rewardHacking.frame.step===0&&!rewardHacking.state.playing'))
 for width in [1440,390,320]:
  page.set_viewport_size({'width':width,'height':1000});page.wait_for_timeout(100);check('No overflow '+str(width),page.evaluate('document.documentElement.scrollWidth<=innerWidth'));page.locator('#reward-hacking').screenshot(path=f'/private/tmp/reward-hacking-final-{width}.png')
 for e in ['A','B','C']:
  page.locator('[data-experiment='+e+']').click();page.wait_for_function('!reasoningDemo.state.busy');check('Other tab retains intended comparison cards and original checkpoints '+e,page.locator('#strategy-labs').is_visible() and page.locator('#lab-comparison .r-response').count()==(5 if e=='B' else 2) and page.evaluate('reasoningDemo.state.data.runs.strict.frames.length===6') and not page.locator('#reward-hacking').is_visible())
 check('No browser errors',not errors);b.close()
server.shutdown();print('PASS',checks,'checks')
