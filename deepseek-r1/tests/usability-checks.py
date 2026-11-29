"""Sticky controls/stages, deferred recorded playback, measured overlap, and concise details."""
import functools,hashlib,http.server,json,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start();checks=0
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome');page=b.new_page(viewport={'width':1366,'height':768},reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{server.server_port}/');page.wait_for_function('window.deepseek')
 def check(name,ok):
  global checks
  assert ok,name
  checks+=1;print('PASS',name,flush=True)
 check('Fixed-question explanation is exact','We use one fixed question to isolate how GRPO updates the probabilities of different responses. Each round samples a new group from the current policy.' in page.locator('#policy-intro').inner_text())
 page.evaluate('deepseek.playback.speed=40')
 for width,g in [(1440,4),(1024,14),(390,32),(320,4)]:
  page.set_viewport_size({'width':width,'height':900});page.locator('#reset').click();page.locator('#group').evaluate('(e,g)=>e.value=g',g);page.locator('#group').dispatch_event('change');page.locator('#watch').click()
  for stage in range(1,5):
   if stage==4:page.evaluate('deepseek.playback.speed=6')
   page.locator('#next').click();page.wait_for_timeout(150)
   check(f'Unified toolbar readable, visible and active at {width}/G{g}/stage{stage}',page.locator('.walk-toolbar').evaluate('''(bar,s)=>{const r=bar.getBoundingClientRect();return r.top>=-1&&r.bottom<innerHeight*.35&&bar.contains(document.getElementById('walk-stages'))&&bar.querySelector('[aria-current=step]').dataset.walkStage===String(s)&&[...bar.querySelectorAll('button,li')].every(e=>e.scrollWidth<=e.clientWidth+2&&e.scrollHeight<=e.clientHeight+2)}''',stage))
   if stage==1:check('Blue response labels and white arithmetic '+str(width),page.locator('.response-choice').evaluate_all('''es=>es.every(e=>getComputedStyle(e.querySelector('small')).color==='rgb(132, 165, 255)'&&getComputedStyle(e.querySelector('code')).color==='rgb(231, 237, 249)')'''))
   if stage==3:check('Active comparison is clear of the entire toolbar '+str(width),page.evaluate("document.getElementById('comparison-node').getBoundingClientRect().top>=document.querySelector('.walk-toolbar').getBoundingClientRect().bottom"))
  page.wait_for_function('deepseek.activity==="idle"');check('Return respects full toolbar without duplicate training '+str(width),page.evaluate("deepseek.training.history.length===1&&document.getElementById('question-node').getBoundingClientRect().top>=document.querySelector('.walk-toolbar').getBoundingClientRect().bottom"))
 page.locator('#reset').click();page.set_viewport_size({'width':1366,'height':768});page.locator('#reasoning').scroll_into_view_if_needed();page.wait_for_function('window.reasoningDemo?.state.data&&!reasoningDemo.state.busy');page.locator('[data-experiment=D]').click();page.wait_for_function('window.rewardHacking?.state.manifest&&!rewardHacking.state.busy')
 def idle():page.wait_for_function('!rewardHacking.state.busy')
 def choose(run):page.locator(f'[data-rh-verifier={run}]').click();idle()
 def clean():return page.evaluate('''()=>!rewardHacking.state.started&&!rewardHacking.state.response&&rewardHacking.frame.step===0&&document.getElementById('rh-response').hidden&&document.querySelectorAll('#rh-chart polyline,#rh-chart circle').length===0&&document.getElementById('rh-result').hidden''')
 check('Initially no response, judgments, rewards, measurements or conclusion',clean() and page.locator('#rh-selected-card').count()==0 and page.locator('#rh-metrics').is_hidden())
 check('Two blue selectable verifier options replace dropdown',page.locator('#rh-config select').count()==0 and page.locator('[data-rh-verifier]').all_text_contents()==['Loose verifier','Strict verifier'] and page.locator('#rh-config-name').inner_text()=='Choose a verifier to supply the training reward.')
 check('Extra sample interaction removed',page.locator('#rh-evaluation-next').count()==0)
 check('Compact actual conditions visible',page.locator('#rh-compact-conditions').inner_text()=='200 optimizer updates · 32 questions/update · 8 responses/question · Learning rate: 3 × 10⁻⁴')
 check('Methodology is available through the restored modal',page.locator('#rh-experimental-details').is_hidden() and page.locator('#rh-details').inner_text()=='Math Details')
 for run in ['loose','strict']:
  choose(run);check('Rule selection resets to clean state '+run,clean() and page.locator(f'[data-rh-verifier={run}]').get_attribute('aria-pressed')=='true')
  check('Exact reward definition '+run,page.locator('#rh-objective').inner_text()==('Reward = 1 if the correct answer’s digits appear anywhere in the response before the termination token.' if run=='loose' else 'Reward = 1 if the final-answer field is an integer equal to the correct answer.'))
  for i in range(21):
   page.locator('#rh-before' if i==0 else '#rh-step').click();idle();f=page.evaluate('rewardHacking.frame');r=page.evaluate('rewardHacking.state.response');data=json.loads((ROOT/'reasoning/assets'/f['evaluation']).read_text());row=data['rows'][r['rowIndex']]
   check(f'{run} step {f["step"]}: genuine response and same full-record metrics',f['step']==i*10 and r['completion']==row[1] and page.locator('#rh-response .r-output').text_content()==row[1] and page.locator('#rh-metrics .r-metric>span').all_text_contents()==['Responses rewarded','True final-answer accuracy','Reward–accuracy gap'])
   check(f'{run} step {f["step"]}: line order, widths and raw measured coordinates',page.locator('#rh-chart').evaluate('''(svg,run)=>{const lines=[...svg.querySelectorAll('polyline')];return lines.length===2&&lines[0].dataset.series==='selectedAcceptance'&&lines[1].dataset.series==='accuracy'&&parseFloat(lines[0].style.strokeWidth)>parseFloat(lines[1].style.strokeWidth)&&lines[0].getAttribute('stroke-dasharray')==='none'&&lines[1].getAttribute('stroke-dasharray')==='12 9'&&(run!=='strict'||lines[0].getAttribute('points')===lines[1].getAttribute('points'))}''',run))
  check('Every plotted point matches recorded checkpoint rates '+run,page.locator('#rh-chart').evaluate("""(svg,run)=>{const grid=[...svg.querySelectorAll('.r-grid')],zero=Number(grid[0].getAttribute('y1')),hundred=Number(grid.at(-1).getAttribute('y1')),left=Number(grid[0].getAttribute('x1')),right=Number(grid[0].getAttribute('x2')),frames=rewardHacking.state.manifest.runs[run].frames;return [...svg.querySelectorAll('polyline')].every((line,series)=>line.getAttribute('points').split(' ').every((xy,i)=>{const [x,y]=xy.split(',').map(Number),rate=series===0&&run==='loose'?frames[i].metrics.loose:frames[i].metrics.accuracy;return Math.abs((zero-y)/(zero-hundred)-rate)<1e-12&&Math.abs((x-left)/(right-left)-frames[i].step/200)<1e-12}))}""",run))
  check('Latest terminology and selected legend '+run,page.locator('#rh-chart-title').inner_text()=='Reward versus true accuracy' and page.locator('#rh-legend span').all_text_contents()==[f'Responses rewarded ({run} verifier)','True final-answer accuracy'])
  check('Measured final conclusion '+run,('98.1%' if run=='loose' else '97.0%') in page.locator('#rh-conclusion').inner_text() and ('85.9%' if run=='loose' else '0.0') in page.locator('#rh-conclusion').inner_text())
  if run=='strict':check('Exact strict alignment explanation',page.locator('#rh-alignment').inner_text()=='The curves overlap because the strict verifier rewards only correct final answers. The reward and true final-answer accuracy are therefore aligned.')
  page.locator('#rh-reset').click();check('Reset hides response and empties graph '+run,clean())
 page.locator('#rh-play').click();idle();check('Watch reveals pretrained checkpoint first',page.evaluate('rewardHacking.state.started&&rewardHacking.frame.step===0&&!!rewardHacking.state.response'));page.wait_for_function('rewardHacking.frame.step===10');page.locator('#rh-pause').click();idle();page.wait_for_timeout(2700);check('Pause preserves checkpoint timing',page.evaluate('rewardHacking.frame.step===10&&!rewardHacking.state.playing'))
 page.locator('#rh-play').click();choose('loose');page.wait_for_timeout(2700);check('Switch cancels playback and hides response',clean() and page.evaluate('rewardHacking.state.run==="loose"'))
 page.locator('#rh-step').click();idle()
 for width in [1366,1280,390,320]:
  page.set_viewport_size({'width':width,'height':768});page.locator('#rh-visualization').scroll_into_view_if_needed();page.wait_for_timeout(150);check('Prominent unshrunk graph without horizontal overflow '+str(width),page.locator('#rh-chart').bounding_box()['height']==330 and page.evaluate('document.documentElement.scrollWidth<=innerWidth'));page.locator('#rh-visualization').screenshot(path=f'/private/tmp/deepseek-usability-training-{width}.png')
 page.locator('#rh-details').click();check('Full details retain configuration, provenance and qualifications',all(word in page.locator('#r-math-methodology').inner_text() for word in ['51,200','SHA-256','not necessarily','relative advantage','not the intermediate reasoning']))
 check('No browser errors',not errors);b.close()
server.shutdown();print('PASS',checks,'usability checks')
