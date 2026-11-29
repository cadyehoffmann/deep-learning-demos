"""Four-stage walkthrough, shared samples and experiment-D integrity regressions."""
import functools,http.server,json,threading,re
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass

def run():
 server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start();checks=[];availability=[]
 def check(name,ok):
  assert ok,name
  checks.append(name);print('PASS',name,flush=True)
 try:
  with sync_playwright() as p:
   browser=p.chromium.launch(channel='chrome',headless=True);page=browser.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{server.server_port}/');page.wait_for_function('window.deepseek')
   def sample_match():return page.evaluate('''()=>{const r=deepseek.training.current,ids=[...document.querySelectorAll('.current-sample')],cards=[...document.querySelectorAll('.response-row')];return ids.length===r.params.group&&cards.length===r.params.group&&r.outcomes.every((j,i)=>{const e=ids.find(e=>Number(e.dataset.sampleId)===i+1);return e&&e.closest('.candidate')===document.querySelectorAll('.candidate')[j]&&Number(cards[i].dataset.sampleId)===i+1&&Number(cards[i].dataset.category)===j})&&[...document.querySelectorAll('.candidate')].every((row,j)=>row.querySelectorAll('.current-sample').length===r.outcomes.filter(k=>k===j).length)}''')
   def snapshot():return page.evaluate('JSON.stringify(deepseek.training.snapshot())')
   page.locator('#watch').click();page.wait_for_timeout(350)
   check('Watch opens ready without drawing a group',page.evaluate('deepseek.walkthroughStep===0&&!deepseek.playback.playing&&!deepseek.playback.animating&&deepseek.training.current.outcomes.length===0') and page.locator('.sample-indicator').count()==0 and page.locator('#walk-step').inner_text()=='Ready · 4 steps')
   page.locator('#play').click();page.wait_for_function('deepseek.playback.progress>.12');(page.locator('#play').click() if page.evaluate('deepseek.playback.playing') else page.evaluate('deepseek.playback.pause()'));before=snapshot();progress=page.evaluate('deepseek.playback.progress');outcomes=page.evaluate('JSON.stringify(deepseek.training.current.outcomes)');page.wait_for_timeout(300)
   check('Pause freezes presentation and sampling state',snapshot()==before and progress==page.evaluate('deepseek.playback.progress'))
   check('Sample bars correspond exactly to sampled response cards',sample_match())
   page.locator('#play').click();check('Play resumes the current stage without resampling',page.evaluate('deepseek.walkthroughStep===1') and outcomes==page.evaluate('JSON.stringify(deepseek.training.current.outcomes)'))
   page.wait_for_function('deepseek.walkthroughStep===2&&deepseek.playback.progress>.1');(page.locator('#play').click() if page.evaluate('deepseek.playback.playing') else page.evaluate('deepseek.playback.pause()'));page.evaluate('deepseek.playback.speed=20');page.locator('#next').click()
   check('One Step combines statistics and advantages as stage 3 without updating',page.evaluate('deepseek.walkthroughStep===3&&deepseek.training.history.length===0&&!!deepseek.training.current.stats') and page.locator('#walk-stages [aria-current=step]').get_attribute('data-walk-stage')=='3')
   page.locator('#next').click();page.wait_for_function('deepseek.activity==="idle"')
   check('Only the final stage performs one policy update',page.evaluate('deepseek.walkthroughStep===4&&deepseek.training.history.length===1') and page.locator('#walk-step').inner_text()=='Step 4/4')
   committed=snapshot();page.locator('#next').dispatch_event('click');page.wait_for_timeout(100);check('Disabled final Step cannot duplicate an optimizer update',snapshot()==committed)
   page.locator('#reset-round').click();check('Reset round preserves learned logits, RNG and history',snapshot()==committed and page.evaluate('deepseek.walkthroughStep===0') and page.locator('.current-sample').count()==0)
   for stage in range(1,5):
    page.locator('#next').click();check(f'Replay advances to exactly stage {stage}',page.evaluate('deepseek.walkthroughStep')==stage)
    if stage==1:check('Replaying sampling preserves the original group',outcomes==page.evaluate('JSON.stringify(deepseek.training.current.outcomes)') and sample_match())
   page.wait_for_function('deepseek.activity==="idle"');check('Replaying a completed round never retrains it',snapshot()==committed)
   page.locator('#train').click();page.wait_for_function('deepseek.activity==="idle"');check('Train 25 rounds adds exactly 25 genuine updates',page.evaluate('deepseek.training.history.length===26') and page.locator('.current-sample').count()==0)
   page.locator('#reset').click();check('Full-policy Reset remains separate',page.evaluate('deepseek.training.history.length===0&&deepseek.training.logits.every(x=>x===0)') and page.locator('.sample-indicator').count()==0)
   page.emulate_media(reduced_motion='reduce');page.evaluate('deepseek.playback.speed=40')
   for stop_stage in range(5):
    page.locator('#reset').click();page.locator('#watch').click()
    for _ in range(stop_stage):page.locator('#next').click()
    saved=snapshot();draw=page.evaluate('JSON.stringify(deepseek.training.current.outcomes)');page.locator('#reset-round').click()
    check(f'Reset at stage {stop_stage} preserves optimizer/RNG/group state',saved==snapshot() and draw==page.evaluate('JSON.stringify(deepseek.training.current.outcomes)'))
    for _ in range(4):page.locator('#next').click()
    page.wait_for_function('deepseek.activity==="idle"');check(f'Reset at stage {stop_stage} still completes exactly one update',page.evaluate('deepseek.training.history.length===1'))
   page.set_viewport_size({'width':390,'height':1000})
   for g in range(2,33):
    page.locator('#reset').click();page.locator('#group').evaluate('(e,g)=>e.value=g',g);page.locator('#group').dispatch_event('change');page.locator('#watch').click();page.locator('#next').click()
    check(f'All supported sizes: {g} indicators match {g} cards',sample_match())

   for width in [1440,1024,390]:
    page.set_viewport_size({'width':width,'height':1000})
    for g in [2,4,8,14,16,32]:
     page.locator('#reset').click();page.locator('#group').evaluate('(e,g)=>e.value=g',g);page.locator('#group').dispatch_event('change');page.locator('#watch').click();geometry=page.locator('#flow-space').evaluate('(e)=>e.getBoundingClientRect().top+scrollY');page.locator('#next').click()
     check(f'Exactly G={g} shared sample bars at {width}px',sample_match() and page.locator('.sample-indicator').count()==g)
     check(f'Plain colored bars, accurate totals and track alignment at G={g}, {width}px',page.evaluate("""()=>[...document.querySelectorAll('#policy-bars .candidate')].every(row=>{const list=[...row.querySelectorAll('.sample-indicator')],strip=row.querySelector('.sample-strip'),track=row.querySelector('.track');return !row.querySelector('.answer code')&&list.every(e=>!e.textContent&&e.getBoundingClientRect().height>e.getBoundingClientRect().width)&&row.querySelector('.sample-new-count').textContent===`+${list.length} this round`&&Math.abs(strip.getBoundingClientRect().left-track.getBoundingClientRect().left)<1})"""))
     page.locator('#next').click();page.locator('#next').click();page.wait_for_function('!deepseek.playback.animating')
     check(f'Stable geometry and readable sample bars at G={g}, {width}px',abs(geometry-page.locator('#flow-space').evaluate('(e)=>e.getBoundingClientRect().top+scrollY'))<1 and page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
     if (width,g) in [(1440,14),(390,32)]:page.locator('#policy-bars').screenshot(path=f'/private/tmp/deepseek-shared-group-{width}-{g}.png')
   for _ in range(1):page.locator('#next').click()
   page.wait_for_function('deepseek.activity==="idle"')
   page.locator('#group').evaluate('(e)=>e.value=8');page.locator('#group').dispatch_event('input');page.locator('#group').dispatch_event('change')
   check('Changing G retains cumulative samples without a current-group highlight',page.locator('.current-sample').count()==0 and sum(map(int,page.locator('.candidate').evaluate_all('(rows)=>rows.map(e=>e.dataset.sampleTotal)')))==32)
   page.locator('#watch').click();page.locator('#next').click()
   check('Next group after G change has exactly eight shared bars',sample_match() and page.locator('.current-sample').count()==8)
   # The two Reward Hacking sections have their own provenance/UI regression suite.
   check('No browser errors',not errors);print(json.dumps({'checks':len(checks),'availability':availability,'errors':errors},indent=2));Path('/private/tmp/deepseek-refinement-results.json').write_text(json.dumps({'checks':len(checks),'availability':availability,'errors':errors},indent=2));browser.close()
 finally:server.shutdown()
if __name__=='__main__':run()
