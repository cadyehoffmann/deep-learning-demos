"""Actual-group plots, isolated composition exploration, layout and playback regression."""
import functools,http.server,threading,json
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start()
checks=0

def check(name,ok):
 global checks
 assert ok,name
 checks+=1;print('PASS',name,flush=True)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(channel='chrome');page=b.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{server.server_port}/tests/');page.wait_for_function('window.testResults');check('Existing numerical and engine suite',page.evaluate('testResults.every(t=>t.pass)'));page.goto(f'http://127.0.0.1:{server.server_port}/');page.wait_for_function('window.deepseek');page.evaluate('deepseek.playback.speed=25')
  def wait():page.wait_for_function('!deepseek.playback.animating')
  def snapshot():return page.evaluate('JSON.stringify(deepseek.training.snapshot())')
  def start(g):
   page.locator('#reset').click();page.locator('#group').evaluate('(e,g)=>e.value=g',g);page.locator('#group').dispatch_event('change');page.locator('#watch').click()
   for _ in range(3):page.locator('#next').click();wait()
  for width,g in [(1440,2),(1440,4),(1440,8),(1440,14),(1440,16),(1440,32),(390,4),(390,32)]:
   page.set_viewport_size({'width':width,'height':1000 if width>400 else 900});start(g)
   check(f'Exact sample dots and advantages G={g}, width={width}',page.evaluate('''()=>{const r=deepseek.training.current;const dots=[...document.querySelectorAll('#reward-distribution circle')],bars=[...document.querySelectorAll('#learning-signal rect')],items=[...document.querySelectorAll('.individual-advantage')].sort((a,b)=>Number(a.dataset.sampleId)-Number(b.dataset.sampleId));return dots.length===r.rewards.length&&bars.length===r.rewards.length&&items.length===r.rewards.length&&r.rewards.every((v,i)=>Number(dots[i].dataset.reward)===v&&Number(dots[i].dataset.sample)===i+1&&Math.abs(Number(bars[i].dataset.advantage)-r.stats.advantages[i])<1e-12&&Number(items[i].dataset.sampleId)===i+1);}'''))
   check('Responsive paired rows '+str((width,g)),page.evaluate('''()=>{const a=document.getElementById('statistics-equation').getBoundingClientRect(),b=document.getElementById('reward-distribution').getBoundingClientRect(),c=document.getElementById('advantage-equation').getBoundingClientRect(),d=document.getElementById('learning-signal').getBoundingClientRect();return innerWidth>900?b.left>a.right&&d.left>c.right:b.top>=a.bottom&&d.top>=c.bottom;}'''))
   check('Camera includes full comparison width '+str((width,g)),page.locator('#comparison-node').evaluate('(e)=>{const r=e.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth}'))
   check('No page overflow '+str((width,g)),page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
   check('All individual equations typeset '+str((width,g)),page.locator('.individual-equation mjx-container').count()==g and page.locator('mjx-merror').count()==0)
  # Every supported G uses one actual stochastic group, never an illustrative fixture.
  page.set_viewport_size({'width':1440,'height':1000});page.evaluate('deepseek.playback.speed=2000')
  check('Population statistics for every binary composition G2–32',page.evaluate("""async()=>{const {statistics}=await import('./model.js');for(let g=2;g<=32;g++)for(let n=0;n<=g;n++){const rewards=Array.from({length:g},(_,i)=>i<n?1:0),s=statistics(rewards),mu=n/g,sigma=Math.sqrt(mu*(1-mu));if(Math.abs(s.mean-mu)>1e-12||Math.abs(s.std-sigma)>1e-12||s.advantages.some((a,i)=>Math.abs(a-(sigma<1e-12?0:(rewards[i]-mu)/sigma))>1e-12))return false;}return true;}"""))
  for g in range(2,33):
   page.evaluate("""g=>{document.getElementById('reset').click();const e=document.getElementById('group');e.value=g;e.dispatchEvent(new Event('change'));document.getElementById('watch').click();}""",g)
   for _ in range(3):page.evaluate("document.getElementById('next').click()");wait()
   page.wait_for_function("document.querySelectorAll('.individual-equation mjx-container').length===deepseek.training.current.rewards.length")
   check('All sampled values and graph bounds G='+str(g),page.evaluate("""()=>{const r=deepseek.training.current,g=r.rewards.length,qs=s=>[...document.querySelectorAll(s)],circles=qs('#reward-pool .reward-token'),dots=qs('#reward-distribution circle'),bars=qs('#learning-signal rect'),items=qs('.individual-advantage').sort((a,b)=>Number(a.dataset.sampleId)-Number(b.dataset.sampleId)),svg=document.querySelector('#learning-signal svg'),min=Number(svg.dataset.axisMin),max=Number(svg.dataset.axisMax),m=Math.max(1,...r.stats.advantages.map(Math.abs)),mu=r.rewards.reduce((a,b)=>a+b,0)/g,std=Math.sqrt(r.rewards.reduce((a,b)=>a+(b-mu)**2,0)/g);return circles.length===g&&dots.length===g&&bars.length===g&&items.length===g&&Math.abs(mu-r.stats.mean)<1e-12&&Math.abs(std-r.stats.std)<1e-12&&min===-m&&max===m&&r.rewards.every((v,i)=>Number(circles[i].dataset.reward)===v&&Number(circles[i].dataset.sample)===i+1&&Number(dots[i].dataset.reward)===v&&Number(dots[i].dataset.sample)===i+1&&Number(bars[i].dataset.sample)===i+1&&Number(bars[i].dataset.advantage)===r.stats.advantages[i]&&Number(items[i].dataset.advantage)===r.stats.advantages[i]&&items[i].textContent.includes(r.stats.advantages[i]>1e-12?'Encourage':r.stats.advantages[i]<-1e-12?'Discourage':'No relative learning signal'));}"""))
  page.evaluate('deepseek.playback.speed=25')
  for correct in [False,True]:
   seed=page.evaluate("""async correct=>{const m=await import('./model.js');for(let seed=0;seed<10000;seed++){const s=m.sample([.25,.25,.25,.25],4,seed);if(s.outcomes.every(j=>m.verify(m.CANDIDATES[j].text)===Number(correct)))return seed;}}""",correct)
   page.locator('#reset').click();page.evaluate('(seed)=>deepseek.training.reset(seed)',seed);page.locator('#group').evaluate('(e)=>e.value=4');page.locator('#group').dispatch_event('change');page.locator('#watch').click()
   for _ in range(3):page.locator('#next').click();wait()
   check('Actual identical reward group '+str(correct),page.evaluate('deepseek.training.current.stats.std===0&&[...document.querySelectorAll(".individual-advantage")].every(e=>Number(e.dataset.advantage)===0&&e.textContent.includes("No relative learning signal"))') and page.locator('mjx-merror').count()==0)
  page.set_viewport_size({'width':1440,'height':1000});start(4);saved=snapshot();page.locator('#explore-composition').click()
  check('Explorer begins with actual composition',page.evaluate('Number(document.getElementById("hypothetical-size").value)===deepseek.training.current.rewards.length&&Number(document.getElementById("hypothetical-correct").value)===deepseek.training.current.rewards.reduce((a,b)=>a+b,0)'))
  for g,c in [(2,0),(2,2),(4,3),(14,1),(32,32),(32,0),(32,16)]:
   for field,value in [('hypothetical-size',g),('hypothetical-correct',c)]:page.locator('#'+field).evaluate('(e,v)=>e.value=v',value);page.locator('#'+field).dispatch_event('input')
   check('Hypothetical group isolated '+str((g,c)),snapshot()==saved and page.locator('#hypothetical-distribution circle').count()==g)
   if c in (0,g):check('Zero spread gives no relative signal '+str((g,c)),'0.000' in page.locator('#hypothetical-statistics').inner_text() and 'KL' in page.locator('#hypothetical-interpretation').inner_text())
  page.locator('#explore-composition').click();page.locator('#next').click();wait();check('Explorer leaves one genuine optimizer update',page.evaluate('deepseek.training.history.length===1'))
  saved=snapshot();page.locator('#play').click();page.wait_for_function('deepseek.activity==="idle"');check('Replay does not change training state',snapshot()==saved)
  for motion in ['no-preference','reduce']:
   page.emulate_media(reduced_motion=motion);page.locator('#reset').click();page.locator('#watch').click();page.locator('#play').click();page.wait_for_function('deepseek.activity==="idle"');check('Automatic round completes once '+motion,page.evaluate('deepseek.training.history.length===1'))
  check('No browser or mathematical rendering errors',not errors and page.locator('mjx-merror').count()==0)
  page.context.close();b.close()
 print('PASS',checks,'group-comparison checks')
finally:server.shutdown()
