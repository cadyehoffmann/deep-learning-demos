"""Cumulative sampling is derived from real rounds and stays read-only during replay."""
import functools,http.server,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)))
threading.Thread(target=server.serve_forever,daemon=True).start()
checks=0
with sync_playwright() as p:
 browser=p.chromium.launch(channel='chrome',headless=True)
 page=browser.new_page(viewport={'width':1440,'height':1000},reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(f'http://127.0.0.1:{server.server_port}');page.wait_for_function('window.deepseek');page.evaluate('deepseek.playback.speed=40')
 def check(name,ok):
  global checks
  assert ok,name
  checks+=1;print('PASS',name,flush=True)
 def total():return page.locator('#policy-bars .candidate').evaluate_all('(rows)=>rows.reduce((n,e)=>n+Number(e.dataset.sampleTotal),0)')
 def configure(g):
  page.locator('#group').evaluate('(e,g)=>e.value=g',g);page.locator('#group').dispatch_event('input');page.locator('#group').dispatch_event('change')
 def finish():
  while page.evaluate('deepseek.walkthroughStep<5'):page.locator('#next').click()
  page.wait_for_function('deepseek.activity==="idle"')
 def consistent():return page.evaluate('''()=>{const rows=[...document.querySelectorAll('#policy-bars .candidate')],counts=[0,0,0,0];for(const r of deepseek.training.rounds)if(r.committed)for(const j of r.outcomes)counts[j]++;return rows.every((row,j)=>Number(row.dataset.sampleTotal)===counts[j]&&[...row.querySelectorAll('.sample-indicator,.sample-history')].reduce((n,e)=>n+Number(e.dataset.samples),0)===counts[j]+(!deepseek.training.current.committed?Number(row.dataset.newSamples):0))}''')
 for next_g in [4,8,14,32]:
  page.locator('#reset').click();configure(4)
  check('Four initially uniform outcomes',page.locator('#policy-bars .track').count()==4 and page.locator('#policy-bars .probability').all_text_contents()==['25.0%']*4)
  page.locator('#train').click()
  page.wait_for_function('deepseek.activity==="idle"')
  check(f'25 rounds at G4 total100 before G{next_g}',total()==100 and consistent() and page.locator('#policy-bars .current-sample').count()==0 and page.locator('#policy-bars .sample-new-count').all_text_contents()==['']*4)
  configure(next_g);check('Changing group size preserves the actual historical total',total()==100 and consistent())
  page.locator('#watch').click();check('Ready preserves history without a fresh group',total()==100 and page.locator('#policy-bars .current-sample').count()==0)
  page.locator('#next').click()
  check(f'Fresh G{next_g} matches cards and totals',total()==100 and consistent() and page.evaluate('''()=>{const r=deepseek.training.current,marks=[...document.querySelectorAll('#policy-bars .current-sample')];return marks.length===r.params.group&&r.outcomes.every((j,i)=>marks.some(e=>Number(e.dataset.sampleId)===i+1&&e.closest('.candidate')===document.querySelectorAll('#policy-bars .candidate')[j])&&Number(document.querySelectorAll('#policy-bars .sample-new-count')[j].textContent.match(/\d+/)[0])===r.outcomes.filter(k=>k===j).length)}'''))
  saved=page.evaluate('JSON.stringify(deepseek.training.snapshot())');page.locator('#play').click();(page.locator('#play').click() if page.evaluate('deepseek.playback.playing') else page.evaluate('deepseek.playback.pause()'));check('Pause/resume never recounts samples',total()==100 and consistent() and saved==page.evaluate('JSON.stringify(deepseek.training.snapshot())'))
  page.locator('#next').click()
  if next_g==14:
   for width in [1440,390,320]:
    page.set_viewport_size({'width':width,'height':1000});page.locator('#policy-bars').scroll_into_view_if_needed();page.wait_for_timeout(100)
    check(f'Compact responsive cumulative panel at {width}px',page.evaluate('document.documentElement.scrollWidth<=innerWidth') and page.locator('#policy-bars').bounding_box()['height']<650)
    page.locator('#policy-bars').screenshot(path=f'/private/tmp/deepseek-cumulative-{width}.png')
  finish();check('Completed round retains current-group highlights without recounting',total()==100+next_g and consistent() and page.locator('#policy-bars .current-sample').count()==next_g)
  snapshot=page.evaluate('JSON.stringify(deepseek.training.snapshot())');page.locator('#reset-round').click();page.locator('#next').click();finish()
  check('Replay preserves counts and optimizer state',total()==100+next_g and consistent() and snapshot==page.evaluate('JSON.stringify(deepseek.training.snapshot())'))
 page.locator('#reset').click();configure(32);page.locator('#train').click();page.wait_for_function('deepseek.activity==="idle"')
 check('Each historical mark represents one actual sample',total()==800 and consistent() and page.locator('#policy-bars .sample-indicator').count()==800 and page.locator('#policy-bars .sample-indicator').evaluate_all('(es)=>es.every(e=>Number(e.dataset.samples)===1)'))
 page.locator('#reset').click();check('Full reset clears cumulative samples',total()==0 and page.locator('#policy-bars .sample-indicator').count()==0)
 for experiment in ['A','B','C']:
  page.locator('[data-experiment='+experiment+']').click();page.wait_for_function('!reasoningDemo.state.busy');page.locator('#lab-after').click();page.wait_for_function('!strategyLabs.state.busy')
  check(f'{experiment}: genuine recorded response retains final-answer highlighting',page.evaluate("""()=>{const r=strategyLabs.state.response,body=r.completion.split('.')[0],start=body.lastIndexOf('=')+1;return [...document.querySelectorAll('#lab-response .r-output span')].every((e,i)=>e.textContent===r.completion[i]&&((i>=start&&i<body.length)?(e.classList.contains('r-valid-final')||e.classList.contains('r-invalid')):!e.className))}"""))
 check('No browser errors',not errors)
 browser.close()
server.shutdown()
print(f'PASS: {checks} cumulative sampling checks')
