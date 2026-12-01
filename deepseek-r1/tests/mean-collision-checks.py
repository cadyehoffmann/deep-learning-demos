"""Mean-line gaps exist only at measured text collisions, with stable dash phase."""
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
  b=p.chromium.launch(channel='chrome');page=b.new_page(viewport={'width':1440,'height':1000},reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{s.server_port}/tests/');page.wait_for_function('window.testResults');check('Numerical engine suite (22 tests)',page.evaluate('testResults.every(t=>t.pass)'));page.goto(f'http://127.0.0.1:{s.server_port}');page.wait_for_function('window.deepseek');page.evaluate('deepseek.playback.speed=100');page.locator('#watch').click()
  for _ in range(3):page.locator('#next').click();page.wait_for_function('!deepseek.playback.animating')
  page.locator('#explore-composition').click();saved=page.evaluate('JSON.stringify(deepseek.training.snapshot())')
  for width in [1440,1024,768,390]:
   page.set_viewport_size({'width':width,'height':1000 if width>400 else 844});page.wait_for_timeout(150)
   result=page.evaluate('''()=>{const g=document.getElementById('hypothetical-size'),c=document.getElementById('hypothetical-correct');let count=0,continuous=0,interrupted=0;for(let n=2;n<=32;n++)for(let k=0;k<=n;k++){g.value=n;g.dispatchEvent(new Event('input'));c.value=k;c.dispatchEvent(new Event('input'));const svg=document.getElementById('hypothetical-distribution'),x=Number(svg.dataset.meanX),end=Number(svg.dataset.meanEnd),lines=[...svg.querySelectorAll('.mean-marker')].sort((a,b)=>Number(a.getAttribute('y1'))-Number(b.getAttribute('y1'))),texts=[...svg.querySelectorAll('text')].map(e=>e.getBBox()),hits=texts.filter(r=>x>=r.x-1&&x<=r.x+r.width+1&&r.y<end&&r.y+r.height>26);if(!texts.every(r=>r.width>0))return {error:'Unmeasured text',n,k};if(!hits.length){continuous++;if(lines.length!==1)return {error:'Unnecessary gap',n,k};}else interrupted++;if(Number(lines[0].getAttribute('y1'))!==26||Number(lines.at(-1).getAttribute('y2'))!==end)return {error:'Endpoints',n,k};for(let i=0;i<lines.length;i++){const a=Number(lines[i].getAttribute('y1')),b=Number(lines[i].getAttribute('y2'));if(texts.some(r=>x>=r.x-1&&x<=r.x+r.width+1&&a<r.y+r.height&&b>r.y))return {error:'Text collision',n,k};if(lines[i].getAttribute('stroke-dasharray')!=='5 4'||Math.abs(Number(lines[i].getAttribute('stroke-dashoffset'))-(a-26)%9)>1e-8)return {error:'Dash phase',n,k};if(i){const previous=Number(lines[i-1].getAttribute('y2'));if(!hits.some(r=>Math.abs(previous-(r.y-2))<.01&&Math.abs(a-(r.y+r.height+2))<.01))return {error:'Oversized or unanchored gap',n,k};}}if([...svg.querySelectorAll('.deviation-arrow')].some(e=>Number(e.getAttribute('y1'))!==end))return {error:'Arrow junction',n,k};count++;}return {count,continuous,interrupted};}''')
   check('All 558 compositions G2–32 at '+str(width),result.get('count')==558);print('DETAIL',width,result,flush=True)
  page.set_viewport_size({'width':1440,'height':1000})
  for n,k,label in [(15,14,'0933'),(4,2,'0500'),(4,0,'0000'),(4,1,'0250'),(4,3,'0750'),(4,4,'1000')]:
   for selector,value in [('hypothetical-size',n),('hypothetical-correct',k)]:page.locator('#'+selector).evaluate('(e,v)=>e.value=v',value);page.locator('#'+selector).dispatch_event('input')
   if label in ['0933','0500']:page.locator('#hypothetical-distribution').screenshot(path='/private/tmp/mean-collision-'+label+'.png')
   if label=='0933':check('0.933 mean has no unnecessary gap',page.locator('#hypothetical-distribution .mean-marker').count()==1)
   if label=='0500':check('0.5 mean has minimal tick-label gap',page.locator('#hypothetical-distribution .mean-marker').count()==2)
  check('Exploration never changes training',saved==page.evaluate('JSON.stringify(deepseek.training.snapshot())'));check('No browser errors',not errors);b.close()
 print('PASS',checks,'mean collision checks (2232 compositions)')
finally:s.shutdown()
