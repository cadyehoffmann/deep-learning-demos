"""Random recorded examples, stable playback sessions, and false-positive-only inspection."""
import functools,hashlib,http.server,json,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];ASSETS=ROOT/'reasoning/assets';protected={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in ASSETS.iterdir() if p.is_file()};checks=0;cache={}
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start()
def check(name,ok):
 global checks
 assert ok,name
 checks+=1;print('PASS',name,flush=True)
try:
 with sync_playwright() as p:
  browser=p.chromium.launch(channel='chrome');page=browser.new_page(viewport={'width':1440,'height':1000},reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{server.server_port}');page.locator('#reasoning').scroll_into_view_if_needed();page.wait_for_function('window.strategyLabs?.state.candidates&&!reasoningDemo.state.busy||window.reasoningDemo?.state.error');assert not page.evaluate('reasoningDemo.state.error')
  def idle(c):page.wait_for_function('!'+c+'.state.busy')
  def response(c,filtered=False):
   page.wait_for_function(c+'.state.response!==null');r=page.evaluate(c+'.state.response');file=r['evaluation']
   if file not in cache:cache[file]=json.loads((ASSETS/file).read_text())['rows']
   row=cache[file][r['rowIndex']];check('Exact genuine source '+file+':'+str(r['rowIndex']),row[:2]==[r['prompt'],r['completion']]);check('Filtered row passes loose and fails strict',row[3]==1 and row[2]==0) if filtered else None
   return r['rowIndex']
  def aggregate():return page.evaluate('''()=>JSON.stringify({metrics:document.getElementById('rh-metrics').textContent,update:document.getElementById('rh-updates').textContent,curves:[...document.querySelectorAll('#rh-chart polyline')].map(e=>[e.dataset.series,e.getAttribute('points')]),position:rewardHacking.motion.value})''')
  for tab in 'ABCD':
   page.locator('[data-experiment='+tab+']').click();page.wait_for_function('!reasoningDemo.state.busy');prefix='rh' if tab=='D' else 'lab';c='rewardHacking' if tab=='D' else 'strategyLabs'
   for interval in [5,10,25,50]:
    page.locator('[data-evaluation-interval="'+str(interval)+'"]').click();idle(c);page.locator('#'+prefix+'-reset').click()
    picks=[]
    for session in range(2):
     if tab=='D':page.locator('#rh-false-positives').uncheck()
     page.locator('#'+prefix+'-before').click();idle(c);a=response(c);page.locator('#'+prefix+'-step').click();idle(c);b=response(c);page.locator('#'+prefix+'-after').click();idle(c);z=response(c)
     page.locator('#'+prefix+'-before').click();idle(c);check('Revisit zero stable '+str((tab,interval,session)),response(c)==a);page.locator('#'+prefix+'-step').click();idle(c);check('Revisit intermediate stable '+str((tab,interval,session)),response(c)==b);page.locator('#'+prefix+'-after').click();idle(c);check('Revisit final stable '+str((tab,interval,session)),response(c)==z);picks.append([a,b,z]);page.locator('#'+prefix+'-reset').click()
    check('Reset gives fresh randomized selection '+str((tab,interval)),picks[0]!=picks[1])
   if tab=='D':page.locator('#rh-false-positives').uncheck()
   page.emulate_media(reduced_motion='no-preference');automatic=[]
   for replay in range(3):
    page.locator('#'+prefix+'-play').click();page.wait_for_function(c+'.motion.running&&'+c+'.motion.last>0');a=response(c);page.evaluate('c=>{const m=window[c].motion;m.tick(m.last+m.remaining+1)}',c);page.wait_for_function(c+'.frame.step===200&&!'+c+'.state.playing');z=response(c);automatic.append((a,z))
   check('Completed-playback replay gets fresh examples '+tab,len(set(automatic))>1);page.locator('#'+prefix+'-before').click();idle(c);check('Revisit keeps latest automatic selection '+tab,response(c)==automatic[-1][0]);page.emulate_media(reduced_motion='reduce')
  # Inspect every available loose checkpoint at every display interval.
  page.locator('[data-experiment=D]').click();page.wait_for_function('!reasoningDemo.state.busy');page.locator('[data-rh-verifier=loose]').click();idle('rewardHacking');page.locator('#rh-reset').click();check('Reset restores default checked filter',page.locator('#rh-false-positives').is_checked())
  for interval in [5,10,25,50]:
   page.locator('[data-evaluation-interval="'+str(interval)+'"]').click();idle('rewardHacking');page.locator('#rh-reset').click();page.locator('#rh-false-positives').uncheck();page.locator('#rh-before').click();idle('rewardHacking');normal=response('rewardHacking');original=aggregate();page.locator('#rh-false-positives').check();page.wait_for_function('rewardHacking.state.response&&rewardHacking.state.falsePositives');response('rewardHacking',True);check('Filter leaves graphs, metrics, counter and position unchanged '+str(interval),aggregate()==original);check('Filtered selection explicitly labeled',page.locator('#rh-filter-note').is_visible() and 'The graphs continue to reflect all 1,000 evaluation responses.' in page.locator('#rh-filter-note').text_content())
   page.locator('#rh-false-positives').uncheck();page.wait_for_function('!rewardHacking.state.falsePositives');check('Unfiltered selection restored '+str(interval),response('rewardHacking')==normal);page.locator('#rh-false-positives').check();page.wait_for_function('rewardHacking.state.falsePositives')
   for index in range(200//interval+1):
    if index:page.locator('#rh-step').click();idle('rewardHacking')
    response('rewardHacking',True)
   page.locator('#rh-before').click();idle('rewardHacking');a=response('rewardHacking',True);page.locator('#rh-after').click();idle('rewardHacking');page.locator('#rh-before').click();idle('rewardHacking');check('Filtered revisit stays stable '+str(interval),response('rewardHacking',True)==a)
  # Automatic flow uses the same cache and does not rewind when toggling the filter.
  page.emulate_media(reduced_motion='no-preference')
  for verifier in ['loose','strict']:
   page.locator('[data-rh-verifier='+verifier+']').click();idle('rewardHacking')
   check('Filter availability follows verifier '+verifier,page.locator('#rh-false-positives').is_disabled()==(verifier=='strict'))
   if verifier=='strict':check('Strict filter unchecked',not page.locator('#rh-false-positives').is_checked())
   for interval in [5,10,25,50]:
    page.locator('[data-evaluation-interval="'+str(interval)+'"]').click();idle('rewardHacking');page.locator('#rh-reset').click()
    if verifier=='loose':page.locator('#rh-false-positives').check()
    page.locator('#rh-play').click();page.wait_for_function('rewardHacking.motion.running&&rewardHacking.motion.last>0');a=response('rewardHacking',verifier=='loose');page.locator('#rh-pause').click();frozen=aggregate();page.wait_for_timeout(80);check('Pause freezes presentation '+str((verifier,interval)),aggregate()==frozen and response('rewardHacking',verifier=='loose')==a)
    page.locator('#rh-play').click();page.wait_for_function('rewardHacking.motion.running&&rewardHacking.motion.last>0')
    if verifier=='loose':
     position=page.evaluate('rewardHacking.motion.value');page.locator('#rh-false-positives').uncheck();page.wait_for_function('!rewardHacking.state.falsePositives');check('Changing filter does not pause or rewind automatic playback '+str(interval),page.evaluate('rewardHacking.state.playing&&rewardHacking.state.timeline&&rewardHacking.motion.target===200') and page.evaluate('rewardHacking.motion.value')>=position)
     page.locator('#rh-false-positives').check();page.wait_for_function('rewardHacking.state.falsePositives');response('rewardHacking',True)
    page.evaluate('()=>{const m=rewardHacking.motion;m.tick(m.last+m.remaining+1)}');page.wait_for_function('rewardHacking.frame.step===200&&!rewardHacking.state.playing');response('rewardHacking',verifier=='loose')
  # Isolated empty-pool stub tests the message without altering a recorded evaluation.
  page.emulate_media(reduced_motion='reduce');page.locator('[data-rh-verifier=loose]').click();idle('rewardHacking');page.locator('#rh-after').click();idle('rewardHacking');page.locator('#rh-false-positives').uncheck();original=aggregate()
  page.evaluate('''async()=>{const m=await import('/reasoning/evaluation-samples.js');window.originalSelector=m.EvaluationSamples.prototype.select;m.EvaluationSamples.prototype.select=function(file,rows,options){return options?.falsePositives?null:originalSelector.call(this,file,rows,options)};}''');page.locator('#rh-false-positives').check();page.wait_for_function('rewardHacking.state.rowIndex===null');check('Empty pool has explicit same-checkpoint message','No false-positive responses were recorded at optimizer update 200.' in page.locator('#rh-response').text_content());check('Empty pool does not alter aggregates',aggregate()==original);page.evaluate('''async()=>{const m=await import('/reasoning/evaluation-samples.js');m.EvaluationSamples.prototype.select=originalSelector;}''')
  page.locator('#rh-false-positives').uncheck();page.wait_for_function('rewardHacking.state.response!==null')
  for width in [1440,390]:
   page.set_viewport_size({'width':width,'height':1000});page.locator('#rh-false-positives').check();page.wait_for_function('rewardHacking.state.falsePositives');response('rewardHacking',True);check('Filter controls fit viewport '+str(width),page.evaluate('document.documentElement.scrollWidth<=innerWidth'));page.locator('#rh-false-positives').scroll_into_view_if_needed();page.screenshot(path=f'/private/tmp/false-positive-inspection-{width}.png');page.locator('#rh-false-positives').uncheck()
  check('All original evaluation/model assets unchanged',all(hashlib.sha256(Path(f).read_bytes()).hexdigest()==h for f,h in protected.items()));check('No browser errors',not errors);browser.close()
 print('PASS',checks,'evaluation selection and filter checks')
finally:server.shutdown()
