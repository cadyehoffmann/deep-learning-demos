"""Capture actual camera frames and enforce stationary sampling and clipped canvas."""
import functools,http.server,threading,json
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];checks=0
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start()
def check(name,v):
 global checks
 assert v,name
 checks+=1;print('PASS',name,flush=True)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(channel='chrome');ctx=b.new_context(viewport={'width':1440,'height':1000},record_video_dir='/private/tmp/camera-boundary-video',record_video_size={'width':1440,'height':1000});page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{server.server_port}/');page.wait_for_function('window.deepseek')
  page.evaluate('''()=>{window.audit={frames:0,leaks:[],stationary:[],phases:{}};function frame(){if(deepseek.activity==='watch'){const {camera,playback}=deepseek,step=deepseek.walkthroughStep,flow=document.getElementById('flow-space'),view=document.getElementById('flow-viewport'),r=view.getBoundingClientRect(),bar=document.querySelector('.walk-toolbar').getBoundingClientRect(),story=document.getElementById('stage-story').getBoundingClientRect(),boundary=Math.max(r.top,bar.bottom,story.bottom),a=audit;a.frames++;for(const y of [bar.top+bar.height/2,bar.bottom-2,story.top+story.height/2])if(y>=0&&y<innerHeight)for(const x of [innerWidth*.3,innerWidth*.5,innerWidth*.7])if(document.elementsFromPoint(x,y).some(e=>e===flow||flow.contains(e)))a.leaks.push({step,p:playback.progress,x,y,boundary});if(step<=2&&camera.stationary&&(camera.scale!==1||camera.offset!==0))a.stationary.push({step,scale:camera.scale,offset:camera.offset});for(const e of document.querySelectorAll('.under-visual,.lesson-transition,#reasoning,footer'))if(!e.hidden||e.getClientRects().length)a.leaks.push({step,article:e.id||e.className});a.phases[step]=(a.phases[step]||0)+1;}requestAnimationFrame(frame);}requestAnimationFrame(frame);}''')
  def wait():page.wait_for_function('!deepseek.playback.animating')
  def step(n,button='next'):
   page.locator('#'+button).click();wait();check('Selected stage '+str(n),page.evaluate('deepseek.walkthroughStep')==n)
  def saved():return page.evaluate('JSON.stringify({snapshot:deepseek.training.snapshot(),outcomes:deepseek.training.current.outcomes,stats:deepseek.training.current.stats})')
  def capture(label):page.screenshot(path='/private/tmp/camera-'+label+'.png')
  for width,g in [(1440,4),(1024,14),(390,32)]:
   page.set_viewport_size({'width':width,'height':1000 if width>400 else 900});page.locator('#reset').click();page.locator('#group').evaluate('(e,v)=>e.value=v',g);page.locator('#group').dispatch_event('change');page.evaluate('deepseek.playback.speed=4');page.locator('#watch').click();capture(f'entry-{width}')
   step(1) # Entry now intentionally focuses the toolbar once.
   before=page.evaluate('({scale:deepseek.camera.scale,offset:deepseek.camera.offset,y:scrollY,top:document.getElementById("question-node").getBoundingClientRect().top})')
   step(2);after=page.evaluate('({scale:deepseek.camera.scale,offset:deepseek.camera.offset,y:scrollY,top:document.getElementById("question-node").getBoundingClientRect().top})');check('Step 2 retains the focused sampling view '+str(width),before==after)
   page.locator('#next').click()
   for threshold in [.025,.065,.1,.14]:
    page.wait_for_function('(t)=>deepseek.playback.progress>=t',arg=threshold);capture(f'step3-{width}-{threshold}')
   page.evaluate('deepseek.playback.pause()');page.wait_for_timeout(140);page.evaluate('deepseek.playback.resume()');wait();check('Pause and resume settle Step 3',page.evaluate('deepseek.walkthroughStep===3'))
   for _ in range(2):page.locator('#explore-composition').click();page.wait_for_timeout(350);capture(f'exploration-{width}-{_}');page.locator('#explore-composition').click();page.wait_for_timeout(350)
   page.locator('#next').click()
   for threshold in [.025,.075,.15,.23]:
    page.wait_for_function('(t)=>deepseek.playback.progress>=t',arg=threshold);capture(f'step4-{width}-{threshold}')
   wait();original=saved();capture(f'step4-settled-{width}')
   for n in [3,2,1]:step(n,'previous')
   check('Backward review is read-only '+str(width),saved()==original);check('Previous disabled at first stage',page.locator('#previous').is_disabled())
   for n in [2,3,4,3,4,5]:step(n,'previous' if n==3 and page.evaluate('deepseek.walkthroughStep')==4 else 'next')
   check('Round and samples counted exactly once',saved()==original and page.evaluate('deepseek.training.history.length===1'))
   # Automatic replay must lock both manual buttons (including synthetic/keyboard activation).
   page.locator('#reset-round').click();page.locator('#play').click();page.wait_for_function('deepseek.playback.playing&&deepseek.walkthroughStep===2')
   check('Automatic playback disables both manual controls',page.locator('#previous').is_disabled() and page.locator('#next').is_disabled());cursor=page.evaluate('deepseek.training.cursor.stage');page.locator('#previous').evaluate('(e)=>e.click()');page.locator('#next').evaluate('(e)=>e.click()');check('Disabled controls do not navigate',page.evaluate('deepseek.training.cursor.stage')==cursor)
   page.locator('#play').click();check('Pause restores stage-appropriate controls',not page.locator('#previous').is_disabled() and not page.locator('#next').is_disabled());page.locator('#play').click();page.wait_for_function('deepseek.walkthroughStep===4&&!deepseek.playback.animating');capture(f'auto-policy-hold-{width}');check('Policy update remains available for examination',page.evaluate('!deepseek.playback.playing&&deepseek.activity==="watch"'));page.locator('#next').click();page.wait_for_function('deepseek.walkthroughStep===5&&deepseek.playback.progress>.2');capture(f'return-{width}');wait();check('Automatic replay is read-only',saved()==original)
   page.locator('#reset').click();check('Exit restores page',page.locator('#reasoning').is_visible())
  audit=page.evaluate('audit');Path('/private/tmp/camera-boundary-frames.json').write_text(json.dumps(audit,indent=2));check('No canvas or article leaked across intermediate frames',audit['frames']>100 and not audit['leaks']);check('No sampling-stage transforms',not audit['stationary']);check('All five stages captured',all(str(n) in audit['phases'] for n in range(1,6)))
  check('No browser errors',not errors);video=page.video.path();ctx.close();b.close();print('VIDEO',video,flush=True)
 print('PASS',checks,'camera boundary checks')
finally:server.shutdown()
