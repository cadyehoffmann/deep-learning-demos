"""Dynamic mean-line text clearance and focused large-group responsive walkthrough audit."""
import functools,http.server,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start();checks=0

def check(name,ok):
 global checks
 assert ok,name
 checks+=1;print('PASS',name,flush=True)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(channel='chrome');page=b.new_page(reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{server.server_port}/tests/');page.wait_for_function('window.testResults');check('Numerical and training engine suite',page.evaluate('testResults.every(t=>t.pass)'));print('NUMERICAL',page.evaluate('testResults.length'),flush=True);page.goto(f'http://127.0.0.1:{server.server_port}/');page.wait_for_function('window.deepseek');page.evaluate('deepseek.playback.speed=100')
  def step():
   page.locator('#next').click();page.wait_for_function('!deepseek.playback.animating')
  # Physical screen / zoom pairs: equivalent CSS viewport and device-pixel scaling.
  for physical_w,physical_h,zoom in [(1920,1080,1),(1440,900,1),(1366,768,1.25),(1280,720,1.5),(768,1024,1),(390,844,1)]:
   width,height=round(physical_w/zoom),round(physical_h/zoom);session=page.context.new_cdp_session(page);session.send('Emulation.setDeviceMetricsOverride',{'width':width,'height':height,'deviceScaleFactor':zoom,'mobile':False});session.detach()
   for g in [4,8,16,24,32]:
    label=str((physical_w,physical_h,zoom,g));page.locator('#reset').click();page.locator('#group').evaluate('(e,g)=>e.value=g',g);page.locator('#group').dispatch_event('change');page.locator('#train').click();page.wait_for_function('deepseek.activity==="idle"&&deepseek.training.history.length===25');page.locator('#watch').click()
    for _ in range(3):step()
    check('No horizontal page overflow '+label,page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
    check('G cards and dots '+label,page.locator('#responses .response-row').count()==g and page.locator('#reward-distribution circle').count()==g)
    check('Comparison content not clipped '+label,page.locator('#comparison-node').evaluate('e=>e.scrollHeight<=e.clientHeight+3'))
    check('Mean line avoids every text label '+label,page.locator('#reward-distribution svg').evaluate('''e=>[...e.querySelectorAll('.mean-marker')].every(l=>{const x=Number(l.getAttribute('x1')),a=Number(l.getAttribute('y1')),b=Number(l.getAttribute('y2'));return [...e.querySelectorAll('text')].every(t=>{const r=t.getBBox();return x<r.x-1||x>r.x+r.width+1||b<r.y||a>r.y+r.height})})'''))
    if physical_w==1440 and g==4:
     page.locator('#explore-composition').click()
     check('All binary compositions G 2–32 clear text and end at arrow junction',page.evaluate('''()=>{const g=document.getElementById('hypothetical-size'),c=document.getElementById('hypothetical-correct');for(let n=2;n<=32;n++)for(let k=0;k<=n;k++){g.value=n;g.dispatchEvent(new Event('input'));c.value=k;c.dispatchEvent(new Event('input'));const svg=document.getElementById('hypothetical-distribution'),lines=[...svg.querySelectorAll('.mean-marker')],arrows=[...svg.querySelectorAll('.deviation-arrow')],end=Number(lines.at(-1).getAttribute('y2'));if(svg.querySelectorAll('circle').length!==n||arrows.some(a=>Number(a.getAttribute('y1'))!==end))return false;for(const l of lines){const x=Number(l.getAttribute('x1')),a=Number(l.getAttribute('y1')),b=Number(l.getAttribute('y2'));for(const t of svg.querySelectorAll('text')){const r=t.getBBox();if(x>=r.x-1&&x<=r.x+r.width+1&&b>=r.y&&a<=r.y+r.height)return false;}}}return true;}'''));page.locator('#explore-composition').click()
    step();check('Complete Step 4 content stays in layout '+label,page.locator('#update-node').evaluate('e=>e.scrollHeight<=e.clientHeight+3'))
    check('Every cumulative mark represents one genuine sample '+label,page.evaluate('''g=>['#policy-bars','#update-policy-bars'].every(s=>{const es=[...document.querySelectorAll(s+' .sample-indicator,'+s+' .sample-history')];return es.reduce((n,e)=>n+Number(e.dataset.samples),0)===26*g&&es.filter(e=>e.classList.contains('sample-indicator')).every(e=>e.dataset.samples==='1')&&[...document.querySelectorAll(s+' .sample-count')].every(e=>e.textContent.includes('total'))})''',g))
    check('No overflow after policy reveal '+label,page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
    if physical_w>=1440 and zoom==1:check('All four policy categories framed '+label,page.locator('#update-policy-bars .candidate').evaluate_all('es=>es.every(e=>{const r=e.getBoundingClientRect();return r.bottom<=innerHeight&&r.top>=document.querySelector(".walk-toolbar").getBoundingClientRect().bottom})'))
    before=page.evaluate('JSON.stringify(deepseek.training.snapshot())');page.locator('#previous').click();page.wait_for_function('!deepseek.playback.animating');step();check('Review does not change samples or policy '+label,before==page.evaluate('JSON.stringify(deepseek.training.snapshot())'));step()
  check('No browser errors',not errors);b.close()
 print('PASS',checks,'mean/responsive checks')
finally:server.shutdown()
