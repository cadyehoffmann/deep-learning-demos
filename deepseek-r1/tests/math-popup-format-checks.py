"""All five educational popups and exact curated arithmetic token formatting."""
import functools,hashlib,http.server,json,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];A=ROOT/'reasoning/assets';checks=0
curated=json.loads((A/'concept-candidates.json').read_text())['tabs']['A'];hacking=json.loads((A/'verifier-examples.json').read_text())['examples']
protected={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in A.iterdir() if p.is_file()}
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start()
def check(name,ok):
 global checks
 assert ok,name
 checks+=1;print('PASS',name,flush=True)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(channel='chrome');page=b.new_page(viewport={'width':1440,'height':1000},reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{server.server_port}/');page.wait_for_function('window.deepseek')
  def rendered(selector):page.wait_for_function('s=>[...document.querySelectorAll(s+" [data-latex]")].filter(e=>!e.classList.contains("inline-math")).every(e=>e.querySelector("mjx-container"))',arg=selector)
  for width in [1440,390,320]:
   page.set_viewport_size({'width':width,'height':1000});page.locator('#math-details').click();rendered('#technical')
   check('Demo 1 population spread and actual zero threshold '+str(width),page.locator('#technical [data-latex]').evaluate_all('es=>es.some(e=>e.dataset.latex.includes("\\\\frac1G")&&e.dataset.latex.includes("sigma_r"))&&es.some(e=>e.dataset.latex.includes("sigma_r<10^{-12}"))'))
   check('Demo 1 fixed actual rate '+str(width),page.locator('#technical [data-latex]').evaluate_all('es=>es.some(e=>e.dataset.latex.includes("eta=0.3"))'))
   check('Demo 1 popup fits and renders '+str(width),page.locator('#technical').evaluate('(e)=>{const r=e.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth&&r.top>=0&&r.bottom<=innerHeight}') and page.locator('#technical mjx-merror').count()==0)
   page.locator('#technical').screenshot(path=f'/private/tmp/math-popup-demo1-{width}.png');page.keyboard.press('Escape')
  page.set_viewport_size({'width':1440,'height':1000});page.locator('#reasoning').scroll_into_view_if_needed();page.wait_for_function('window.strategyLabs?.state.candidates&&!reasoningDemo.state.busy')
  for width in [1440,390,320]:
   page.set_viewport_size({'width':width,'height':1000})
   for tab in ['A','B','C','D']:
    page.locator('[data-experiment='+tab+']').click();page.wait_for_function('!reasoningDemo.state.busy');page.locator('#rh-details' if tab=='D' else '#lab-math').click();rendered('#r-details')
    check('Shared training appears once '+str((width,tab)),page.locator('#r-details [data-concept="training-loss"]').count()==1 and page.locator('#r-details [data-concept="group-advantage"]').count()==1 and page.locator('#r-details [data-concept="sampled-kl-token"]').count()==1)
    definitions=page.locator('#r-math-specific>p').first.get_attribute('data-latex');check('Question, answer, response defined before equations '+str((width,tab)),all('\\('+symbol+'\\)' in definitions for symbol in ['q','a','y']))
    check('Parser defined immediately before verifier '+str((width,tab)),page.locator('[data-concept="strict-verifier"]').evaluate('(e)=>e.previousElementSibling.dataset.latex.includes("F(y)")') and 'r_{\\mathrm{strict}}(q,y)' in page.locator('[data-concept="strict-verifier"]').get_attribute('data-latex'))
    check('Shared symbols defined before first equations '+str((width,tab)),page.evaluate('''()=>Object.entries({'group-mean':'mu_b','sample-spread':'s_b','group-advantage':'A_{bi}','token-log-probability':'ell_{bi}','sampled-log-ratio':'d_{bit}','sampled-kl-token':'k_{3,bit}','sampled-kl-response':'K_{bi}','training-loss':'L_{bi}'}).every(([key,symbol])=>document.querySelector('[data-concept="'+key+'"]').previousElementSibling.dataset.latex.includes(symbol))'''))
    if tab=='A':
     accuracy=page.locator('[data-concept="strategy-accuracy"]').get_attribute('data-latex');check('Accuracy uses Acc rather than ground-truth a '+str(width),accuracy.count('\\operatorname{Acc}')==2 and 'a_{' not in accuracy and '\\operatorname{Accuracy}' in accuracy)

    check('No undefined old expectation/overbars or substring set notation '+str((width,tab)),page.locator('#r-details [data-latex]').evaluate_all('es=>es.every(e=>!e.dataset.latex.includes("\\\\overline")&&!e.dataset.latex.includes("\\\\subseteq")&&!e.dataset.latex.includes("\\\\operatorname{str}")&&!e.dataset.latex.includes("\\\\mathbb E"))'))
    check('Sample standard deviation, epsilon and homework rate '+str((width,tab)),page.locator('[data-concept="sample-spread"]').get_attribute('data-latex').find('G-1')>=0 and '10^{-4}' in page.locator('[data-concept="group-advantage"]').get_attribute('data-latex') and '3\\times10^{-4}' in page.locator('#r-learning-rate-note').get_attribute('data-latex'))
    check('Technical provenance is collapsed but retained '+str((width,tab)),page.locator('#r-math-methodology').evaluate('(e)=>e.tagName==="DETAILS"&&!e.open') and page.locator('#r-math-methodology .original-completion').count()==({'A':2,'B':5,'C':2,'D':1}[tab]))
    if tab in ['A','B','C','D']:check('Single strict piecewise equation '+str((width,tab)),page.locator('#r-details [data-concept="strict-verifier"]').count()==1 and '\\begin{cases}' in page.locator('#r-details [data-concept="strict-verifier"]').get_attribute('data-latex'))
    if tab=='D':check('Single loose piecewise and readable binary reward gap '+str(width),page.locator('#r-details [data-concept="loose-verifier"]').count()==1 and '\\begin{cases}' in page.locator('[data-concept="loose-verifier"]').get_attribute('data-latex') and 'Mean verifier reward' in page.locator('[data-concept="reward-accuracy-gap"]').get_attribute('data-latex'))
    check('Popup fits, has no math errors or page overflow '+str((width,tab)),page.locator('#r-details').evaluate('(e)=>{const r=e.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth&&r.top>=0&&r.bottom<=innerHeight}') and page.locator('#r-details mjx-merror').count()==0 and page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
    print('EQUATION_WIDTHS',width,tab,page.locator('#r-details .dialog-equation').evaluate_all('(es)=>es.filter(e=>e.scrollWidth>e.clientWidth+2).map(e=>[e.dataset.concept,e.scrollWidth,e.clientWidth])'),flush=True)
    page.locator('#r-details').screenshot(path=f'/private/tmp/math-popup-{tab}-{width}.png');page.locator('#r-math-methodology>summary').click();check('Example sources accessible '+str((width,tab)),page.locator('#r-math-methodology .original-completion').first.is_visible());page.keyboard.press('Escape')
  # Verify every curated response at desktop and mobile widths, never rewriting strings.
  for width in [1440,390]:
   page.set_viewport_size({'width':width,'height':1000})
   for tab,examples in [('A',curated),('D',hacking)]:
    page.locator('[data-experiment='+tab+']').click();page.wait_for_function('!reasoningDemo.state.busy');prefix='lab' if tab=='A' else 'rh'
    for i,e in enumerate(examples):
     if i:page.locator('#'+prefix+'-next').click()
     check('Exact arithmetic tokens and semantic color-only prefix '+str((width,tab,i+1)),page.locator('#'+prefix+'-comparison').evaluate('''async(root,tab)=>{const {assessIntermediate}=await import('./reasoning/intermediate-reasoning.js'),state=tab==='A'?strategyLabs.state:rewardHacking.state,example=tab==='A'?state.candidates.tabs.A[state.example]:state.curated.examples[state.example],records=tab==='A'?example.responses:[example,example];return [...root.querySelectorAll('.r-output')].every((out,side)=>{const r=records[side],body=r.completion.split('.')[0],start=body.lastIndexOf('=')+1,bad=assessIntermediate(r.prompt,r.completion).correct===false,answer=String(r.answer),match=body.indexOf(answer);return out.textContent===r.completion.slice(0,-1)&&[...out.children].every((span,j)=>{const c=span.textContent,s=getComputedStyle(span);if(c==='=')return s.color==='rgb(231, 237, 249)'&&s.boxShadow==='none';if(j<start){const hit=tab==='D'&&side===0&&match>=0&&j>=match&&j<match+answer.length;return s.boxShadow==='none'&&s.textDecorationLine==='none'&&(hit?span.classList.contains('r-match'):!bad||!/[0-9+]/.test(c)||s.color==='rgb(255, 100, 124)');}return true;});});}''',tab))
     if i==2:page.locator('.lab-concept' if tab=='A' else '.rh-lesson').screenshot(path=f'/private/tmp/curated-arithmetic-{tab}-{width}.png')
    page.locator('#'+prefix+'-next').click()
  check('All recorded assets unchanged',all(hashlib.sha256(Path(f).read_bytes()).hexdigest()==h for f,h in protected.items()))
  check('No browser errors',not errors);page.context.close();b.close()
 print('PASS',checks,'math-popup and response-format checks')
finally:server.shutdown()
