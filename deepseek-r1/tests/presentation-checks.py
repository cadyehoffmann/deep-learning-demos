"""Compact checkpoint playback and synchronized presentation-only return scrolling."""
import functools,http.server,threading,json
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start()
checks=[]
def check(name,ok):
 assert ok,name
 checks.append(name);print('PASS',name,flush=True)
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome');page=b.new_page(viewport={'width':1366,'height':768},reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{server.server_port}/');page.locator('#reasoning').scroll_into_view_if_needed();page.wait_for_function('window.reasoningDemo?.state.data&&!reasoningDemo.state.busy');page.locator('[data-experiment=D]').click();page.wait_for_function('window.rewardHacking?.state.manifest&&!rewardHacking.state.busy')
 page.locator('#rh-step').click();page.wait_for_function('!rewardHacking.state.busy')
 for width,height in [(1366,768),(1280,720),(1440,900),(390,844)]:
  page.set_viewport_size({'width':width,'height':height});page.locator('#rh-visualization').scroll_into_view_if_needed();page.wait_for_timeout(150)
  dimensions=page.locator('#rh-visualization').bounding_box();check(f'Response, counter, metrics and graph fit together {width}x{height}',width<900 or dimensions['height']<=height-24)
  check('Graph and arithmetic remain readable '+str(width),page.locator('#rh-chart').bounding_box()['height']>=180 and page.locator('#rh-response .r-output').evaluate('(e)=>parseFloat(getComputedStyle(e).fontSize)>=30'))
  check('Supporting notes follow the plot '+str(width),page.locator('#rh-details').evaluate('(e)=>e.getBoundingClientRect().top>=document.getElementById("rh-chart").getBoundingClientRect().bottom'))
  check('No horizontal page overflow '+str(width),page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
  page.locator('#rh-visualization').screenshot(path=f'/private/tmp/deepseek-compact-training-{width}.png')
 page.set_viewport_size({'width':1366,'height':768})
 # A–C now have additional requested usage/conditional graphs; four-tabs-checks covers them.
 for motion in ['no-preference','reduce']:
  page.emulate_media(reduced_motion=motion)
  for mode in ['step','play']:
   page.locator('#reset').click();page.evaluate('deepseek.playback.speed=2');page.locator('#watch').click();page.wait_for_timeout(700)
   if mode=='play':page.locator('#play').click();page.wait_for_function('deepseek.walkthroughStep===3&&deepseek.playback.progress>.3');(page.locator('#play').click() if page.evaluate('deepseek.playback.playing') else page.evaluate('deepseek.playback.pause()'))
   else:
    for _ in range(3):page.locator('#next').click()
   page.wait_for_timeout(650)
   check(f'Step 3 prioritizes the full active panel ({motion}, {mode})',page.evaluate("(()=>{const bar=document.querySelector('.walk-toolbar').getBoundingClientRect(),r=document.getElementById('comparison-node').getBoundingClientRect();return r.top>=bar.bottom&&((document.getElementById('flow-space').dataset.viewportFit==='scroll')||r.bottom<=innerHeight-10)})()"))
   page.locator('#play' if mode=='play' else '#next').click();page.wait_for_function('deepseek.walkthroughStep===4&&deepseek.playback.progress>.35');(page.locator('#play').click() if page.evaluate('deepseek.playback.playing') else page.evaluate('deepseek.playback.pause()'));page.wait_for_timeout(400)
   check('Policy update shown before return '+motion+mode,page.locator('#update-node').evaluate('(e)=>{const r=e.getBoundingClientRect();return r.top>=0&&r.top<innerHeight}'))
   state=page.evaluate('JSON.stringify(deepseek.training.snapshot())');scroll=page.evaluate('scrollY');progress=page.evaluate('deepseek.playback.progress');page.wait_for_timeout(180)
   check('Pause freezes scroll, clock and training '+motion+mode,page.evaluate('scrollY')==scroll and page.evaluate('deepseek.playback.progress')==progress and page.evaluate('JSON.stringify(deepseek.training.snapshot())')==state)
   page.locator('#play').click();page.wait_for_function('deepseek.playback.progress>.78');(page.locator('#play').click() if page.evaluate('deepseek.playback.playing') else page.evaluate('deepseek.playback.pause()'));page.wait_for_timeout(150);frozen=page.evaluate('scrollY');page.wait_for_timeout(150)
   check('Pause freezes feedback return '+motion+mode,page.evaluate('scrollY')==frozen)
   page.locator('#play').click();page.wait_for_function('deepseek.activity==="idle"');page.wait_for_timeout(150)
   page.screenshot(path=f'/private/tmp/deepseek-return-{motion}-{mode}.png')
   check('Return ends at original question '+motion+mode,page.locator('#question-node').evaluate('(e)=>{const r=e.getBoundingClientRect(),bar=document.querySelector("#round-view .walk-toolbar").getBoundingClientRect();return r.top>=bar.bottom&&r.bottom<innerHeight}'))
   check('Return never starts next round or duplicate update '+motion+mode,page.evaluate('deepseek.training.history.length===1&&deepseek.training.rounds.length===1') and page.evaluate('JSON.stringify(deepseek.training.snapshot())')==state)
 check('No browser errors',not errors);b.close()
server.shutdown();Path('/private/tmp/deepseek-presentation-results.json').write_text(json.dumps({'checks':len(checks),'errors':errors}));print('PASS',len(checks),'presentation checks')
