"""Regression for hidden-stage visibility escape, collapsed layout and grouped advantages."""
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
  b=p.chromium.launch(channel='chrome');page=b.new_page(viewport={'width':1440,'height':1000},reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{server.server_port}/');page.wait_for_function('window.deepseek');page.evaluate('deepseek.playback.speed=80')
  def wait():page.wait_for_function('!deepseek.playback.animating')
  def next():page.locator('#next').click();wait()
  def parameter(id,v):page.locator('#'+id).evaluate('(e,v)=>e.value=v',v);page.locator('#'+id).dispatch_event('input');page.locator('#'+id).dispatch_event('change')
  def state():return page.evaluate('JSON.stringify({model:deepseek.training.snapshot(),round:deepseek.training.current,outcomes:deepseek.training.rounds.map(r=>r.outcomes),counts:[...document.querySelectorAll("#policy-bars .candidate")].map(e=>[e.dataset.sampleTotal,e.dataset.newSamples])})')
  def hidden_stage(label):
   check('Unrevealed stage is absent from layout and paint '+label,page.evaluate('''()=>{const u=document.getElementById('update-node');return u.hidden&&u.inert&&u.getAttribute('aria-hidden')==='true'&&u.getClientRects().length===0&&[...u.querySelectorAll('*')].every(e=>e.getClientRects().length===0)&&!document.querySelector('#connections [data-role="update"],#connections .feedback-path');}'''))
   check('Flow ends after Step 3 with only normal padding '+label,page.evaluate('''()=>{const f=document.getElementById('flow-space'),c=document.getElementById('comparison-node'),gap=(f.getBoundingClientRect().bottom-c.getBoundingClientRect().bottom)/deepseek.camera.scale;return gap>=0&&gap<=32&&Math.abs(document.getElementById('connections').viewBox.baseVal.height-f.offsetHeight)<2;}'''))
  for width,g in [(1440,4),(1440,32),(390,4),(390,32)]:
   page.set_viewport_size({'width':width,'height':1000});page.locator('#reset').click();parameter('group',4);page.locator('#train').click();page.wait_for_function('deepseek.activity==="idle"');parameter('group',g);page.locator('#watch').click()
   for _ in range(3):next()
   page.wait_for_function('document.querySelectorAll(".individual-equation mjx-container").length===deepseek.training.current.rewards.length');page.wait_for_timeout(100)
   check('Sign groups preserve every original response index '+str((width,g)),page.evaluate('''()=>{const r=deepseek.training.current,items=[...document.querySelectorAll('.individual-advantage')];return items.length===r.params.group&&items.every(e=>{const i=Number(e.dataset.sampleId)-1,a=r.stats.advantages[i],sign=a<-1e-12?'negative':a>1e-12?'positive':'neutral';return e.closest('[data-sign]').dataset.sign===sign&&Number(e.dataset.advantage)===a&&e.querySelector('.individual-equation').dataset.latex.includes('A_{'+(i+1)+'}');})&&[...document.querySelectorAll('.sign-advantages')].every(e=>[...e.children].every((c,i,arr)=>!i||Number(c.dataset.sampleId)>Number(arr[i-1].dataset.sampleId)));}'''))
   if width>1000:check('Negative and positive columns align beside learning plot '+str(g),page.evaluate('''()=>{const n=document.querySelector('[data-sign="negative"]')?.getBoundingClientRect(),p=document.querySelector('[data-sign="positive"]')?.getBoundingClientRect(),a=document.getElementById('advantage-equation').getBoundingClientRect(),s=document.getElementById('learning-signal').getBoundingClientRect();return (!n||!p||n.left<p.left&&Math.abs(n.top-p.top)<1)&&a.right<s.left;}'''))
   for replay in [False,True]:
    if replay:
     next();next();page.wait_for_function('deepseek.activity==="idle"');page.locator('#reset-round').click()
     for _ in range(3):next()
    saved=state();base=page.locator('#flow-space').evaluate('(e)=>e.offsetHeight')
    for repeat in range(3):
     page.locator('#explore-composition').click();parameter('hypothetical-size',16);parameter('hypothetical-correct',3);page.wait_for_timeout(80)
     check('Expanded explorer still hides Step 4 '+str((width,g,replay,repeat)),page.locator('#update-node').evaluate('(e)=>e.hidden&&e.getClientRects().length===0'))
     page.locator('#explore-composition').click();page.wait_for_timeout(100);hidden_stage(str((width,g,replay,repeat)))
     check('Collapse removes the complete explorer and preserves data '+str((width,g,replay,repeat)),page.locator('#composition-explorer').evaluate('(e)=>e.hidden&&e.getClientRects().length===0') and state()==saved and page.locator('#flow-space').evaluate('(e)=>e.offsetHeight')==base)
     check('Framing recalculated from collapsed bounds '+str((width,g,replay,repeat)),page.evaluate('Math.abs(deepseek.camera.plan.box.height-document.getElementById("comparison-node").offsetHeight)<2'))
    page.locator('#explore-composition').click();check('Slider values survive repeated collapse/reopen '+str((width,g,replay)),page.locator('#hypothetical-size').input_value()=='16' and page.locator('#hypothetical-correct').input_value()=='3');page.locator('#explore-composition').click()
   page.locator('#comparison-node').screenshot(path=f'/private/tmp/sign-grouped-comparison-{width}-{g}.png')
   check('Separate colored interpretation statements and white takeaway '+str((width,g)),page.locator('#group-insight').evaluate('''e=>{const ps=[...e.querySelectorAll('.interpretation-statement')];return ps.length>0&&ps.every(p=>getComputedStyle(p).fontWeight==='400'&&!p.textContent.includes(';'))&&e.querySelector('.interpretation-takeaway strong')?.textContent==='The same reward can produce different advantages depending on how the other responses in the group perform.';}'''))
   check('Concise periwinkle transition '+str((width,g)),page.locator('.policy-transition').inner_text()=='Next, we use these advantages to update the policy.' and page.locator('.policy-transition').evaluate('(e)=>parseFloat(getComputedStyle(e).fontSize)>=20'))
   next();check('Step 4 is revealed normally after collapse '+str((width,g)),page.locator('#update-node').is_visible())
   check('Shared borderless sample styling and preserved opacity convention '+str((width,g)),page.locator('#policy-bars .sample-indicator,#update-policy-bars .sample-indicator').evaluate_all('''es=>es.length>0&&es.every(e=>{const s=getComputedStyle(e);return s.outlineStyle==='none'&&s.borderTopWidth==='0px'&&s.boxShadow==='none'&&s.stroke==='none'&&Math.abs(Number(s.opacity)-(e.classList.contains('historical')?.45:1))<.001;})'''))
   check('Precise gradient explanation '+str((width,g)),'Gradient descent computes the gradient of the total loss with respect to each logit and updates the logits in the direction that minimizes the loss.' in page.locator('.update-operations').inner_text())
   check('Title hierarchy and natural wrapping '+str(width),page.evaluate('''()=>{const style=id=>getComputedStyle(document.getElementById(id)),demo=style('demo-title'),other=style('reasoning-title'),transition=style('transition-title'),paper=getComputedStyle(document.querySelector('header>h1')),ratio=parseFloat(paper.fontSize)/parseFloat(demo.fontSize);return demo.fontSize===other.fontSize&&demo.fontSize===transition.fontSize&&demo.fontWeight===transition.fontWeight&&demo.fontWeight===other.fontWeight&&ratio>=1.25&&ratio<=1.35&&document.documentElement.scrollWidth<=innerWidth;}'''))
  # Genuine identical-reward groups must be neutral in the calculation layout too.
  for truth in [False,True]:
   seed=page.evaluate('''async truth=>{const m=await import('./model.js');for(let seed=0;seed<10000;seed++)if(m.sample(m.softmax(m.INITIAL),4,seed).outcomes.every(j=>m.verify(m.CANDIDATES[j].text)===Number(truth)))return seed;}''',truth)
   page.locator('#reset').click();page.evaluate('(seed)=>deepseek.training.reset(seed)',seed);parameter('group',4);page.locator('#watch').click()
   for _ in range(3):next()
   check('Identical rewards only use labeled neutral section '+str(truth),page.locator('[data-sign="negative"],[data-sign="positive"]').count()==0 and page.locator('[data-sign="neutral"] .individual-advantage').count()==4 and page.locator('[data-sign="neutral"] h5').inner_text()=='Zero advantages' and page.locator('#group-insight .interpretation-statement.neutral').count()==1)
  check('No browser or MathJax errors',not errors and page.locator('mjx-merror').count()==0);page.context.close();b.close()
 print('PASS',checks,'collapse/sign-layout checks')
finally:server.shutdown()
