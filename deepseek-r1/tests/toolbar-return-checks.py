"""Toolbar stays within the walkthrough before/after return, replay and successive rounds."""
import functools,http.server,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=s.serve_forever,daemon=True).start();checks=0
def check(name,ok):
 global checks
 assert ok,name
 checks+=1;print('PASS',name,flush=True)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(channel='chrome');ctx=b.new_context(record_video_dir='/private/tmp/toolbar-return-video');page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{s.server_port}');page.wait_for_function('window.deepseek')
  page.evaluate('''()=>{window.toolbarViolations=[];function f(){const t=document.querySelector('.walk-toolbar'),w=document.getElementById('round-view'),p=document.querySelector('.training-panel'),a=t.getBoundingClientRect(),b=w.getBoundingClientRect(),c=p.getBoundingClientRect();if(!w.hidden){if(getComputedStyle(t).position!=='sticky'||t.parentElement!==w)toolbarViolations.push('boundary');if(a.top<innerHeight&&a.bottom>0&&c.top<innerHeight&&c.bottom>0&&a.top<c.bottom-1&&a.bottom>c.top+1)toolbarViolations.push('overlap');}requestAnimationFrame(f);}requestAnimationFrame(f);}''')
  def wait():page.wait_for_function('!deepseek.playback.animating')
  def snapshot():return page.evaluate('JSON.stringify(deepseek.training.snapshot())')
  def finish(mode):
   if mode=='auto':page.locator('#play').click();page.wait_for_function('deepseek.activity==="idle"')
   else:
    for _ in range(5):page.locator('#next').click();wait()
  def framing(label):
   box=page.evaluate('''()=>{const t=document.querySelector('.walk-toolbar').getBoundingClientRect(),q=document.getElementById('question-node').getBoundingClientRect(),p=document.querySelector('.training-panel').getBoundingClientRect();return {toolbar:t.top,toolbarBottom:t.bottom,question:q.top,questionBottom:q.bottom,policy:p.bottom,minimum:document.getElementById('flow-viewport').style.minHeight};}''')
   check('Return frames toolbar '+label,0<=box['toolbar']<=16)
   check('Question follows toolbar without excessive gap '+label,box['toolbarBottom']<=box['question']<=box['toolbarBottom']+220)
   check('Main policy remains above viewport '+label,box['policy']<=0)
   check('Return releases temporary height '+label,box['minimum']=='')
  for width,height,g in [(1440,900,4),(390,844,14)]:
   page.set_viewport_size({'width':width,'height':height});page.locator('#reset').click();page.locator('#group').evaluate('(e,g)=>e.value=g',g);page.locator('#group').dispatch_event('change');page.evaluate('deepseek.playback.speed=18');page.locator('#watch').click()
   for round,mode in enumerate(['auto','manual','auto'],1):
    finish(mode);label=f'{width} round {round} {mode}';framing(label);saved=snapshot();check('Completed exactly once '+label,page.evaluate('deepseek.training.history.length')==round)
    # Native page scrolling toward the policy must carry the toolbar below it.
    page.locator('.training-panel').evaluate('e=>window.scrollTo({top:scrollY+e.getBoundingClientRect().top,behavior:"instant"})');page.wait_for_timeout(100)
    check('Toolbar leaves policy view '+label,page.evaluate('document.querySelector(".walk-toolbar").getBoundingClientRect().top>=document.querySelector(".training-panel").getBoundingClientRect().bottom-1'))
    page.mouse.wheel(0,-150);page.wait_for_timeout(100);check('No overlap in intermediate frames '+label,page.evaluate('toolbarViolations.length===0'))
    if round<3:
     page.locator('#next').click();check('Next Round is paused and state-preserving '+label,snapshot()==saved and page.evaluate('deepseek.walkthroughStep===0&&!deepseek.playback.animating'))
   # Reset round and replay use the existing recorded round, not another update.
   saved=snapshot();page.locator('#reset-round').click();check('Reset returns to bounded initial toolbar '+str(width),page.evaluate('deepseek.walkthroughStep===0&&document.querySelector(".walk-toolbar").parentElement.id==="round-view"'));finish('auto');framing('reset '+str(width));check('Reset replay preserves training '+str(width),snapshot()==saved)
   page.locator('#play').click();page.wait_for_function('deepseek.activity==="idle"');framing('replay '+str(width));check('Replay preserves training '+str(width),snapshot()==saved);page.screenshot(path=f'/private/tmp/toolbar-return-{width}.png')
  check('No browser errors',not errors);check('No toolbar boundary or overlap violations',page.evaluate('toolbarViolations.length===0'));print('VIDEO',page.video.path(),flush=True);ctx.close();b.close()
 print('PASS',checks,'toolbar return checks')
finally:s.shutdown()
