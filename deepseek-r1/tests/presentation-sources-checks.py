"""Whale header, cross-demo KL explanation and popup-only source provenance."""
import functools,http.server,json,threading,hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];A=ROOT/'reasoning/assets';c=json.loads((A/'concept-candidates.json').read_text());d=json.loads((A/'verifier-examples.json').read_text());checks=0;disclosure='Examples are genuine model-generated responses selected to illustrate the concept. No generated arithmetic has been corrected.'
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start()
def check(name,ok):
 global checks
 assert ok,name
 checks+=1;print('PASS',name,flush=True)
original={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in A.iterdir() if p.is_file()}
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome');page=b.new_page(viewport={'width':1440,'height':1000},reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{server.server_port}/');page.wait_for_function('window.deepseek&&document.querySelector(".training-panel .question h3 mjx-container")')
 for width,height in [(1440,900),(1024,1000),(390,1000),(320,1000)]:
  page.set_viewport_size({'width':width,'height':height});page.wait_for_timeout(120)
  check('Centered two-row whale header '+str(width),page.locator('.training-panel>.question').evaluate('''e=>{const h=e.querySelector('h3').getBoundingClientRect(),s=e.querySelector(':scope>span').getBoundingClientRect(),p=e.getBoundingClientRect(),bar=document.querySelector('#policy-bars .track').getBoundingClientRect();return e.firstElementChild.tagName==='H3'&&s.top>=h.bottom+7&&bar.top>=s.bottom+12&&Math.abs((h.left+h.right)/2-(p.left+p.right)/2)<2&&Math.abs((s.left+s.right)/2-(p.left+p.right)/2)<2}'''))
  check('Exact explanatory text '+str(width),page.locator('.training-panel>.question>span').inner_text()=='One question · Longer bars mean more likely responses.')
  check('Four intact probability bars and no horizontal overflow '+str(width),page.locator('#policy-bars .candidate').count()==4 and page.locator('.policy-whale').count()==4 and page.locator('.marker').count()==4 and page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
  page.locator('.training-panel').screenshot(path='/private/tmp/deepseek-header-'+str(width)+'.png')
 page.set_viewport_size({'width':1440,'height':1000});page.locator('#reasoning').scroll_into_view_if_needed();page.wait_for_function('window.strategyLabs?.state.candidates&&!reasoningDemo.state.busy')
 def idle():page.wait_for_function('!reasoningDemo.state.busy&&!strategyLabs.state.busy&&!rewardHacking.state.busy')
 for tab in ['A','B','C','D']:
  page.locator('[data-experiment='+tab+']').click();idle();prefix='rh' if tab=='D' else 'lab';root=page.locator('#reward-hacking' if tab=='D' else '#strategy-labs')
  check('Exact curated disclosure '+tab,page.locator('#rh-completion-note' if tab=='D' else '.curated-disclosure').inner_text()==disclosure)
  check('No candidate source controls in main interface '+tab,root.locator('.lab-provisional,details,summary,a[href*="candidate-examples"]').count()==0)
  # Navigate every example in the original sequence; sources stay hidden until the popup.
  for i in range(20):
   if i:page.locator('#'+prefix+'-next').click()
   records=[d['examples'][i]] if tab=='D' else c['tabs'][tab][i]['responses'];source=page.locator('#rh-provenance' if tab=='D' else '#lab-concept-source');check('Hidden source completeness '+str((tab,i)),not source.is_visible() and source.locator('.original-completion').all_text_contents()==[r['completion'] for r in records])
   for article,record in zip(source.locator('.example-source').all(),records):
    text=article.text_content();check('Exact source fields '+str((tab,i,record['run'])),record['evaluation'] in text and f'Record index (zero-based): {record["rowIndex"]}' in text and f'Original token count: {len(record["completion"])}' in text and f'Optimizer checkpoint: {record["step"]}' in text and 'AdamW' in text)
   if i not in [0,19]:continue
   page.locator('#rh-details' if tab=='D' else '#lab-math').click();page.wait_for_function('document.querySelector("#r-math-methodology .original-completion")');method=page.locator('#r-math-methodology');check('Popup sources remain exact '+str((tab,i)),method.locator('h3').first.inner_text()=='Experimental Details & Example Sources' and method.locator('.original-completion').all_text_contents()==[r['completion'] for r in records] and 'not representative frequency estimates' in method.text_content() and 'termination periods remain included in token counts' in method.text_content())
   if tab!='D':check('Internal approval status preserved '+tab,c['status']=='provisional-awaiting-user-approval' and c['status'] in method.text_content())
   if tab=='B':
    page.wait_for_function('document.querySelectorAll("#r-details .kl-implementation-equation mjx-container").length===4');text=page.locator('#r-math-specific').text_content();check('Correct KL definitions and references',all(s in text for s in ['exact categorical KL','four possible responses','frozen initial policy','frozen pretrained base model','completion means equally','identical']) and page.locator('#r-details .kl-implementation-equation mjx-mfrac').count()>=4 and page.locator('#r-details .kl-implementation-equation mjx-munder,#r-details .kl-implementation-equation mjx-munderover').count()>=3)
   if tab=='B' and i==0:page.locator('#r-math-specific').screenshot(path='/private/tmp/deepseek-kl-implementations.png')
   page.keyboard.press('Escape')
  page.locator('#'+prefix+'-after').click();idle();visible=root.inner_text();check('No visible internal filenames or identifiers '+tab,not any(s in visible for s in ['.eval.json','.bin','zero-based row','Record index','Original completion','awaiting your approval','Review all sources','Recorded checkpoint']))
  response=page.evaluate('rewardHacking.state.response' if tab=='D' else 'strategyLabs.state.response');page.locator('#rh-details' if tab=='D' else '#lab-math').click();method=page.locator('#r-math-methodology');check('Current training response provenance retained '+tab,response['evaluation'] in method.text_content() and response['completion'] in method.text_content() and 'Original token count' in method.text_content());page.keyboard.press('Escape')
  if tab=='B':check('Cross-demo explanation visible early',page.locator('#lab-concept-intro').inner_text().startswith('The KL penalty introduced in Demo 1 serves the same purpose here: discouraging the learned policy from moving too far from its reference policy.'))
  page.locator('#'+prefix+'-response').screenshot(path='/private/tmp/deepseek-sources-main-'+tab+'.png')
 # Numerically verify the exact categorical orientation and frozen uniform reference.
 check('Demo 1 displayed KL matches exact four-outcome definition',page.evaluate('''async()=>{const m=await import('./model.js');const z=[1,-.5,.2,-1],p=m.softmax(z),kl=p.reduce((s,v)=>s+v*Math.log(v/.25),0);return Math.abs(m.metrics(z,[0,0,0,0]).kl-kl)<1e-14&&deepseek.training.reference.every(x=>x===0)}'''))
 check('No browser or MathJax errors',not errors and page.locator('mjx-merror').count()==0 and page.evaluate('deepseek.mathStatus.errors.length===0'));page.context.close();b.close()
check('All experimental assets and approval metadata unchanged',all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in original.items()));server.shutdown();print('PASS',checks,'presentation/source checks')
