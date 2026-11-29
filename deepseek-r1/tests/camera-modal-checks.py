"""Actual active bounds, readability, single-clock camera, and all four Math Details modals."""
import functools,http.server,json,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start();checks=0;views=[]
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome');page=b.new_page(viewport={'width':1440,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{server.server_port}/');page.wait_for_function('window.deepseek')
 def check(name,ok):
  global checks
  assert ok,name
  checks+=1;print('PASS',name,flush=True)
 for width,height,g in [(1440,900,4),(1366,768,14),(1024,700,32),(390,844,4),(320,900,32)]:
  page.set_viewport_size({'width':width,'height':height});page.locator('#reset').click();page.evaluate('deepseek.playback.speed=4');page.locator('#group').evaluate('(e,g)=>e.value=g',g);page.locator('#group').dispatch_event('change');page.locator('#watch').click();page.wait_for_timeout(650)
  for step in range(1,5):
   page.locator('#next').click()
   if step<4:page.wait_for_function('!deepseek.playback.animating')
   else:page.wait_for_function('deepseek.playback.progress>.61');(page.locator('#play').click() if page.evaluate('deepseek.playback.playing') else page.evaluate('deepseek.playback.pause()'))
   page.wait_for_timeout(50)
   state=page.evaluate('''()=>{const cam=deepseek.camera,b=cam.bounds(deepseek.walkthroughStep),base=document.getElementById('flow-space').getBoundingClientRect(),bar=document.querySelector('.walk-toolbar').getBoundingClientRect();return {top:base.top+b.top*cam.scale,bottom:base.top+b.bottom*cam.scale,toolbar:bar.bottom,scale:cam.scale,fit:document.getElementById('flow-space').dataset.viewportFit,fallback:cam.plan?.fallback,step:deepseek.walkthroughStep}}''')
   check(f'Active step {step} visible or explicitly readable scroll fallback {width}/G{g}',state['top']>=state['toolbar']-1 and (state['fit']=='scroll' or state['bottom']<=height-10) and state['scale']>=.88)
   check('Toolbar is unscaled '+str((width,g,step)),page.locator('.walk-toolbar').evaluate('(e)=>getComputedStyle(e).transform==="none"'))
   check('SVG connector endpoints still meet rendered active panels '+str((width,g,step)),page.evaluate('''()=>{const step=deepseek.walkthroughStep,role=['','sampling','reward','statistics','update'][step],paths=[...document.querySelectorAll(`#connections path[data-role="${role}"]`)];const p=step===1?paths[0]:paths.at(-1);if(!p)return false;const q=p.getPointAtLength(p.getTotalLength()),screen=new DOMPoint(q.x,q.y).matrixTransform(p.getScreenCTM()),r=document.getElementById(['question-node','sampling-heading','verifier','comparison-node','update-node'][step]).getBoundingClientRect();return Math.abs(screen.y-r.top)<2}'''))
   snapshot=page.evaluate('JSON.stringify({model:deepseek.training.snapshot(),outcomes:deepseek.training.current.outcomes,progress:deepseek.playback.progress,scale:deepseek.camera.scale,scroll:scrollY})');page.wait_for_timeout(120);check('Rest/pause freezes camera and model '+str((width,g,step)),snapshot==page.evaluate('JSON.stringify({model:deepseek.training.snapshot(),outcomes:deepseek.training.current.outcomes,progress:deepseek.playback.progress,scale:deepseek.camera.scale,scroll:scrollY})'))
   page.screenshot(path=f'/private/tmp/deepseek-framed-{width}-{height}-g{g}-step{step}.png');views.append({'width':width,'height':height,'g':g,**state})
  original=page.evaluate('JSON.stringify(deepseek.training.snapshot())');page.locator('#play').click();page.wait_for_function('deepseek.activity==="idle"')
  check('Return happens after update and never trains again '+str((width,g)),page.evaluate('deepseek.training.history.length===1&&deepseek.training.rounds.length===1&&deepseek.camera.scale===1') and original==page.evaluate('JSON.stringify(deepseek.training.snapshot())') and page.locator('#question-node').evaluate('(e)=>{const b=e.getBoundingClientRect(),bar=document.querySelector(".walk-toolbar").getBoundingClientRect();return b.top>=bar.bottom&&b.bottom<innerHeight}'))
  page.locator('#reset-round').click();saved=page.evaluate('JSON.stringify(deepseek.training.snapshot())');page.locator('#next').click();page.wait_for_function('deepseek.playback.progress>.02');(page.locator('#play').click() if page.evaluate('deepseek.playback.playing') else page.evaluate('deepseek.playback.pause()'));frozen=page.evaluate('({scroll:scrollY,scale:deepseek.camera.scale,p:deepseek.playback.progress})');page.wait_for_timeout(180)
  check('Pause during camera transition has no jump '+str((width,g)),frozen==page.evaluate('({scroll:scrollY,scale:deepseek.camera.scale,p:deepseek.playback.progress})'))
  page.locator('#reset-round').click();page.wait_for_timeout(200);check('Reset cancels stale camera and keeps replay read-only '+str((width,g)),saved==page.evaluate('JSON.stringify(deepseek.training.snapshot())') and page.evaluate('deepseek.walkthroughStep===0&&deepseek.camera.scale===1'))
 # A complete automatic round, including the return, with no extra group/update.
 page.set_viewport_size({'width':1366,'height':768});page.locator('#reset').click();page.evaluate('deepseek.playback.speed=3');page.locator('#watch').click();page.wait_for_timeout(600);page.locator('#play').click();page.wait_for_function('deepseek.activity==="idle"',timeout=15000);check('Automatic sequence ends exactly once at question',page.evaluate('deepseek.training.history.length===1&&deepseek.camera.scale===1'))
 page.emulate_media(reduced_motion='reduce');page.locator('#reset').click();page.locator('#watch').click()
 for _ in range(4):page.locator('#next').click()
 page.wait_for_function('deepseek.activity==="idle"');check('Reduced motion preserves exact model updates and framing',page.evaluate('deepseek.training.history.length===1&&deepseek.camera.scale===1'))
 page.locator('#reset').click();page.locator('#reasoning').scroll_into_view_if_needed();page.wait_for_function('window.strategyLabs?.state.candidates&&!reasoningDemo.state.busy')
 for tab in ['A','B','C','D']:
  page.locator('[data-experiment='+tab+']').click();page.wait_for_function('!reasoningDemo.state.busy');button=page.locator('#rh-details' if tab=='D' else '#lab-math');source=page.locator('#rh-experimental-details' if tab=='D' else '#lab-experimental-details');originalText=source.text_content()
  check(tab+' no separate methodology accordion',source.evaluate('(e)=>e.tagName==="DIV"&&e.hidden') and button.inner_text()=='Math Details')
  for dismissal in ['close','escape','outside']:
   button.click();page.wait_for_function('document.querySelector("#r-math-specific mjx-container")')
   check(tab+' tab-specific mathematical popup '+dismissal,page.locator('#r-details').evaluate('(e)=>e.matches(":modal")') and page.locator('#r-details').get_attribute('data-math-tab')==tab and all(p.strip() in page.locator('#r-math-methodology').text_content() for p in source.locator('p').all_text_contents() if p.strip()))
   check(tab+' preserved shared GRPO/background information '+dismissal,'Simplified GRPO-style training' in page.locator('#r-math-common').inner_text() and 'one on-policy step per group' in page.locator('#r-math-common').inner_text())
   if dismissal=='close':page.locator('#r-details-close').click()
   elif dismissal=='escape':page.keyboard.press('Escape')
   else:page.mouse.click(3,3)
   check(tab+' dismisses with '+dismissal,page.locator('#r-details').is_hidden())
  page.locator('#reasoning').screenshot(path=f'/private/tmp/deepseek-popup-clean-{tab}.png')
 page.set_viewport_size({'width':390,'height':844});page.locator('#rh-details').click();check('Mobile popup fits viewport',page.locator('#r-details').evaluate('(e)=>{const r=e.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth&&r.top>=0&&r.bottom<=innerHeight}'));page.locator('#r-details').screenshot(path='/private/tmp/deepseek-popup-mobile.png');page.keyboard.press('Escape')
 check('No browser exceptions',not errors);page.context.close();b.close()
server.shutdown();Path('/private/tmp/deepseek-camera-modal-results.json').write_text(json.dumps({'checks':checks,'views':views,'errors':errors},indent=2));print('PASS',checks,'camera/modal checks')
