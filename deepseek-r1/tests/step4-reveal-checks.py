"""Actual-clock progressive Step 4 reveals, stable geometry and snapshot-only review."""
import functools,http.server,threading,json
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];checks=0
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=s.serve_forever,daemon=True).start()
def check(name,ok):
 global checks
 assert ok,name
 checks+=1;print('PASS',name,flush=True)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(channel='chrome');ctx=b.new_context(viewport={'width':1440,'height':1000},record_video_dir='/private/tmp/step4-reveal-video');page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{s.server_port}/');page.wait_for_function('window.deepseek')
  def wait():page.wait_for_function('!deepseek.playback.animating')
  def step():page.locator('#next').click();wait()
  def saved():return page.evaluate('JSON.stringify({snapshot:deepseek.training.snapshot(),outcomes:deepseek.training.current.outcomes,stats:deepseek.training.current.stats})')
  def pause_at(t):
   if not page.evaluate('deepseek.playback.animating'):page.locator('#play').click()
   page.wait_for_function('''t=>{const p=deepseek.playback,d=p.duration(),v=Math.max(0,(p.progress*d-1750)/(d-1750));if(v>=t){p.pause();return true;}return false;}''',arg=t)
  def shown():return page.evaluate('''()=>{const selectors=['.policy-gradient-component','.kl-component','.combined-update','.update-operations>section:first-child','.update-operations>section:last-child','#update-visualization-title','#update-policy-bars','#update-policy-bars .after-probability','#feedback'];return selectors.map(s=>{let e=document.querySelector('#update-node '+s);while(e&&e.id!=='update-node'){const c=getComputedStyle(e);if(c.visibility==='hidden'||Number(c.opacity)===0)return false;e=e.parentElement;}return true;});}''')
  def geometry():return page.locator('#update-node').evaluate('(e)=>({height:e.offsetHeight,scrollHeight:e.scrollHeight,parts:[...e.querySelectorAll(".policy-gradient-component,.kl-component,.combined-update,.update-operations>section,#update-policy-bars")].map(x=>[x.offsetTop,x.offsetHeight])})')
  for width,g,beta in [(1440,4,.04),(390,14,0)]:
   page.set_viewport_size({'width':width,'height':1000});page.locator('#reset').click()
   for name,value in [('group',g),('beta',beta)]:page.locator('#'+name).evaluate('(e,v)=>e.value=v',value);page.locator('#'+name).dispatch_event('change')
   page.evaluate('deepseek.playback.speed=30');page.locator('#watch').click()
   for _ in range(3):step()
   page.evaluate('deepseek.playback.speed=1');page.locator('#next').click();page.evaluate('deepseek.playback.pause()');snapshot=saved();check('No premature Step 4 components '+str(width),shown()==[False]*9)
   expected=[(.11,1),(.25,2),(.39,3),(.53,4),(.67,5),(.73,6),(.83,7),(.90,8),(1,9)];layout=None
   for t,count in expected:
    pause_at(t);flags=shown();check('Progressive order '+str((width,t)),flags==[i<count for i in range(9)]);check('Reveals leave training state unchanged '+str((width,t)),saved()==snapshot)
    if layout is None:layout=geometry()
    check('Reveal components keep stable positions '+str((width,t)),geometry()['parts']==layout['parts'])
    if t==.25:
     frozen=page.locator('#update-node').get_attribute('style');progress=page.evaluate('deepseek.playback.progress');page.wait_for_timeout(120);check('Pause freezes reveals',frozen==page.locator('#update-node').get_attribute('style') and page.evaluate('deepseek.playback.progress')==progress)
    if t==.83:
     check('Previous probabilities precede updated bars',page.evaluate('''()=>deepseek.training.current.beforeMetrics.p.every((p,j)=>Math.abs(parseFloat(document.getElementById('update-fill-'+j).style.width)-100*p)<.051&&document.getElementById('fill-'+j).style.width===document.getElementById('update-fill-'+j).style.width)'''))
    if t==.90:
     check('Whales and both displays share actual snapshot transition',page.evaluate('''()=>{const r=deepseek.training.current,p=deepseek.playback,d=p.duration(),v=Math.max(0,(p.progress*d-1750)/(d-1750)),q=Math.max(0,Math.min(1,(v-.84)/.12)),blend=q*q*(3-2*q);return r.beforeMetrics.p.every((x,j)=>Math.abs(parseFloat(document.getElementById('update-fill-'+j).style.width)-100*(x+(r.afterMetrics.p[j]-x)*blend))<.051&&document.getElementById('fill-'+j).style.width===document.getElementById('update-fill-'+j).style.width&&Math.abs(parseFloat(document.getElementById('update-before-fill-'+j).style.width)-100*x)<.051)}'''))
    page.locator('#update-node').screenshot(path=f'/private/tmp/step4-reveal-{width}-{t}.png')
   check('Inspection pause remains in Step 4',page.evaluate('deepseek.walkthroughStep===4&&deepseek.activity==="watch"&&!deepseek.playback.playing'))
   check('Histories show the same actual group exactly once',page.evaluate('''()=>{const r=deepseek.training.current;return document.querySelectorAll('#update-policy-bars .sample-indicator').length===r.params.group&&document.querySelectorAll('#policy-bars .sample-indicator').length===r.params.group&&deepseek.training.history.length===1;}'''))
   check('Dynamic beta and learning rate preserved',page.locator('#update-beta').get_attribute('data-math-fallback')=='β = '+str(beta) and '0.3' in page.locator('#update-learning-rate').inner_text())
   page.evaluate('deepseek.playback.speed=40');step();page.locator('#previous').click();wait();check('Backward review restores complete update',shown()==[True]*9 and saved()==snapshot);page.locator('#previous').click();wait();check('Earlier stage hides whole update',page.locator('#update-node').is_hidden());step();check('Forward review does not train again',saved()==snapshot)
   page.locator('#reset-round').click();check('Replay resets reveal state',shown()==[False]*9);page.locator('#play').click();page.wait_for_function('deepseek.activity==="idle"');check('Automatic replay finishes all five stages once',shown()==[True]*9 and saved()==snapshot);check('Return loop retains snapshots',saved()==snapshot)
  check('No browser or mathematical-rendering errors',not errors and page.locator('mjx-merror').count()==0);print('VIDEO',page.video.path(),flush=True);ctx.close();b.close()
 print('PASS',checks,'Step 4 progressive reveal checks')
finally:s.shutdown()
