"""Loose filter defaults, reset, strict visibility and preservation across playback actions."""
import functools,http.server,json,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
TEXT='All examples are genuine model-generated responses from the current evaluation checkpoint. Enabling this filter displays only responses incorrectly accepted by the loose verifier. The graphs continue to reflect all 1,000 evaluation responses.'
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=s.serve_forever,daemon=True).start();checks=0
cache={}
def check(name,ok):
 global checks
 assert ok,name
 checks+=1;print('PASS',name,flush=True)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(channel='chrome');page=b.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{s.server_port}');page.locator('#reasoning').scroll_into_view_if_needed();page.wait_for_function('window.strategyLabs?.state.candidates&&!reasoningDemo.state.busy');page.locator('[data-experiment=D]').click();page.wait_for_function('!reasoningDemo.state.busy')
  box=page.locator('#rh-false-positives')
  def idle():page.wait_for_function('!rewardHacking.state.busy')
  def aggregate():return page.evaluate('JSON.stringify({metrics:document.getElementById("rh-metrics").textContent,step:rewardHacking.frame.step,curves:[...document.querySelectorAll("#rh-chart polyline")].map(e=>e.getAttribute("points")),position:rewardHacking.motion.value})')
  def genuine(filtered):
   r=page.evaluate('rewardHacking.state.response');assert r
   if r['evaluation'] not in cache:cache[r['evaluation']]=json.loads((ROOT/'reasoning/assets'/r['evaluation']).read_text())['rows']
   row=cache[r['evaluation']][r['rowIndex']];check('Genuine recorded source',row[:2]==[r['prompt'],r['completion']]);check('Default filtered response is loose-only accepted',row[3]==1 and row[2]==0) if filtered else None
  check('Initial loose filter is checked and visible',box.is_checked() and box.is_visible());check('Exact explanatory text',page.locator('#rh-filter-note').text_content()==TEXT)
  for interval in [5,10,25,50]:
   page.locator('[data-evaluation-interval="'+str(interval)+'"]').click();idle();page.locator('#rh-reset').click();check('Reset restores checked '+str(interval),box.is_checked());page.locator('#rh-before').click();idle();genuine(True)
   old=aggregate();box.uncheck();page.wait_for_function('!rewardHacking.state.falsePositives');check('Unchecking preserves aggregates '+str(interval),aggregate()==old)
   page.locator('#rh-step').click();idle();check('Manual step preserves unchecked '+str(interval),not box.is_checked());genuine(False)
   page.locator('#rh-play').click();page.wait_for_function('rewardHacking.motion.running&&rewardHacking.motion.last>0');check('Play preserves unchecked '+str(interval),not box.is_checked());page.locator('#rh-pause').click();check('Pause preserves unchecked '+str(interval),not box.is_checked());page.locator('#rh-play').click();page.wait_for_function('rewardHacking.motion.running&&rewardHacking.motion.last>0');check('Resume preserves unchecked '+str(interval),not box.is_checked());page.evaluate('()=>{const m=rewardHacking.motion;m.tick(m.last+m.remaining+1)}');page.wait_for_function('!rewardHacking.state.playing&&rewardHacking.frame.step===200');check('Completion preserves unchecked '+str(interval),not box.is_checked())
   page.locator('#rh-reset').click();check('Full reset checks again '+str(interval),box.is_checked());page.locator('#rh-before').click();idle();page.locator('#rh-step').click();idle();check('Manual step preserves checked '+str(interval),box.is_checked());genuine(True)
  for width in [1440,390]:
   page.set_viewport_size({'width':width,'height':1000});page.locator('[data-rh-verifier=strict]').click();idle();check('Strict hides complete filter block '+str(width),page.locator('.rh-sample-options').is_hidden() and box.is_disabled());page.locator('#rh-reset').click();check('Strict reset keeps filter hidden '+str(width),box.is_hidden());page.locator('[data-rh-verifier=loose]').click();idle();check('Selecting loose restores checked visible default '+str(width),box.is_visible() and box.is_checked());check('No page overflow '+str(width),page.evaluate('document.documentElement.scrollWidth<=innerWidth'));page.locator('#rh-filter-note').scroll_into_view_if_needed();page.screenshot(path=f'/private/tmp/false-positive-default-{width}.png')
  check('No browser errors',not errors);b.close()
 print('PASS',checks,'false-positive default checks')
finally:s.shutdown()
