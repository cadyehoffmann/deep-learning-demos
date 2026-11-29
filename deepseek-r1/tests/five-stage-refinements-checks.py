"""Explorer persistence, dynamic interpretations, expanded loss explanations and return-only Stage 5."""
import functools,http.server,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];checks=0
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start()
def check(name,ok):
 global checks
 assert ok,name
 checks+=1;print('PASS',name,flush=True)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(channel='chrome');page=b.new_page(viewport={'width':1440,'height':1000},reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{server.server_port}/');page.wait_for_function('window.deepseek&&document.querySelectorAll("#update-node mjx-container").length>=5');page.evaluate('deepseek.playback.speed=40')
  def wait():page.wait_for_function('!deepseek.playback.animating')
  def next():page.locator('#next').click();wait()
  def state():return page.evaluate('JSON.stringify({training:deepseek.training.snapshot(),outcomes:deepseek.training.rounds.map(r=>r.outcomes),marks:[...document.querySelectorAll("#policy-bars .candidate")].map(e=>e.dataset.sampleTotal)})')
  def parameter(id,value):page.locator('#'+id).evaluate('(e,v)=>e.value=v',value);page.locator('#'+id).dispatch_event('input')
  check('Every binary composition produces natural strength-based interpretation',page.evaluate('''async()=>{const {statistics}=await import('./model.js'),{interpretGroup}=await import('./group-interpretation.js');for(let g=2;g<=32;g++)for(let n=0;n<=g;n++){const rewards=Array.from({length:g},(_,i)=>i<n?1:0),s=statistics(rewards),text=interpretGroup({rewards},s);if(text.includes(';')||!text.includes('The same reward can produce different advantages depending on how the other responses in the group perform.'))return false;if(s.std===0){if(!text.includes('no relative reward-based learning signal')||!text.includes('KL regularization may still affect the policy'))return false;}else if(n>g-n){if(!text.includes('strong negative advantage')||!text.includes('smaller positive advantage'))return false;}else if(n<g-n){if(!text.includes('strong positive advantage')||!text.includes('smaller negative advantage'))return false;}else if(!text.includes('positive and negative advantages have equal magnitudes'))return false;if(s.std>0&&!s.advantages.every(a=>text.includes((a<0?'−':'+')+Math.abs(a).toFixed(3))))return false;}return true;}'''))
  for width,height in [(1440,1000),(1366,768),(390,900)]:
   page.set_viewport_size({'width':width,'height':height});page.locator('#reset').click();page.locator('#watch').click()
   for _ in range(3):next()
   page.wait_for_function('document.querySelectorAll(".individual-equation mjx-container").length===deepseek.training.current.rewards.length')
   saved=state();page.locator('#explore-composition').click();check('Toggle opens with Hide label '+str(width),page.locator('#composition-explorer').is_visible() and page.locator('#explore-composition').inner_text()=='Hide group composition')
   parameter('hypothetical-size',16);parameter('hypothetical-correct',3)
   for _ in range(2):
    page.locator('#explore-composition').click();check('Toggle collapses and remains reachable '+str(width),page.locator('#composition-explorer').is_hidden() and page.locator('#explore-composition').inner_text()=='Explore group composition' and page.locator('#explore-composition').evaluate('(e)=>e.getBoundingClientRect().top>=document.querySelector(".walk-toolbar").getBoundingClientRect().bottom'))
    page.locator('#explore-composition').click();check('Reopening preserves both sliders '+str(width),page.locator('#hypothetical-size').input_value()=='16' and page.locator('#hypothetical-correct').input_value()=='3')
   check('Exploration uses the same strength interpretation '+str(width),'strong positive advantage' in page.locator('#hypothetical-interpretation').inner_text() and 'The same reward can produce different advantages' in page.locator('#hypothetical-interpretation').inner_text())
   check('Opening, editing and closing never changes training '+str(width),saved==state());page.locator('#explore-composition').click();next()
   check('Manual Step 4 holds without returning '+str(width),page.evaluate('deepseek.walkthroughStep===4&&deepseek.activity==="watch"&&deepseek.training.history.length===1') and page.locator('#walk-step').inner_text()=='Step 4/5' and page.locator('#next').inner_text()=='Next step →')
   paused=page.evaluate('({y:scrollY,scale:deepseek.camera.scale,progress:deepseek.playback.progress})');page.wait_for_timeout(200);check('Reading time on manual Step 4 is unlimited '+str(width),paused==page.evaluate('({y:scrollY,scale:deepseek.camera.scale,progress:deepseek.playback.progress})'))
   check('Entire update frame below sticky toolbar '+str(width),page.locator('#update-node').evaluate('(e)=>{const r=e.getBoundingClientRect(),b=document.querySelector(".walk-toolbar").getBoundingClientRect();return r.top>=b.bottom-1&&r.bottom<=innerHeight+1}'))
   for region,target in [('losses',0),('combined',None),('probabilities',-1)]:
    page.locator('#update-node').evaluate('(e,target)=>e.scrollTop=target===null?e.querySelector(".combined-update").offsetTop-50:target===-1?e.scrollHeight:target',target);page.locator('#update-node').screenshot(path=f'/private/tmp/five-stage-{region}-{width}.png')
   check('All implemented equations typeset '+str(width),page.locator('#update-pg-equation mjx-container,#update-kl-equation mjx-container,#update-combined-equation mjx-container,#update-logits-equation mjx-container,#update-softmax-equation mjx-container').count()==5)
   check('Selected coefficient is labeled and uses this round '+str(width),page.locator('.selected-kl>span').inner_text()=='Selected KL coefficient' and page.locator('#update-beta').get_attribute('data-math-fallback')=='β = '+str(page.evaluate('deepseek.training.current.params.beta')))
   saved=state();page.emulate_media(reduced_motion='no-preference');page.evaluate('deepseek.playback.speed=1');page.locator('#next').click();page.wait_for_function('deepseek.playback.progress>.25');page.evaluate('deepseek.playback.pause()')
   check('Step 5 has its own indicator and no new update '+str(width),page.locator('#walk-step').inner_text()=='Step 5/5' and page.locator('#walk-stages .active').inner_text()=='Sample from the updated policy' and saved==state())
   frozen=page.evaluate('({y:scrollY,scale:deepseek.camera.scale,p:deepseek.playback.progress})');page.wait_for_timeout(150);check('Return can pause with controls visible '+str(width),frozen==page.evaluate('({y:scrollY,scale:deepseek.camera.scale,p:deepseek.playback.progress})') and page.locator('.walk-toolbar').evaluate('(e)=>Math.abs(e.getBoundingClientRect().top)<1'))
   page.evaluate('deepseek.playback.speed=40');page.locator('#next').click();page.wait_for_function('deepseek.activity==="idle"');check('Return completes without sampling or optimizing '+str(width),saved==state() and page.evaluate('deepseek.training.rounds.length===1'))
   check('Return ends at main question and policy '+str(width),page.locator('.training-panel .question').evaluate('(e)=>{const r=e.getBoundingClientRect(),b=document.querySelector(".walk-toolbar").getBoundingClientRect();return r.top>=b.bottom&&r.bottom<innerHeight}'))
   page.locator('#play').click();page.wait_for_function('deepseek.activity==="idle"');check('Five-stage replay is read-only '+str(width),saved==state());page.emulate_media(reduced_motion='reduce')
  page.locator('#reset').click();parameter('beta',0);page.locator('#beta').dispatch_event('change');page.locator('#watch').click()
  for _ in range(4):next()
  check('Zero beta explicitly removes KL penalty',page.locator('#update-zero-kl').is_visible() and page.locator('#update-beta').get_attribute('data-math-fallback')=='β = 0')
  next();parameter('beta',5);page.locator('#beta').dispatch_event('change');page.locator('#reset-round').click()
  for _ in range(4):next()
  check('Replay retains stored beta despite changed current slider',page.locator('#update-beta').get_attribute('data-math-fallback')=='β = 0' and page.locator('#update-zero-kl').is_visible())
  page.locator('#reset').click();page.locator('#watch').click();page.locator('#play').click();page.wait_for_function('deepseek.walkthroughStep===4');check('Automatic Step 4 has thirty-second reading interval',page.evaluate('deepseek.playback.durations[5]===30000&&deepseek.playback.playing'));page.wait_for_function('deepseek.activity==="idle"')
  page.evaluate("document.getElementById('reasoning').scrollIntoView({behavior:'instant',block:'start'})");page.wait_for_timeout(100);check('Return toolbar does not overlay Demo 2',page.locator('.walk-toolbar').evaluate('(e)=>!e.classList.contains("returning-toolbar")'))
  check('No browser, MathJax or horizontal overflow errors',not errors and page.locator('mjx-merror').count()==0 and page.evaluate('document.documentElement.scrollWidth<=innerWidth'));page.context.close();b.close()
 print('PASS',checks,'five-stage refinement checks')
finally:server.shutdown()
