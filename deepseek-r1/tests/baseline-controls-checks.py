"""Optional baseline and complete conceptual coefficient selection state transitions."""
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
  b=p.chromium.launch(channel='chrome');page=b.new_page(viewport={'width':1440,'height':1000},reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{s.server_port}');page.locator('#reasoning').scroll_into_view_if_needed();page.wait_for_function('window.strategyLabs?.state.candidates&&!reasoningDemo.state.busy')
  for tab,values in [('B',[0,.25,.5,.75,1]),('C',[0,.05,.1,.15,.2])]:
   page.locator('[data-experiment='+tab+']').click();page.wait_for_function('!reasoningDemo.state.busy');allbox=page.locator('#lab-concept-coefficient input[value=all]')
   check('Only tab buttons use navigation attribute '+tab,page.locator('[data-experiment]').evaluate_all('(es)=>es.length===4&&es.every(e=>e.tagName==="BUTTON")'))
   check('All five initially selected '+tab,allbox.is_checked() and page.locator('#lab-concept-coefficient input:checked').count()==6)
   check('Baseline label retained '+tab,page.locator('#lab-concept-coefficient input[value="0"]').locator('..').inner_text()=='0 (Baseline)')
   result=page.evaluate('''()=>{const tab=strategyLabs.state.experiment,values=tab==='B'?[0,.25,.5,.75,1]:[0,.05,.1,.15,.2],all=document.querySelector('#lab-concept-coefficient input[value=all]'),option=v=>[...document.querySelectorAll('#lab-concept-coefficient input')].find(e=>e.value!=='all'&&Number(e.value)===v);let transitions=0;const set=mask=>{if(!all.checked)all.click();all.click();values.forEach((v,i)=>{if(mask&(1<<i))option(v).click()})},valid=mask=>{const expected=values.filter((_,i)=>mask&(1<<i)),s=strategyLabs.state.conceptCoefficients[tab],n=expected.length,boxes=[...document.querySelectorAll('.lab-concept-calculation')],outputs=[...document.querySelectorAll('#lab-comparison .r-output')],item=strategyLabs.state.candidates.tabs[tab][strategyLabs.state.example],texts=tab==='B'?[...new Set(item.responses.map(r=>r.completion))]:item.responses.map(r=>r.completion);return JSON.stringify(s)===JSON.stringify(expected)&&all.checked===(n===5)&&all.indeterminate===(n>0&&n<5)&&boxes.length===n*(tab==='C'?2:1)&&boxes.every(e=>expected.includes(Number(e.dataset.coefficient)))&&document.getElementById('lab-concept-empty').hidden===(n!==0)&&outputs.length===texts.length&&outputs.every((e,i)=>e.textContent===texts[i].replace(/\.$/,''))&&[...document.querySelectorAll('#lab-concept-coefficient input')].every(e=>!e.disabled);};for(let mask=0;mask<32;mask++){set(mask);if(!valid(mask))return {error:'selection',mask};for(let bit=0;bit<5;bit++){option(values[bit]).click();if(!valid(mask^(1<<bit)))return {error:'toggle',mask,bit};option(values[bit]).click();if(!valid(mask))return {error:'restore',mask,bit};transitions+=2;}all.click();if(!valid(mask===31?0:31))return {error:'Select All',mask};transitions++;}return {states:32,transitions};}''')
   check('All 32 states and 352 transitions '+tab,result=={'states':32,'transitions':352})
   allbox.check();allbox.uncheck()
   for i in range(20):
    check('Empty selection preserves responses/navigation '+str((tab,i)),page.locator('#lab-concept-empty').is_visible() and page.locator('#lab-concept-empty').inner_text()=='Select one or more coefficients to compare.' and page.locator('#lab-concept-question').is_visible() and page.locator('#lab-comparison .r-response').count()>0 and page.locator('.lab-concept-calculation').count()==0)
    page.locator('#lab-next').click();check('Empty selection persists '+str((tab,i)),page.evaluate('strategyLabs.state.conceptCoefficients[strategyLabs.state.experiment].length')==0)
   single=page.locator('#lab-concept-coefficient input[value="'+str(values[1])+'"]');single.check();check('Nonzero alone does not add baseline '+tab,page.evaluate('strategyLabs.state.conceptCoefficients[strategyLabs.state.experiment]')==[values[1]]);single.focus();page.keyboard.press('Space');check('Keyboard can clear last coefficient '+tab,page.locator('#lab-concept-empty').is_visible())
   run=page.evaluate('strategyLabs.state.run');check('Training radios unchanged '+tab,page.locator('#lab-parameter input:checked').input_value()=='0' and page.locator('#lab-parameter input[value="0"]').locator('..').inner_text()=='0')
   page.wait_for_function('document.querySelector("#lab-baseline-note mjx-container")');check('Baseline note retained with LaTex '+tab,page.locator('#lab-baseline-note mjx-container').count()==1)
   for width in [1440,768,390,320]:
    page.set_viewport_size({'width':width,'height':1000 if width>400 else 844});page.wait_for_timeout(100);check('Responsive empty state '+str((tab,width)),page.evaluate('document.documentElement.scrollWidth<=innerWidth') and page.locator('#lab-concept-empty').evaluate('e=>e.scrollWidth<=e.clientWidth+2'))
    if width in (1440,390):page.locator('.lab-concept').screenshot(path=f'/private/tmp/empty-coefficients-{tab}-{width}.png')
   allbox.check();check('All comparisons restored '+tab,page.locator('.lab-concept-calculation').count()==(10 if tab=='C' else 5) and not page.locator('#lab-concept-empty').is_visible() and page.evaluate('strategyLabs.state.run')==run)
   page.set_viewport_size({'width':1440,'height':1000})
  check('No math or browser errors',not errors and page.locator('mjx-merror').count()==0);b.close()
 print('PASS',checks,'optional-baseline/empty-selection checks')
finally:s.shutdown()
