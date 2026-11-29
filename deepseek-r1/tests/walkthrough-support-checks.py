"""Supporting article content is removed from layout for the entire active walkthrough."""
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
  b=p.chromium.launch(channel='chrome');page=b.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{server.server_port}/');page.wait_for_function('window.deepseek')
  page.evaluate('''()=>{window.supportAudit={frames:0,violations:[],stages:[],transitions:0};function frame(){const a=supportAudit;if(deepseek.activity==='watch'&&!document.getElementById('round-view').hidden){a.frames++;if(!a.stages.includes(deepseek.walkthroughStep))a.stages.push(deepseek.walkthroughStep);if(deepseek.playback.animating&&deepseek.playback.progress>0&&deepseek.playback.progress<.2)a.transitions++;for(const e of document.querySelectorAll('#relative>.under-visual,#relative>.experiment'))if(!e.hidden||!e.inert||e.getClientRects().length||[...e.querySelectorAll('*')].some(c=>c.getClientRects().length))a.violations.push({stage:deepseek.walkthroughStep,p:deepseek.playback.progress,name:e.className});}requestAnimationFrame(frame);}requestAnimationFrame(frame);}''')
  def wait():page.wait_for_function('!deepseek.playback.animating')
  def hidden(label):check('Support blocks and all descendants have no layout '+label,page.evaluate('''()=>{const es=[...document.querySelectorAll('#relative>.under-visual,#relative>.experiment')];return es.length===2&&es.every(e=>e.hidden&&e.inert&&e.getClientRects().length===0&&[...e.querySelectorAll('*')].every(c=>c.getClientRects().length===0))&&document.getElementById('math-details').disabled&&!document.getElementById('technical').open;}'''))
  def restored(label):check('Notice, button, exercise and spacing restore '+label,page.evaluate('''()=>[...document.querySelectorAll('#relative>.under-visual,#relative>.experiment')].every(e=>!e.hidden&&!e.inert&&e.getBoundingClientRect().height>0)&&!document.getElementById('math-details').disabled'''))
  def state():return page.evaluate('JSON.stringify(deepseek.training.snapshot())')
  def parameter(id,v):page.locator('#'+id).evaluate('(e,v)=>e.value=v',v);page.locator('#'+id).dispatch_event('input');page.locator('#'+id).dispatch_event('change')
  def explore(label):
   before=state()
   for i in range(3):
    page.locator('#explore-composition').click();hidden('explorer open '+label+'/'+str(i));parameter('hypothetical-size',16);parameter('hypothetical-correct',3);page.locator('#explore-composition').click();hidden('explorer closed '+label+'/'+str(i))
   check('Exploration leaves training unchanged '+label,state()==before)
  restored('initial state')
  for width,g,automatic in [(1440,4,False),(390,32,False),(1440,14,True),(390,4,True)]:
   label=str((width,g,automatic));page.set_viewport_size({'width':width,'height':1000 if width>400 else 900});page.locator('#reset').click();parameter('group',g);page.evaluate('deepseek.playback.speed=8');page.locator('#watch').click();hidden('Ready '+label)
   # Programmatic activation must also respect the button's disabled state.
   page.locator('#math-details').evaluate('(e)=>e.click()');check('Hidden math button cannot open popup '+label,page.locator('#technical').evaluate('(e)=>!e.open'))
   if automatic:
    page.locator('#play').click();page.wait_for_function('''()=>{if(deepseek.walkthroughStep===3&&deepseek.playback.progress>.87){deepseek.playback.pause();return true;}return false;}''');hidden('paused automatic Step 3 '+label);explore(label);page.screenshot(path=f'/private/tmp/watch-support-step3-{width}-{g}-auto.png');page.locator('#play').click()
    page.wait_for_function('''()=>{if(deepseek.walkthroughStep===5&&deepseek.playback.progress>.2){deepseek.playback.pause();return true;}return false;}''');hidden('paused return '+label);page.locator('#play').click();page.wait_for_function('deepseek.activity==="idle"')
   else:
    for stage in range(1,6):
     page.locator('#next').click()
     if stage in [3,5]:
      page.wait_for_function('deepseek.playback.progress>.1');page.evaluate('deepseek.playback.pause()');hidden('paused transition '+str(stage)+' '+label);page.locator('#play').click();page.evaluate('deepseek.playback.pause()')
      # Finish the same computation/animation manually without advancing its stage.
      page.evaluate('deepseek.playback.resume()')
     wait();hidden('manual stage '+str(stage)+' '+label) if stage<5 else restored('manual completion '+label)
     if stage==3:explore(label);page.screenshot(path=f'/private/tmp/watch-support-step3-{width}-{g}-manual.png')
   restored('completed '+label);check('Exactly one genuine update '+label,page.evaluate('deepseek.training.history.length===1&&deepseek.training.rounds.length===1'))
   before=state();page.locator('#math-details').click();check('Math Details remains usable after completion '+label,page.locator('#technical').evaluate('(e)=>e.matches(":modal")') and state()==before);page.keyboard.press('Escape')
   page.locator('#reset-round').click();hidden('replay Ready '+label)
   for _ in range(3):page.locator('#next').click();wait()
   hidden('replay Step 3 '+label);explore('replay '+label);check('Replay remains read-only '+label,state()==before)
   page.locator('#reset').click();restored('full reset exits '+label);check('Exit closes walkthrough '+label,page.locator('#round-view').is_hidden())
  # Replay via the combined Play/Replay button also hides the support blocks again.
  page.set_viewport_size({'width':1440,'height':1000});page.evaluate('deepseek.playback.speed=40');page.locator('#watch').click();page.locator('#play').click();page.wait_for_function('deepseek.activity==="idle"');restored('before automatic replay');saved=state();page.locator('#play').click();hidden('automatic replay entry');page.wait_for_function('deepseek.activity==="idle"');restored('after automatic replay');check('Automatic replay does not retrain',saved==state())
  audit=page.evaluate('supportAudit');check('No leaked support content on any watched animation frame',audit['frames']>100 and audit['transitions']>0 and not audit['violations'] and all(s in audit['stages'] for s in range(6)));print('Audited',audit['frames'],'active frames and',audit['transitions'],'transition frames',flush=True)
  check('No browser or MathJax errors',not errors and page.locator('mjx-merror').count()==0);page.context.close();b.close()
 print('PASS',checks,'walkthrough support-visibility checks')
finally:server.shutdown()
