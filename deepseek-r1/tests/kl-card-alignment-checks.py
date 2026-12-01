"""All KL quantities remain left-aligned across card widths, resizing and sparse selections."""
import functools,http.server,threading,json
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
  b=p.chromium.launch(channel='chrome');page=b.new_page(viewport={'width':1440,'height':1000},reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{s.server_port}');page.locator('#reasoning').scroll_into_view_if_needed();page.wait_for_function('window.strategyLabs?.state.candidates&&!reasoningDemo.state.busy');page.locator('[data-experiment=B]').click();page.wait_for_function('!reasoningDemo.state.busy')
  widths=[1920,1440,1280,1024,768,600,390,320,390,768,1440];modes=set()
  for count in range(1,6):
   allbox=page.locator('#lab-concept-coefficient input[value=all]');allbox.check();allbox.uncheck()
   for i in range(count):page.locator('#lab-concept-coefficient input:not([value=all])').nth(i).check()
   page.wait_for_function('''()=>[...document.querySelectorAll('.lab-concept-equation')].every(e=>e.querySelector('mjx-container'))''')
   for w in widths:
    page.set_viewport_size({'width':w,'height':1000 if w>400 else 844});page.wait_for_timeout(100)
    data=page.locator('.lab-concept-calculation').evaluate_all('''es=>es.map(e=>{const rect=e.getBoundingClientRect(),style=getComputedStyle(e),equation=e.querySelector('.lab-concept-equation'),m=equation.querySelector('mjx-container'),math=m.querySelector('mjx-math'),r=math.getBoundingClientRect(),mr=m.getBoundingClientRect(),a=getComputedStyle(m).textAlign,mean=e.querySelector('.concept-metric strong').getBoundingClientRect(),width=e.clientWidth-parseFloat(style.paddingLeft)-parseFloat(style.paddingRight);return {width,height:rect.height,outer:rect.width,alignment:a,position:a==='left'?Math.abs(r.left-mean.left):Math.abs((r.left+r.right-mr.left-mr.right)/2),margin:getComputedStyle(m).marginTop,minimum:getComputedStyle(equation).minHeight,overflow:equation.scrollWidth>equation.clientWidth+2,coefficient:Number(e.dataset.coefficient),kl:Number(e.dataset.meanKl),weighted:Number(e.dataset.weightedKl)}})''')
    modes.update(d['alignment'] for d in data)
    check('Consistent left alignment '+str((count,w)),all(d['alignment']=='left' and d['position']<1.2 for d in data))
    check('Equal cards, compact formulas, unchanged calculations '+str((count,w)),len(data)==count and all(abs(d['height']-data[0]['height'])<1 and abs(d['outer']-data[0]['outer'])<1 and d['margin']=='0px' and d['minimum']=='26px' and not d['overflow'] and abs(d['weighted']-d['coefficient']*d['kl'])<1e-12 for d in data))
    check('No page overflow '+str((count,w)),page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
    if w==1440 and count in (1,3,5):page.locator('#lab-concept-calculations').screenshot(path=f'/private/tmp/kl-card-alignment-{count}.png')
   check('Resize preserves coefficient selection '+str(count),page.evaluate('strategyLabs.state.conceptCoefficients.B.length')==count)
  check('All rendered widths stay left-aligned',modes=={'left'})
  page.locator('[data-experiment=C]').click();page.wait_for_function('!reasoningDemo.state.busy');page.wait_for_function('''()=>[...document.querySelectorAll('.lab-concept-equation')].every(e=>e.querySelector('mjx-container'))''');page.wait_for_timeout(300)
  for w in [1440,390]:
   page.set_viewport_size({'width':w,'height':1000});page.wait_for_timeout(250)
   data=page.locator('#lab-comparison .lab-concept-calculation').evaluate_all('''es=>es.map(e=>{const r=e.getBoundingClientRect(),m=e.querySelector('mjx-container'),s=getComputedStyle(m);return {width:r.width,height:r.height,coefficient:e.dataset.coefficient,response:e.dataset.response,alignment:s.textAlign,margin:s.margin,minimum:getComputedStyle(e.querySelector('.lab-concept-equation')).minHeight,text:e.textContent}})''')
   check('Length keeps grouped left alignment '+str(w),page.locator('#lab-comparison .lab-concept-equation').evaluate_all('(es)=>es.every(e=>{const s=getComputedStyle(e.querySelector("mjx-container"));return s.textAlign==="left"&&s.margin==="0px"&&getComputedStyle(e).minHeight==="22px"})'))
  check('No browser or math errors',not errors and page.locator('mjx-merror').count()==0);b.close()
 print('PASS',checks,'KL card alignment checks')
finally:s.shutdown()
