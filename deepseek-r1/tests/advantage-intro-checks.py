"""Label gutters, symmetric advantage scales, and mechanism-before-controls ordering."""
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
  b=p.chromium.launch(channel='chrome');page=b.new_page(viewport={'width':1440,'height':1000},reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)));base=f'http://127.0.0.1:{s.server_port}';page.goto(base+'/tests/');page.wait_for_function('window.testResults');check('Numerical engine suite (22 tests)',page.evaluate('testResults.every(t=>t.pass)'));page.goto(base);page.wait_for_function('window.deepseek');page.evaluate('deepseek.playback.speed=100')
  def step():page.locator('#next').click();page.wait_for_function('!deepseek.playback.animating')
  for g in [2,4,8,16,24,32]:
   page.set_viewport_size({'width':1440,'height':1000});page.locator('#reset').click();page.locator('#group').evaluate('(e,v)=>e.value=v',g);page.locator('#group').dispatch_event('change');page.locator('#watch').click()
   for _ in range(3):step()
   for ones in sorted(set([0,1,g-1,g])):
    # Controlled reward-vector fixtures use the existing test/edit API, never recorded data.
    page.evaluate('''ones=>{const t=deepseek.training;for(let i=0;i<t.current.rewards.length;i++)if(!t.editReward(i,i<ones?1:0))throw Error('Fixture edit rejected');}''',ones)
    page.locator('#previous').click();page.wait_for_function('!deepseek.playback.animating');step()
    for w in [1440,1024,768,390]:
     page.set_viewport_size({'width':w,'height':1000 if w>400 else 844});page.wait_for_timeout(60)
     check('Gutter, proportional scale, labels and rows '+str((g,ones,w)),page.locator('#learning-signal svg').evaluate('''e=>{const labels=[...e.querySelectorAll('.advantage-response-label')],bars=[...e.querySelectorAll('rect')],values=bars.map(b=>Number(b.dataset.advantage)),left=Number(e.dataset.plotLeft),right=Number(e.dataset.plotRight),zero=Number(e.dataset.zero),max=Number(e.dataset.axisMax),unit=(right-left)/2/max;if(labels.length!==values.length||Math.abs((zero-left)-(right-zero))>1e-9)return false;return labels.every((label,i)=>{const r=label.getBBox(),bar=bars[i],x=Number(bar.getAttribute('x')),width=Number(bar.getAttribute('width')),y=Number(bar.getAttribute('y')),texts=[...e.querySelectorAll('text')],number=texts.at(texts.length-labels.length+i),expected=(values[i]>=0?'+':'−')+Math.abs(values[i]).toFixed(3);return left-r.x-r.width>=17.9&&x>=left-1e-9&&x+width<=right+1e-9&&Math.abs(width-Math.abs(values[i])*unit)<1e-8&&(i===0||Math.abs(y-Number(bars[i-1].getAttribute('y'))-25)<1e-8)&&number.textContent===expected&&number.getBBox().x>right;});}'''))
     if g==32 and ones==31 and w in (1440,390):
      # Capture the real rendered chart in isolation so the bounded walkthrough camera
      # cannot mask offscreen rows in a full-component screenshot.
      figure=page.locator('#learning-signal');markup=figure.evaluate('(e)=>e.outerHTML');size=round(figure.bounding_box()['width']);shot=b.new_page(viewport={'width':size+24,'height':1800});shot.goto(base+'/tests/');shot.set_content('<link rel="stylesheet" href="/style.css"><div id="round-view" style="padding:0;border:0;margin:0;width:100%">'+markup+'</div>');shot.locator('#learning-signal').screenshot(path=f'/private/tmp/advantage-gutter-{w}.png');shot.close()
   check('No optimizer updates in layout fixtures G='+str(g),page.evaluate('deepseek.training.history.length===0'))
  page.locator('#reset').click();page.locator('#reasoning').scroll_into_view_if_needed();page.wait_for_function('window.strategyLabs?.state.candidates&&!reasoningDemo.state.busy')
  for tab in 'BC':
   page.locator('[data-experiment='+tab+']').click();page.wait_for_function('!reasoningDemo.state.busy')
   for w in [1440,1024,768,390,320]:
    page.set_viewport_size({'width':w,'height':1000 if w>400 else 844});page.wait_for_timeout(300)
    check('Mechanism before controls '+str((tab,w)),page.evaluate('''tab=>{const ids=['lab-investigation','lab-concept-title','lab-concept-intro',tab==='B'?'lab-kl-objective':'lab-length-formula','lab-concept-length','lab-concept-question','lab-comparison'];return ids.every((id,i)=>i===0||!!(document.getElementById(ids[i-1]).compareDocumentPosition(document.getElementById(id))&Node.DOCUMENT_POSITION_FOLLOWING))&&ids.every(id=>document.querySelectorAll('#'+id).length===1)}''',tab))
    check('No clipped intro formulas '+str((tab,w)),page.locator('#lab-kl-objective,#lab-length-formula').evaluate_all('(es)=>es.filter(e=>!e.hidden).every(e=>e.scrollWidth<=e.clientWidth+2)') and page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
    if w in (1440,390):page.locator('.lab-concept').screenshot(path=f'/private/tmp/intro-{tab}-{w}.png')
   if tab=='B':check('Estimate clarification beside numerical cards',page.locator('#lab-kl-estimate').is_visible() and page.locator('#lab-kl-objective mjx-container[display=true]').count()==2)
   else:check('Length formula contains labeled penalty',page.locator('#lab-length-equation').inner_text().replace('\n','').replace(' ','').find('lengthpenalty')>=0)
  check('No math or browser errors',not errors and page.locator('mjx-merror').count()==0);b.close()
 print('PASS',checks,'advantage/introduction checks')
finally:s.shutdown()
