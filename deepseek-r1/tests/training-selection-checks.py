"""Endpoint highlighting follows the displayed checkpoint and verifier stroke widths stay conditional."""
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
  b=p.chromium.launch(channel='chrome');page=b.new_page();errors=[];page.on('pageerror',lambda e:(errors.append(str(e)),print('BROWSER ERROR',str(e),flush=True)));page.goto(f'http://127.0.0.1:{s.server_port}');page.locator('#reasoning').scroll_into_view_if_needed();page.wait_for_function('window.strategyLabs?.state.candidates&&!reasoningDemo.state.busy||window.reasoningDemo?.state.error');assert not page.evaluate('reasoningDemo.state.error'),page.evaluate('reasoningDemo.state.error')
  for width,height in [(1440,1000),(390,844)]:
   page.set_viewport_size({'width':width,'height':height})
   for tab in 'ABCD':
    page.locator('[data-experiment='+tab+']').click();page.wait_for_function('!reasoningDemo.state.busy');prefix='rh' if tab=='D' else 'lab';controller='rewardHacking' if tab=='D' else 'strategyLabs';label=f'{width} {tab}'
    def selected():return [page.locator('#'+prefix+'-'+x).get_attribute('aria-pressed')=='true' for x in ['before','after']]
    def idle():page.wait_for_function('!'+controller+'.state.busy')
    check('Fresh tab entry highlights Before '+label,selected()==[True,False]);check('Fresh entry uses selected styling '+label,page.locator('#'+prefix+'-before').evaluate("e=>getComputedStyle(e).backgroundColor===getComputedStyle(document.querySelector('#reasoning .evaluation-interval [aria-pressed=true]')).backgroundColor"))
    page.locator('#'+prefix+'-reset').click();check('Initial/reset highlights Before '+label,selected()==[True,False])
    page.locator('#'+prefix+'-play').click();check('Starting playback clears both '+label,selected()==[False,False]);page.wait_for_function(controller+'.motion.value>12');page.locator('#'+prefix+'-pause').click();idle();check('Intermediate pause selects neither '+label,selected()==[False,False])
    page.locator('#'+prefix+'-play').click();page.wait_for_function(controller+'.motion.running&&'+controller+'.motion.last>0');check('Resume selects neither '+label,selected()==[False,False]);page.evaluate('c=>{const m=window[c].motion;m.tick(m.last+m.remaining+1)}',controller);check('Automatic completion highlights After '+label,selected()==[False,True] and page.evaluate(controller+'.frame.step')==200)
    page.locator('#'+prefix+'-before').click();idle();check('Before selection follows update zero '+label,selected()==[True,False] and page.evaluate(controller+'.frame.step')==0)
    check('Selected shortcut uses periwinkle '+label,page.locator('#'+prefix+'-before').evaluate("e=>getComputedStyle(e).backgroundColor===getComputedStyle(document.querySelector('#reasoning .evaluation-interval [aria-pressed=true]')).backgroundColor"))
    page.locator('#'+prefix+'-step').click();idle();check('Manual intermediate step clears both '+label,selected()==[False,False])
    page.locator('#'+prefix+'-after').click();idle();check('After selection follows final checkpoint '+label,selected()==[False,True])
    # Reach the last frame by stepping, rather than clicking After.
    page.locator('[data-evaluation-interval="50"]').click();idle();page.locator('#'+prefix+'-before').click();idle()
    for _ in range(4):page.locator('#'+prefix+'-step').click();idle()
    check('Manual final step highlights After '+label,selected()==[False,True] and page.evaluate(controller+'.frame.step')==200)
    if tab in 'BC':
     page.locator('#lab-parameter').evaluate('(e)=>e.value=e.max');page.locator('#lab-parameter').dispatch_event('input');idle();check('Parameter change restores Before '+label,selected()==[True,False])
    if tab=='D':
     page.locator('[data-rh-verifier=strict]').click();idle();check('Strict verifier initial state highlights Before '+label,selected()==[True,False])
     for verifier,widths in [('loose',[3.5,2.8]),('strict',[7,4]),('loose',[3.5,2.8])]:
      page.locator('[data-rh-verifier='+verifier+']').click();idle();check('Verifier change restores Before '+label+verifier,selected()==[True,False]);page.locator('#rh-after').click();idle()
      lines=page.locator('#rh-chart polyline');check('Verifier-specific widths '+label+verifier,lines.evaluate_all('(es)=>es.map(e=>Number(e.style.strokeWidth))')==widths)
      check('Line styles preserved '+label+verifier,lines.nth(0).get_attribute('stroke-dasharray')=='none' and lines.nth(1).get_attribute('stroke-dasharray')=='12 9')
      if verifier=='strict':check('Strict recorded curves overlap exactly '+label,lines.nth(0).get_attribute('points')==lines.nth(1).get_attribute('points'))
    page.locator('#'+prefix+'-reset').click();check('Reset restores Before '+label,selected()==[True,False]);page.screenshot(path=f'/private/tmp/selection-{width}-{tab}.png')
  check('No browser errors',not errors);b.close()
 print('PASS',checks,'training selection checks')
finally:s.shutdown()
