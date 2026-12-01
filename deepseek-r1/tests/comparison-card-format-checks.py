"""Grouped conceptual calculation labels, compact value stacks, dividers and responsive alignment."""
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
  b=p.chromium.launch(channel='chrome');page=b.new_page(viewport={'width':1440,'height':1000},reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{s.server_port}');page.locator('#reasoning').scroll_into_view_if_needed();page.wait_for_function('window.strategyLabs?.state.candidates&&!reasoningDemo.state.busy')
  for tab in 'BC':
   page.locator('[data-experiment='+tab+']').click();page.wait_for_function('!reasoningDemo.state.busy')
   for count in range(1,6):
    allbox=page.locator('#lab-concept-coefficient input[value=all]');allbox.check();allbox.uncheck()
    for i in range(count):page.locator('#lab-concept-coefficient input:not([value=all])').nth(i).check()
    page.wait_for_function('''()=>[...document.querySelectorAll('.lab-concept-equation')].every(e=>e.querySelector('mjx-container'))''')
    for width in [1440,1024,768,600,390,320,1440]:
     page.set_viewport_size({'width':width,'height':1000 if width>400 else 844});page.wait_for_timeout(100)
     data=page.locator('.lab-concept-calculation').evaluate_all('''es=>es.map(e=>{const g=e.querySelector('.concept-computation'),label=g.querySelector('.concept-calculation-label'),eq=g.querySelector('.lab-concept-equation'),math=eq.querySelector('mjx-math'),m=eq.querySelector('mjx-container'),last=e.querySelector('.lab-concept-result'),style=getComputedStyle(e),r=e.getBoundingClientRect(),lr=label.getBoundingClientRect(),mr=math.getBoundingClientRect(),metrics=[...e.querySelectorAll('.concept-metric')];return {width:e.clientWidth-parseFloat(style.paddingLeft)-parseFloat(style.paddingRight),outer:r.width,height:r.height,top:r.top,coefficient:e.dataset.coefficient,response:e.dataset.response,label:label.textContent,groupAlignment:getComputedStyle(g).textAlign,mathAlignment:getComputedStyle(m).textAlign,formulaLeft:mr.left,formulaCenter:(mr.left+mr.right)/2,labelLeft:lr.left,labelCenter:(lr.left+lr.right)/2,mathMargin:getComputedStyle(m).marginTop,formulaOverflow:eq.scrollWidth>eq.clientWidth+2,divider:getComputedStyle(last).borderTopWidth,dividerStyle:getComputedStyle(last).borderTopStyle,metrics:metrics.map(v=>{const label=v.querySelector('span'),number=v.querySelector('strong'),a=label.getBoundingClientRect(),b=number.getBoundingClientRect();return {left:Math.abs(a.left-b.left),gap:b.top-a.bottom,above:b.top>=a.bottom-1,labelColor:getComputedStyle(label).color,numberSize:parseFloat(getComputedStyle(number).fontSize)}}),labelColor:getComputedStyle(label).color,order:[...e.children].map(c=>c.tagName==='H4'?'heading':c.classList.contains('concept-computation')?'calculation':c.querySelector('span')?.textContent)}})''')
     check('Hierarchy and close label/value grouping '+str((tab,count,width)),all(d['label']==('Compute KL penalty' if tab=='B' else 'Compute final reward') and d['order']==(['heading','Mean KL divergence','calculation','KL penalty'] if tab=='B' else ['heading','Length penalty','calculation','Final reward']) and all(m['above'] and m['left']<1 and m['gap']<=3 and m['labelColor']==d['labelColor'] for m in d['metrics']) and d['divider']=='1px' and d['dividerStyle']=='solid' and d['metrics'][-1]['numberSize']==26 for d in data))
     check('Formula stays with calculation label '+str((tab,count,width)),all(d['mathMargin']=='0px' and not d['formulaOverflow'] and d['groupAlignment']==d['mathAlignment']=='left' and (abs(d['formulaLeft']-d['labelLeft'])<1.2 if d['mathAlignment']=='left' else abs(d['formulaCenter']-d['labelCenter'])<1.2) for d in data))
     check('Cards remain compact and aligned '+str((tab,count,width)),all(abs(d['height']-data[0]['height'])<1 and abs(d['outer']-data[0]['outer'])<1 and abs(d['height']-(197 if tab=='C' else 222))<1 for d in data) and page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
     if tab=='C' and width>650:check('Corresponding lambda cards align '+str((count,width)),all(abs(d['top']-next(q['top'] for q in data if q['coefficient']==d['coefficient'] and q['response']!=d['response']))<1 for d in data))
     if count==5 and width in (1440,390):page.locator('.lab-concept').screenshot(path=f'/private/tmp/grouped-cards-{tab}-{width}.png')
   print('HEIGHT',tab,data[0]['height'],flush=True)
  check('No browser or math errors',not errors and page.locator('mjx-merror').count()==0);b.close()
 print('PASS',checks,'comparison card formatting checks')
finally:s.shutdown()
