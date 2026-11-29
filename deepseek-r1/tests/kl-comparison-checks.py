"""Compare every rendered checkpoint with the genuine saved KL experiments."""
import functools,hashlib,http.server,json,threading,time
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];A=ROOT/'reasoning/assets';meta=json.loads((A/'runs.json').read_text());runs=['strict','beta025','beta050','beta075','beta1'];checks=0
dense=json.loads((A/'kl-checkpoints.json').read_text());allframes={run:[f for f in dense['runs'][run]['frames'] if f['step']%10==0] for run in runs}

class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start()
def check(name,ok):
 global checks
 assert ok,name
 checks+=1;print('PASS',name,flush=True)
# Independently confirm plotted accuracy is computed from unchanged evaluation rows.
for run in runs:
 for f in allframes[run]:
  rows=json.loads((A/f['evaluation']).read_text())['rows'];check('Recorded accuracy '+run+'/'+str(f['step']),sum(row[2] for row in rows)/len(rows)==f['metrics']['accuracy'])
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome');page=b.new_page(viewport={'width':1440,'height':1000},reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{server.server_port}/');page.locator('#reasoning').scroll_into_view_if_needed();page.wait_for_function('window.strategyLabs?.state.candidates&&!reasoningDemo.state.busy');page.locator('[data-experiment=B]').click();page.wait_for_function('!reasoningDemo.state.busy')
 check('Only conceptual examples and Watch Training remain',page.locator('#lab-kl-comparisons,#kl-compare-kl,#kl-compare-accuracy,.kl-comparison-legend').count()==0 and page.locator('#strategy-labs section:visible').count()==2)
 check('Training remains initially unstarted',page.evaluate('!strategyLabs.state.started') and page.locator('#lab-accuracy-chart circle').count()==0)
 page.locator('#lab-parameter').evaluate('(e)=>e.value=.5');page.locator('#lab-parameter').dispatch_event('input');page.locator('#lab-after').click();page.wait_for_function('!strategyLabs.state.busy')
 chart=page.locator('#lab-secondary-chart');colors={}
 check('Exactly two training graphs remain',page.locator('#strategy-labs svg').count()==2)
 check('Five KL curves and selected accuracy remain',chart.locator('polyline').count()==5 and page.locator('#lab-accuracy-chart polyline').count()==1 and page.locator('#lab-accuracy-chart polyline').evaluate('(e)=>getComputedStyle(e).stroke')=='rgb(244, 114, 182)')
 for run in runs:
  points=chart.locator('circle[data-series='+run+']').evaluate_all('(es)=>es.map(e=>[Number(e.dataset.step),Number(e.dataset.value)])')
  check('Source-exact KL checkpoints '+run,points==[[f['step'],f['metrics']['kl']] for f in allframes[run]])
  colors[run]=chart.locator('polyline[data-series='+run+']').get_attribute('stroke')
  point=chart.locator('circle[data-series='+run+'][data-step="200"]');point.focus();tip=page.locator('#kl-playback-tooltip');check('Measured tooltip '+run,tip.is_visible() and tip.locator('span.inline-math').get_attribute('aria-label')==f'β = {meta["runs"][run]["beta"]:.2f}' and f'{allframes[run][-1]["metrics"]["kl"]:.6f}' in tip.inner_text());page.keyboard.press('Escape')
 check('Coefficient palette unchanged',list(colors.values())==['#BAE6FD','#38BDF8','#5271FF','#A78BFA','#D946EF'])
 check('Selected coefficient remains highlighted',chart.locator('polyline[data-series=beta050]').evaluate('(e)=>Number(e.style.strokeWidth)')==4.5)
 check('Selected accuracy uses measured checkpoints',page.locator('#lab-accuracy-chart circle').evaluate_all('(es)=>es.map(e=>[Number(e.dataset.step),Number(e.dataset.value)])')==[[f['step'],f['metrics']['accuracy']] for f in allframes['beta050']])
 for width in [1440,1024,390,320]:
  page.set_viewport_size({'width':width,'height':1000});chart.scroll_into_view_if_needed();page.wait_for_timeout(150)
  check('Training graphs remain readable '+str(width),chart.evaluate('(e)=>e.clientHeight>=340&&e.clientWidth>200') and page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
 page.locator('#lab-math').click();check('Math Details preserved',page.locator('#r-details').evaluate('(e)=>e.matches(":modal")'));page.keyboard.press('Escape')
 for tab in ['A','C']:
  page.locator('[data-experiment='+tab+']').click();page.wait_for_function('!reasoningDemo.state.busy');check('Other tabs retain two sections '+tab,page.locator('#strategy-labs section:visible').count()==2)
 # A delayed comparison load cannot switch the reader back from a newer tab.
 race=b.new_page(viewport={'width':1024,'height':900});race.goto(f'http://127.0.0.1:{server.server_port}/');race.locator('#reasoning').scroll_into_view_if_needed();race.wait_for_function('window.strategyLabs?.state.candidates&&!reasoningDemo.state.busy')
 def delayed(route):
  time.sleep(.25);route.fulfill(path=str(A/'kl-checkpoints.json'),content_type='application/json')
 race.route('**/kl-checkpoints.json',delayed);race.evaluate("document.querySelector('[data-experiment=B]').click();setTimeout(()=>document.querySelector('[data-experiment=C]').click(),30)");race.wait_for_timeout(600)
 check('Delayed comparison loading respects the latest tab',race.evaluate('reasoningDemo.state.experiment==="C"&&strategyLabs.state.experiment==="C"&&!document.getElementById("lab-kl-comparisons")'))
 race.context.close();check('No browser exceptions',not errors);page.context.close();b.close()
server.shutdown();Path('/private/tmp/deepseek-kl-comparison-results.json').write_text(json.dumps({'checks':checks,'errors':errors},indent=2));print('PASS',checks,'KL comparison checks')
