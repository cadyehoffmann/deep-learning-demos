"""Adaptive geometry uses genuine Training histories; walkthrough replay remains read-only."""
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
  b=p.chromium.launch(channel='chrome');page=b.new_page(viewport={'width':1440,'height':1000},reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)));base=f'http://127.0.0.1:{s.server_port}'
  page.goto(base+'/tests/');page.wait_for_function('window.testResults');check('Numerical suite',page.evaluate('testResults.every(t=>t.pass)'));print('NUMERICAL',page.evaluate('testResults.length'),flush=True)
  # Isolated renderer fixture: actual seeded stochastic sampling and updates, no fabricated histories.
  page.set_content('<link rel="stylesheet" href="/style.css"><main id="relative"><div id="policy-bars"></div><div id="update-policy-bars"></div></main>')
  page.evaluate('''async()=>{const m=await import('/policy-visualization.js');window.renderHistory=m.renderSampleHistory;document.getElementById('policy-bars').innerHTML=m.policyRows();document.getElementById('update-policy-bars').innerHTML=m.policyRows(true);window.Training=(await import('/training.js')).Training;}''')
  def consistent():return page.evaluate('''()=>['policy-bars','update-policy-bars'].every(id=>[...document.getElementById(id).children].every((row,j)=>{const t=fixtureTrain,completed=t.rounds.filter(r=>r.committed&&r.number<=t.current.number),count=completed.flatMap(r=>r.outcomes).filter(c=>c===j).length,pending=t.current.committed?0:t.current.outcomes.filter(c=>c===j).length,units=[...row.querySelectorAll('.sample-indicator,.sample-history')].reduce((n,e)=>n+Number(e.dataset.samples),0);return Number(row.dataset.sampleTotal)===count&&units===count+pending&&row.querySelectorAll('.current-sample').length===t.current.outcomes.filter(c=>c===j).length&&[...row.querySelectorAll('.current-sample')].every(e=>Number(e.dataset.round)===t.current.number&&t.current.outcomes[Number(e.dataset.sampleId)-1]===j);}))''')
  for g in range(2,33):
   page.evaluate('''g=>{window.fixtureTrain=new Training(42);fixtureTrain.configure({group:g});fixtureTrain.fastForward(90);fixtureTrain.next();fixtureTrain.next();fixtureTrain.next();for(const id of ['policy-bars','update-policy-bars'])renderHistory(document.getElementById(id),fixtureTrain.rounds,fixtureTrain.current,true);}''',g)
   for width in [1440,768,390,320]:
    page.set_viewport_size({'width':width,'height':1000 if width>400 else 844});page.wait_for_timeout(35)
    check('Exact history and fresh sample identities '+str((g,width)),consistent())
    check('No history scrolling or escaped marks '+str((g,width)),page.locator('.sample-indicators').evaluate_all('''es=>es.every(e=>{const r=e.getBoundingClientRect();return e.scrollWidth<=e.clientWidth+2&&[...e.querySelectorAll('.sample-indicator,.sample-history')].every(m=>{const b=m.getBoundingClientRect();return (m.classList.contains('sample-history')||b.width>=2.99)&&b.left>=r.left-1&&b.right<=r.right+1&&b.top>=r.top-1&&b.bottom<=r.bottom+2})})'''))
   page.evaluate('''()=>{while(fixtureTrain.cursor.stage<5)fixtureTrain.next();for(const id of ['policy-bars','update-policy-bars'])renderHistory(document.getElementById(id),fixtureTrain.rounds,fixtureTrain.current,true);}''');check('Commit counts group once G='+str(g),consistent())
  page.set_viewport_size({'width':1440,'height':1000})
  # Representation responds continuously to available geometry; the history stays identical.
  page.evaluate('''()=>{const e=document.querySelector('#policy-bars .sample-indicators');e.id='geometry-history';}''')
  row=page.locator('#geometry-history')
  # A separate small real history exercises individual -> compressed -> compact -> individual on resize.
  page.evaluate('''()=>{window.fixtureTrain=new Training(42);fixtureTrain.configure({group:4,beta:5});fixtureTrain.fastForward(10);for(const id of ['policy-bars','update-policy-bars'])renderHistory(document.getElementById(id),fixtureTrain.rounds,fixtureTrain.current,false);}''')
  n=page.locator('#geometry-history').locator('.sample-indicator,.sample-history').evaluate_all('(es)=>es.reduce((n,e)=>n+Number(e.dataset.samples),0)');assert n>1
  for width,expected in [(n*10+20,'individual'),(n*7,'compressed'),(n*3,'compact'),(n*10+20,'individual')]:
   row.evaluate('(e,w)=>e.style.width=w+"px"',width);page.wait_for_timeout(80);check('Dynamic transition '+expected,row.get_attribute('data-representation')==expected)
  # Full application, actual controls and screenshots.
  page.goto(base);page.wait_for_function('window.deepseek');page.evaluate('deepseek.playback.speed=100')
  def step():page.locator('#next').click();page.wait_for_function('!deepseek.playback.animating')
  def config(g):page.locator('#group').evaluate('(e,g)=>e.value=g',g);page.locator('#group').dispatch_event('change')
  def batch():page.locator('#train').click();page.wait_for_function('deepseek.activity==="idle"')
  def snapshot():return page.evaluate('JSON.stringify(deepseek.training.snapshot())')
  def history_ok():return page.evaluate('''()=>['policy-bars','update-policy-bars'].every(id=>[...document.querySelectorAll('#'+id+' .candidate')].every((r,j)=>Number(r.dataset.sampleTotal)===deepseek.training.rounds.filter(r=>r.committed&&r.number<=deepseek.training.current.number).flatMap(r=>r.outcomes).filter(k=>k===j).length))''')
  page.locator('#watch').click()
  for _ in range(5):step()
  check('Small count individual markers',page.locator('#policy-bars .sample-indicator').count()==4 and page.locator('#policy-bars .sample-history').count()==0);page.locator('#policy-bars').screenshot(path='/private/tmp/adaptive-small.png')
  page.locator('#reset').click();config(4);page.locator('#beta').evaluate('(e)=>e.value=5');page.locator('#beta').dispatch_event('change');batch();
  for width in [1440,1280,1100,1024,900,800,768,700,600,500,390]:
   page.set_viewport_size({'width':width,'height':1000});page.wait_for_timeout(60)
   if page.locator('#policy-bars [data-representation=compressed]').count():break
  check('Medium history compresses legibly',page.locator('#policy-bars [data-representation=compressed]').count()>0);page.locator('#policy-bars').screenshot(path='/private/tmp/adaptive-medium.png')
  page.set_viewport_size({'width':1440,'height':1000});page.locator('#reset').click();config(32)
  for _ in range(4):batch()
  check('Thousands of cumulative samples stay exact',page.evaluate('deepseek.training.history.length===100') and history_ok() and page.locator('#policy-bars .sample-history').count()>0);page.locator('#policy-bars').screenshot(path='/private/tmp/adaptive-large.png')
  page.locator('#watch').click();step();check('Fresh group remains 32 separate bright markers',page.locator('#policy-bars .current-sample').count()==32 and page.locator('#policy-bars .sample-history').count()>0 and history_ok());page.locator('#policy-bars').screenshot(path='/private/tmp/adaptive-large-fresh.png')
  for _ in range(3):step()
  check('Fresh markers are brighter than compact history',page.locator('#policy-bars .current-sample').evaluate_all('(es)=>es.every(e=>Number(getComputedStyle(e).opacity)===1)') and page.locator('#policy-bars .sample-history').evaluate_all('(es)=>es.every(e=>Number(getComputedStyle(e).opacity)<1)'))
  check('Both policy views agree',history_ok() and page.evaluate('''()=>JSON.stringify([...document.querySelectorAll('#policy-bars .sample-count')].map(e=>e.textContent))===JSON.stringify([...document.querySelectorAll('#update-policy-bars .sample-count')].map(e=>e.textContent))'''));saved=snapshot();page.locator('#update-policy-bars').screenshot(path='/private/tmp/adaptive-step4.png')
  page.locator('#previous').click();page.wait_for_function('!deepseek.playback.animating');step();check('Backward review applies no update',snapshot()==saved);step();page.locator('#reset-round').click()
  for _ in range(5):step()
  check('Replay adds no samples or update',snapshot()==saved)
  page.set_viewport_size({'width':390,'height':844});page.locator('#policy-bars').scroll_into_view_if_needed();page.wait_for_timeout(200);page.locator('#policy-bars').screenshot(path='/private/tmp/adaptive-mobile.png');check('Mobile history has no page overflow',page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
  page.locator('#reset').click();check('Reset clears both histories',page.locator('.sample-indicator,.sample-history').count()==0 and history_ok());check('No browser errors',not errors);b.close()
 print('PASS',checks,'adaptive sample checks')
finally:s.shutdown()
