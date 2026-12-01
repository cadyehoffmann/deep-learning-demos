"""Multi-select conceptual comparisons and independent single-select training controls."""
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
  b=p.chromium.launch(channel='chrome');page=b.new_page(viewport={'width':1440,'height':1000},reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{server.server_port}/');page.locator('#reasoning').scroll_into_view_if_needed();page.wait_for_function('window.strategyLabs?.state.candidates&&!reasoningDemo.state.busy')
  for tab,values,runs in [('B',[0,.25,.5,.75,1],['strict','beta025','beta050','beta075','beta1']),('C',[0,.05,.1,.15,.2],['strict','length005','length01','length015','length020'])]:
   page.locator('[data-experiment='+tab+']').click();page.wait_for_function('!reasoningDemo.state.busy');allbox=page.locator('#lab-concept-coefficient input[value=all]')
   check('All coefficients initially checked '+tab,allbox.is_checked() and page.locator('#lab-concept-coefficient input:checked').count()==6)
   def choose(indices):
    # Check desired options first, then deselect others, always preserving a valid nonempty selection.
    for i in indices:page.locator('#lab-concept-coefficient input[value="'+str(values[i])+'"]').check()
    for i in range(5):
     if i not in indices:page.locator('#lab-concept-coefficient input[value="'+str(values[i])+'"]').uncheck()
    page.wait_for_function('''()=>[...document.querySelectorAll('.lab-concept-equation')].every(e=>!!e.querySelector('mjx-container'))''')
   for i in range(20):
    for subset in [[0],[1],[2],[3],[4],[0,1,2,3,4],[0,2,4],[1,3],[2,3,4]]:
     choose(subset)
     check(f'{tab} example {i+1} coefficients {subset}',page.evaluate('''()=>{const s=strategyLabs.state,records=s.candidates.tabs[s.experiment][s.example].responses,selected=s.conceptCoefficients[s.experiment],outputs=[...document.querySelectorAll('#lab-comparison .r-output')].map(e=>e.textContent),expected=(s.experiment==='B'?[...new Set(records.map(r=>r.completion))]:records.map(r=>r.completion)).map(c=>c.endsWith('.')?c.slice(0,-1):c),boxes=[...document.querySelectorAll('.lab-concept-calculation')];if(JSON.stringify(outputs)!==JSON.stringify(expected)||boxes.length!==selected.length*(s.experiment==='C'?2:1))return false;return boxes.every((box,i)=>{const c=selected[i%selected.length];if(Number(box.dataset.coefficient)!==c)return false;if(s.experiment==='B'){const r=records.find(r=>r.beta===c);return box.dataset.evaluation===r.evaluation&&Number(box.dataset.weightedKl)===r.checkpointKL*c&&box.querySelector('.concept-metric strong').textContent===r.checkpointKL.toFixed(4)&&box.querySelector('.lab-concept-result strong').textContent===(r.checkpointKL*c).toFixed(4);}const j=Number(box.dataset.response),reward=Number(records[j].correct)-c*records[j].tokens,sign=reward>0?'positive':reward<0?'negative':'neutral';return j===Math.floor(i/selected.length)&&box.dataset.finalReward===reward.toFixed(2)&&box.dataset.tokenCost===(c*records[j].tokens).toFixed(2)&&box.dataset.rewardSign===sign;});}'''))
     check('Worked equations fit every example '+str((tab,i,subset)),page.locator('.lab-concept-equation').evaluate_all('(es)=>es.every(e=>e.scrollWidth<=e.clientWidth+2)'))
     if tab=='C':check('Computed reward colors '+str((i,subset)),page.locator('.lab-concept-calculation').evaluate_all('''es=>es.every(e=>{const value=Number(e.dataset.finalReward),probe=document.createElement('span');probe.style.color=value>0?'var(--green)':value<0?'var(--red)':'var(--ink)';e.append(probe);const expected=getComputedStyle(probe).color;probe.remove();return getComputedStyle(e.querySelector('.lab-concept-result strong')).color===expected})'''))
     check('Select All state '+str((tab,i,subset)),page.locator('#lab-concept-coefficient input[value=all]').evaluate('(e)=>[e.checked,e.indeterminate]')==([True,False] if len(subset)==5 else [False,True]))
    saved=page.evaluate('JSON.stringify(strategyLabs.state.conceptCoefficients)');page.locator('#lab-next').click();check('Selections persist navigating '+str((tab,i)),saved==page.evaluate('JSON.stringify(strategyLabs.state.conceptCoefficients)'))
   choose([2]);check('Last selection remains removable '+tab,page.locator('#lab-concept-coefficient input:checked').is_enabled());allbox.check();check('Select All restores five '+tab,page.locator('.lab-concept-calculation').count()==(10 if tab=='C' else 5));allbox.uncheck();check('Deselect All clears comparisons '+tab,page.locator('.lab-concept-calculation').count()==0 and page.locator('#lab-concept-empty').is_visible());allbox.check()
   for value,run in zip(values,runs):
    saved=page.evaluate('JSON.stringify(strategyLabs.state.conceptCoefficients)');page.locator('#lab-parameter input[value="'+str(value)+'"]').check();page.wait_for_function('!strategyLabs.state.busy');check('Training maps to recorded '+run,page.evaluate('strategyLabs.state.run')==run and saved==page.evaluate('JSON.stringify(strategyLabs.state.conceptCoefficients)'))
    page.locator('#lab-after').click();page.wait_for_function('!strategyLabs.state.busy');check('Final graph and highlight '+run,page.evaluate('strategyLabs.frame.step')==200 and page.locator('#lab-after').get_attribute('aria-pressed')=='true');page.locator('#lab-reset').click()
   for width,height in [(1920,1080),(1440,900),(1280,720),(1024,768),(768,1024),(390,844),(320,640)]:
    page.set_viewport_size({'width':width,'height':height});page.locator('.lab-concept').scroll_into_view_if_needed();page.wait_for_timeout(250)
    check('No horizontal overflow '+str((tab,width)),page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
    check('Equations fit '+str((tab,width)),page.locator('.lab-concept-equation,#lab-length-formula,#lab-kl-objective').evaluate_all('(es)=>es.filter(e=>!e.hidden).every(e=>e.scrollWidth<=e.clientWidth+2)'))
    if tab=='B' and width>=1280:check('Five equal columns in one row '+str((tab,width)),page.locator('.lab-concept-calculation').evaluate_all('(es)=>es.every(e=>Math.abs(e.getBoundingClientRect().top-es[0].getBoundingClientRect().top)<1&&Math.abs(e.getBoundingClientRect().width-es[0].getBoundingClientRect().width)<1&&Math.abs(e.getBoundingClientRect().height-es[0].getBoundingClientRect().height)<1)'))
    if tab=='C' and width>650:check('Corresponding lambda cards align '+str(width),page.locator('.lab-concept-calculation').evaluate_all('(es)=>{const a=es.filter(e=>e.dataset.response==="0"),b=es.filter(e=>e.dataset.response==="1");return a.every((e,i)=>Math.abs(e.getBoundingClientRect().top-b[i].getBoundingClientRect().top)<1&&Math.abs(e.getBoundingClientRect().height-b[i].getBoundingClientRect().height)<1)}'))
    check('Understated conceptual labels '+str((tab,width)),page.locator('#lab-concept-coefficient label').evaluate_all('(es)=>es.every(e=>getComputedStyle(e).backgroundColor==="rgba(0, 0, 0, 0)"&&getComputedStyle(e).borderTopWidth==="0px")'))
    if width in (1440,390):page.locator('.lab-concept').screenshot(path=f'/private/tmp/refined-{tab}-{width}.png')
   page.set_viewport_size({'width':1440,'height':1000})
   if tab=='C':
    choose([1,3]);page.locator('.lab-concept').screenshot(path='/private/tmp/refined-C-two.png')
   choose([0,1]);page.locator('#lab-concept-coefficient input[value="'+str(values[1])+'"]').focus();page.keyboard.press('Space');check('Native checkbox keyboard behavior and focus '+tab,page.locator('.lab-concept-calculation').count()==(2 if tab=='C' else 1) and page.locator('#lab-concept-coefficient input[value="'+str(values[1])+'"]').evaluate('(e)=>e===document.activeElement'))
  check('No MathJax errors',page.locator('mjx-merror').count()==0);check('No browser errors',not errors);b.close()
 print('PASS',checks,'conceptual multiselect checks')
finally:server.shutdown()
