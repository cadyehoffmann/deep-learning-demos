"""Overview navigation and unchanged derived walkthrough framing with added page content."""
import functools,http.server,threading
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
  b=p.chromium.launch(channel='chrome');page=b.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{s.server_port}/');page.wait_for_function('window.deepseek')
  check('Overview precedes Demo 1 after paper header',page.locator('#collection-overview').evaluate('(e)=>e.parentElement.tagName==="MAIN"&&e.previousElementSibling===null&&e.nextElementSibling.id==="relative"'))
  check('Requested transition text retained without cards or link',page.locator('.lesson-transition p').count()==2 and page.locator('.lesson-transition .lesson-comparison,.lesson-transition a').count()==0 and page.locator('.lesson-transition p').last.inner_text()=="In Demo 2, we move from four trainable logits to a small transformer with 102,912 trainable parameters to explore how different training objectives shape learned behavior.")
  for width in [1440,1024,390,320]:
   page.set_viewport_size({'width':width,'height':1000});page.locator('#collection-overview').scroll_into_view_if_needed();geometry=page.locator('.overview-card').evaluate_all('(es)=>es.map(e=>{const r=e.getBoundingClientRect(),b=e.querySelector("a").getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height,bottom:b.bottom,buttonHeight:b.height,bg:getComputedStyle(e.querySelector("a")).backgroundColor}})')
   check('Equal card size and equal button emphasis '+str(width),abs(geometry[0]['w']-geometry[1]['w'])<1 and abs(geometry[0]['h']-geometry[1]['h'])<1 and geometry[0]['bg']==geometry[1]['bg'] and geometry[0]['buttonHeight']==geometry[1]['buttonHeight'])
   check('Responsive card arrangement '+str(width),abs(geometry[0]['y']-geometry[1]['y'])<1 if width>700 else geometry[1]['y']>=geometry[0]['y']+geometry[0]['h'])
   check('No page overflow '+str(width),page.evaluate('document.documentElement.scrollWidth<=innerWidth'));page.screenshot(path=f'/private/tmp/deepseek-overview-{width}.png')
   for target in ['demo-title','reasoning-title']:
    page.locator('#collection-overview').scroll_into_view_if_needed();saved=page.evaluate('JSON.stringify(deepseek.training.snapshot())');page.locator('.overview-link[href="#'+target+'"]').click();page.wait_for_function('id=>{const r=document.getElementById(id).getBoundingClientRect();return r.top>=0&&r.top<25}',arg=target);check('Smooth heading navigation and focus '+str((width,target)),page.evaluate('(id)=>document.activeElement.id===id',target) and saved==page.evaluate('JSON.stringify(deepseek.training.snapshot())'))
  page.set_viewport_size({'width':1440,'height':1000});page.locator('.overview-link[href="#demo-title"]').click();page.locator('#watch').click();check('Transition and Demo 2 still removed from active layout',page.locator('.lesson-transition').evaluate('(e)=>e.hidden&&e.getClientRects().length===0') and page.locator('#reasoning').evaluate('(e)=>e.hidden&&e.getClientRects().length===0'));check('Overview preserves its layout above walkthrough',page.locator('#collection-overview').evaluate('(e)=>e.getBoundingClientRect().height>0'));check('Hidden Demo 2 cannot be navigated to mid-round',page.locator('.overview-link[href="#reasoning-title"]').get_attribute('aria-disabled')=='true')
  page.evaluate('''()=>{window.overviewAudit=[];function f(){if(deepseek.activity==='watch'){const bar=document.querySelector('.walk-toolbar').getBoundingClientRect(),flow=document.getElementById('flow-space');overviewAudit.push({stage:deepseek.walkthroughStep,hidden:document.querySelector('.lesson-transition').hidden&&document.getElementById('reasoning').hidden,overlap:document.elementsFromPoint(innerWidth/2,Math.max(0,bar.bottom-2)).some(e=>e===flow||flow.contains(e))});}requestAnimationFrame(f);}requestAnimationFrame(f);}''')
  page.evaluate('deepseek.playback.speed=6');page.locator('#play').click();page.wait_for_function('deepseek.activity==="idle"');check('All five stages retain camera isolation',page.evaluate('overviewAudit.length>30&&overviewAudit.every(f=>f.hidden&&!f.overlap)&&[1,2,3,4,5].every(n=>overviewAudit.some(f=>f.stage===n))'));check('Round applies one update',page.evaluate('deepseek.training.history.length===1&&deepseek.training.rounds.length===1'))
  check('Transition and navigation restore on completion',page.locator('.lesson-transition').is_visible() and page.locator('#reasoning').is_visible() and page.locator('.overview-link[href="#reasoning-title"]').get_attribute('aria-disabled')=='false');page.locator('#reset-round').click();check('Replay hides the transition again',page.locator('.lesson-transition').is_hidden());page.locator('#reset').click();check('Exit restores transition and Demo 2',page.locator('.lesson-transition').is_visible() and page.locator('#reasoning').is_visible())
  page.emulate_media(reduced_motion='reduce');page.locator('.overview-link[href="#reasoning-title"]').click();check('Reduced motion navigates directly to focused heading',page.evaluate('document.activeElement.id==="reasoning-title"&&document.getElementById("reasoning-title").getBoundingClientRect().top<25'))
  check('No browser errors',not errors);b.close()
 print('PASS',checks,'overview navigation checks')
finally:s.shutdown()
