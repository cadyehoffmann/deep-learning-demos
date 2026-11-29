"""Sticky walkthrough controls and deliberate stage following, never batch scrolling."""
from playwright.sync_api import sync_playwright
import functools,http.server,threading
from pathlib import Path
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(Path(__file__).resolve().parents[1])))
threading.Thread(target=server.serve_forever,daemon=True).start()
checks=0
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome');page=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce');page.goto(f'http://127.0.0.1:{server.server_port}/');page.wait_for_function('window.deepseek');page.evaluate('deepseek.playback.speed=40')
 def check(name,ok):
  global checks
  assert ok,name
  checks+=1;print('PASS',name,flush=True)
 for width in [1440,390]:
  page.set_viewport_size({'width':width,'height':900});page.locator('#reset').click();page.locator('#train').click();scroll=page.evaluate('scrollY');page.wait_for_function('deepseek.activity==="idle"');check('Batch does not scroll '+str(width),abs(scroll-page.evaluate('scrollY'))<1)
  page.locator('#watch').click()
  for stage,target in enumerate(['sampling-heading','verifier','comparison-node','update-node'],1):
   if stage==4:page.evaluate('deepseek.playback.speed=4')
   page.locator('#next').click();page.wait_for_timeout(150)
   check(f'Accessible toolbar and clear stage {stage} at {width}',page.evaluate('''id=>{const bar=document.querySelector('#round-view .walk-toolbar').getBoundingClientRect(),stage=document.getElementById(id).getBoundingClientRect();return bar.top>=-1&&bar.bottom<innerHeight&&stage.top>=bar.bottom-1&&stage.top<innerHeight}''',target))
   if stage==3:page.screenshot(path=f'/private/tmp/deepseek-sticky-{width}.png')
  page.locator('#reasoning').scroll_into_view_if_needed();check('Toolbar stops outside walkthrough '+str(width),page.locator('#round-view .walk-toolbar').evaluate('(e)=>e.getBoundingClientRect().bottom<=0'))
 b.close()
server.shutdown()
print('PASS',checks,'stage-follow checks')
