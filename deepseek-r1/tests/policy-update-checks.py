"""Snapshot-driven whale comparison, exact objectives, shared histories and read-only replay."""
import functools,http.server,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];checks=0
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start()
def check(name,ok):
 global checks
 assert ok,name
 checks+=1;print('PASS',name,flush=True)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(channel='chrome');page=b.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));base=f'http://127.0.0.1:{server.server_port}'
  page.goto(base+'/tests/');page.wait_for_function('window.testResults');check('Existing numerical and training-state tests',page.evaluate('testResults.every(t=>t.pass)'))
  page.goto(base);page.wait_for_function('window.deepseek');page.evaluate('deepseek.playback.speed=80')
  def wait():page.wait_for_function('!deepseek.playback.animating')
  def snap():return page.evaluate('JSON.stringify(deepseek.training.snapshot())')
  def parameter(name,value):page.locator('#'+name).evaluate('(e,v)=>e.value=v',value);page.locator('#'+name).dispatch_event('change')
  def next():page.locator('#next').click();wait()
  def consistent():return page.evaluate('''()=>{const r=deepseek.training.current,main=[...document.querySelectorAll('#policy-bars .candidate')],update=[...document.querySelectorAll('#update-policy-bars .candidate')],counts=[0,0,0,0];for(const record of deepseek.training.rounds)if(record.committed)for(const j of record.outcomes)counts[j]++;return main.every((e,j)=>e.dataset.sampleTotal===String(counts[j])&&update[j].dataset.sampleTotal===String(counts[j])&&e.querySelector('.sample-strip').innerHTML===update[j].querySelector('.sample-strip').innerHTML&&e.querySelectorAll('.sample-indicator').length===counts[j]&&e.querySelectorAll('.current-sample').length===r.outcomes.filter(k=>k===j).length);}''')
  for g,beta,prior in [(2,0,False),(4,.04,False),(8,5,False),(14,.04,True),(32,5,True)]:
   page.locator('#reset').click();parameter('beta',beta)
   if prior:page.locator('#train').click();page.wait_for_function('deepseek.activity==="idle"')
   parameter('group',g);page.locator('#watch').click()
   for _ in range(3):next()
   if g==4:
    page.locator('#explore-composition').click();saved=snap();text=page.locator('#composition-explorer').inner_text();check('Exploration wording and independent state','hypothetical' not in text.lower() and 'Explore group composition' in text and 'This exploration does not affect the actual training process.' in text)
    parameter('hypothetical-correct',0);page.locator('#hypothetical-correct').dispatch_event('input');check('Exploration does not alter real training',snap()==saved);page.locator('#explore-composition').click()
   page.evaluate('deepseek.playback.speed=1');page.locator('#next').click();page.wait_for_function('deepseek.playback.progress>.75');page.evaluate('deepseek.playback.pause()')
   check('Main and Step 4 share the same animated widths G='+str(g),page.evaluate('''()=>{const r=deepseek.training.current;return r.beforeMetrics.p.every((v,j)=>Math.abs(parseFloat(document.getElementById('update-before-fill-'+j).style.width)-100*v)<.051&&document.getElementById('fill-'+j).style.width===document.getElementById('update-fill-'+j).style.width);}'''))
   check('Shared exact cumulative marks and current group G='+str(g),consistent())
   frozen=page.evaluate('({progress:deepseek.playback.progress,y:scrollY,scale:deepseek.camera.scale,bars:document.getElementById("update-policy-bars").innerHTML})');saved=snap();page.wait_for_timeout(150);check('Paused bars, history and camera remain frozen G='+str(g),frozen==page.evaluate('({progress:deepseek.playback.progress,y:scrollY,scale:deepseek.camera.scale,bars:document.getElementById("update-policy-bars").innerHTML})') and saved==snap())
   check('Current round parameters and exact engine loss G='+str(g),page.evaluate('''async()=>{const {objective}=await import('./model.js'),r=deepseek.training.current,o=objective(r.before,deepseek.training.reference,r.outcomes,r.stats.advantages,r.params.beta);return Math.abs(o.loss-r.loss.loss)<1e-12&&r.after.every((z,j)=>Math.abs(z-(r.before[j]-r.params.rate*o.gradient[j]))<1e-12)&&document.getElementById('update-beta').dataset.mathFallback==='β = '+r.params.beta&&document.getElementById('update-learning-rate').querySelector('span').dataset.mathFallback==='η = '+r.params.rate;}'''))
   if g==4:page.locator('#update-node').screenshot(path='/private/tmp/expanded-policy-update-desktop.png')
   page.evaluate('deepseek.playback.speed=80');page.locator('#next').click();wait();check('Step 4 holds before return G='+str(g),page.evaluate('deepseek.walkthroughStep===4&&deepseek.activity==="watch"'));page.locator('#next').click();page.wait_for_function('deepseek.activity==="idle"');check('Step 4 completes without another update G='+str(g),saved==snap() and consistent())
   check('Both probability snapshots and per-round deltas are actual G='+str(g),page.evaluate('''()=>{const r=deepseek.training.current;return r.afterMetrics.p.every((p,j)=>document.getElementById('update-before-'+j).textContent==='Before '+(100*r.beforeMetrics.p[j]).toFixed(1)+'%'&&document.getElementById('update-after-'+j).textContent==='After '+(100*p).toFixed(1)+'%'&&Math.abs(parseFloat(document.getElementById('update-fill-'+j).style.width)-100*p)<.051);}'''))
   page.locator('#play').click();page.wait_for_function('deepseek.activity==="idle"');check('Replay preserves samples, RNG, logits and updates G='+str(g),saved==snap() and consistent())
  for correct in [False,True]:
   seed=page.evaluate("""async correct=>{const m=await import('./model.js');for(let seed=0;seed<10000;seed++){const sampled=m.sample(m.softmax(m.INITIAL),2,seed);if(sampled.outcomes.every(j=>m.verify(m.CANDIDATES[j].text)===Number(correct)))return seed;}}""",correct)
   page.locator('#reset').click();page.evaluate('(seed)=>deepseek.training.reset(seed)',seed);parameter('group',2);parameter('beta',5);page.locator('#watch').click()
   for _ in range(5):next()
   check('Identical rewards give neutral unchanged probabilities '+str(correct),page.evaluate("deepseek.training.current.stats.std===0&&deepseek.training.current.beforeMetrics.p.every((v,j)=>v===deepseek.training.current.afterMetrics.p[j])&&document.querySelectorAll('#update-policy-bars .probability-change.neutral').length===4"))
  page.locator('#reset').click();parameter('group',4);parameter('beta',0);page.locator('#train').click();page.wait_for_function('deepseek.activity==="idle"');parameter('group',2);parameter('beta',5)
  found=False
  for _ in range(8):
   page.locator('#watch').click()
   for _ in range(5):next()
   if page.evaluate('deepseek.training.current.stats.std===0'):
    check('Zero policy-gradient signal can still produce a genuine KL update',page.evaluate('''()=>{const r=deepseek.training.current;return r.loss.pgGradient.every(x=>Math.abs(x)<1e-12)&&r.loss.kl>0&&r.after.some((v,j)=>Math.abs(v-r.before[j])>1e-9);}'''));found=True;break
  check('Observed actual zero-variance group after nonuniform training',found)
  # Fit the whole expanded box on desktop/laptop before the established return loop.
  for width,height in [(1440,1000),(1366,768),(390,900)]:
   page.set_viewport_size({'width':width,'height':height});page.locator('#reset-round').click()
   for _ in range(3):next()
   page.evaluate('deepseek.playback.speed=1');page.locator('#next').click();page.wait_for_function('deepseek.playback.progress>.55');page.evaluate('deepseek.playback.pause()')
   check('No horizontal overflow '+str(width),page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
   if width>1000:check('Whole update framed below sticky toolbar '+str(width),page.evaluate('''()=>{const r=document.getElementById('update-node').getBoundingClientRect(),bar=document.querySelector('.walk-toolbar').getBoundingClientRect();return r.top>=bar.bottom-1&&r.bottom<=innerHeight+1;}'''))
   check('Before/after tracks and whale do not overlap '+str(width),page.locator('#update-policy-bars .policy-pair').evaluate_all('''pairs=>pairs.every(p=>{const a=p.querySelector('.before-track').getBoundingClientRect(),b=p.querySelectorAll('.track')[1].getBoundingClientRect(),w=p.querySelector('.policy-whale').getBoundingClientRect();return a.bottom<=w.top+1&&w.bottom<=b.top+1&&Math.abs(a.left-b.left)<1&&Math.abs(a.width-b.width)<1;})'''))
   page.locator('#update-node').screenshot(path=f'/private/tmp/expanded-policy-update-{width}.png');page.evaluate('deepseek.playback.speed=80');page.locator('#next').click();wait();page.locator('#next').click();page.wait_for_function('deepseek.activity==="idle"')
  check('MathJax and browser clean',not errors and page.locator('mjx-merror').count()==0);page.context.close();b.close()
 print('PASS',checks,'policy-update checks')
finally:server.shutdown()
