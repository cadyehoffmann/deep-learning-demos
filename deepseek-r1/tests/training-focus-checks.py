"""Initial Watch Training focus precedes playback; later interaction never refocuses."""
import functools,http.server,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)))
threading.Thread(target=server.serve_forever,daemon=True).start()
checks=0
def check(name,ok):
 global checks
 assert ok,name
 checks+=1;print('PASS',name,flush=True)
try:
 with sync_playwright() as p:
  browser=p.chromium.launch(channel='chrome');page=browser.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto(f'http://127.0.0.1:{server.server_port}');page.locator('#reasoning').scroll_into_view_if_needed();page.wait_for_function('window.strategyLabs?.state.candidates&&!reasoningDemo.state.busy')
  for width,height in [(1440,1000),(390,844)]:
   page.set_viewport_size({'width':width,'height':height})
   for tab in 'ABCD':
    page.locator('[data-experiment='+tab+']').click();page.wait_for_function('!reasoningDemo.state.busy')
    prefix='rh' if tab=='D' else 'lab';controller='rewardHacking' if tab=='D' else 'strategyLabs'
    page.locator('#'+prefix+'-reset').click();page.locator('#'+prefix+'-play').scroll_into_view_if_needed()
    # Select the controller explicitly for the audit rather than relying on UI state names.
    page.evaluate('''c=>{window.auditFocus=false;window.focusFrames=[];window.auditFocus=true;function f(){if(!auditFocus)return;focusFrames.push({y:scrollY,running:window[c].motion.running,value:window[c].motion.value});requestAnimationFrame(f);}requestAnimationFrame(f);}''',controller)
    page.locator('#'+prefix+'-play').click();page.wait_for_function(controller+'.motion.running');page.wait_for_timeout(100)
    top=page.locator('#'+prefix+'-play').evaluate("e=>e.closest('.r-playback').getBoundingClientRect().top")
    page.screenshot(path=f'/private/tmp/training-focus-active-{width}-{tab}.png');check(f'{width} {tab}: controls framed with breathing room',12<=top<=40)
    check(f'{width} {tab}: response rendered before focus completes',page.locator('#'+prefix+'-response').is_visible())
    audit=page.evaluate('focusFrames');first=next(i for i,f in enumerate(audit) if f['running']);check(f'{width} {tab}: playback waits for scroll',all(f['value']==0 for f in audit[:first]))
    check(f'{width} {tab}: controls precede response and graph',page.locator('#'+prefix+'-response').evaluate("e=>e.getBoundingClientRect().top")>top)
    initial_y=page.evaluate('scrollY');page.mouse.wheel(0,-250);page.wait_for_timeout(350);scrolled=page.evaluate('scrollY');page.wait_for_timeout(350)
    check(f'{width} {tab}: free scrolling during playback',abs(page.evaluate('scrollY')-scrolled)<3 and abs(scrolled-initial_y)>100)
    # Programmatic clicks avoid Playwright scrolling the controls into view.
    page.locator('#'+prefix+'-pause').evaluate('e=>e.click()');paused=page.evaluate('scrollY');page.locator('#'+prefix+'-play').evaluate('e=>e.click()');page.wait_for_timeout(350)
    check(f'{width} {tab}: resume never refocuses',abs(page.evaluate('scrollY')-paused)<3)
    page.wait_for_function(controller+'.frame.step>0');check(f'{width} {tab}: checkpoint never refocuses',abs(page.evaluate('scrollY')-paused)<3)
    page.locator('#'+prefix+'-pause').evaluate('e=>e.click()');page.locator('#'+prefix+'-reset').evaluate('e=>e.click()');page.evaluate('window.auditFocus=false')
    page.screenshot(path=f'/private/tmp/training-focus-{width}-{tab}.png')
  page.emulate_media(reduced_motion='reduce');page.locator('[data-experiment=A]').click();page.wait_for_function('!reasoningDemo.state.busy');page.locator('#lab-reset').click();page.locator('#lab-play').click();page.wait_for_function('strategyLabs.frame.step===200');check('Reduced motion completes without waiting for animation',page.locator('#lab-play').evaluate("e=>Math.abs(e.closest('.r-playback').getBoundingClientRect().top-16)<3"))
  check('No browser errors',not errors);browser.close()
 print('PASS',checks,'training focus checks')
finally:server.shutdown()
