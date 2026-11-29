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
 b=p.chromium.launch(channel='chrome');page=b.new_page(viewport={'width':1440,'height':1000},reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{server.server_port}/');page.locator('#reasoning').scroll_into_view_if_needed();page.wait_for_function('window.strategyLabs?.state.candidates&&!reasoningDemo.state.busy');page.locator('[data-experiment=B]').click();page.wait_for_function('!reasoningDemo.state.busy');section=page.locator('#lab-kl-comparisons')
 check('Third section follows intact training section',section.is_visible() and section.evaluate('(e)=>e.previousElementSibling.classList.contains("lab-training")') and page.locator('#strategy-labs section:visible').count()==3)
 check('Immediate comparisons without playback',page.evaluate('!strategyLabs.state.started') and page.locator('#lab-accuracy-chart circle').count()==0)
 colors={}
 for metric in ['kl','accuracy']:
  chart=page.locator('#kl-compare-'+metric);check(metric+' all five curves and all measured checkpoints',chart.locator('polyline').count()==5 and chart.locator('circle').count()==sum(map(len,allframes.values())))
  check(metric+' exact optimizer update axis','Optimizer updates' in chart.text_content() and all(str(x) in chart.text_content() for x in [0,50,100,150,200]))
  for run in runs:
   expected=allframes[run];points=chart.locator('circle[data-series='+run+']').evaluate_all('(es)=>es.map(e=>({step:Number(e.dataset.step),value:Number(e.dataset.value),x:Number(e.getAttribute("cx")),y:Number(e.getAttribute("cy"))}))')
   check(metric+'/'+run+' source-exact checkpoints',[(v['step'],v['value']) for v in points]==[(f['step'],f['metrics'][metric]) for f in expected])
   check(metric+'/'+run+' straight polyline through actual markers',chart.locator('polyline[data-series='+run+']').get_attribute('points')==' '.join(str(v['x']).removesuffix('.0')+','+str(v['y']).removesuffix('.0') for v in points))
   color=chart.locator('polyline[data-series='+run+']').get_attribute('stroke');colors.setdefault(run,color);check(metric+'/'+run+' consistent coefficient color',colors[run]==color)
   point=chart.locator('circle[data-series='+run+'][data-step="200"]');point.hover(force=True);tooltip=page.locator('#kl-compare-'+metric+'-tooltip');check(metric+'/'+run+' hover identifies coefficient, update, actual value',tooltip.is_visible() and f'β = {meta["runs"][run]["beta"]:.2f}' in tooltip.inner_text() and 'Optimizer update 200' in tooltip.inner_text() and (f'{expected[-1]["metrics"][metric]:.6f}' if metric=='kl' else f'{100*expected[-1]["metrics"][metric]:.1f}%') in tooltip.inner_text())
   point.focus();check(metric+'/'+run+' keyboard checkpoint tooltip',tooltip.is_visible());page.keyboard.press('Escape');check('Escape dismisses tooltip',tooltip.is_hidden())
 check('Five distinct sequential colors',len(set(colors.values()))==5)
 def signature():return page.locator('#lab-kl-comparisons polyline').evaluate_all('(es)=>es.map(e=>e.outerHTML)')
 original=signature()
 page.locator('#lab-parameter').evaluate('(e)=>e.value=.5');page.locator('#lab-parameter').dispatch_event('input');check('Training midpoint independent of comparisons',page.evaluate('strategyLabs.state.run==="beta050"') and signature()==original)
 page.locator('#lab-after').click();page.wait_for_function('!strategyLabs.state.busy');check('Final training checkpoint does not change comparisons',signature()==original)
 page.locator('#lab-reset').click();check('Reset leaves complete comparisons',signature()==original)
 legends=section.locator('.kl-comparison-legend')
 legends.first.locator('[data-run=beta050]').click();check('Legend toggles same coefficient in both graphs',section.locator('polyline[data-series=beta050]').count()==0 and section.locator('button[data-run=beta050][aria-pressed=false]').count()==2)
 legends.last.locator('[data-run=beta050]').focus();page.keyboard.press('Enter');check('Keyboard restores both curves',signature()==original)
 for run in runs:legends.first.locator('[data-run='+run+']').click()
 check('All curves can be hidden without replacing data or axes',section.locator('polyline,circle').count()==0 and section.locator('.r-grid').count()==10)
 for run in runs:legends.last.locator('[data-run='+run+']').click()
 check('All curves restored exactly',signature()==original)
 for width in [1440,1024,390,320]:
  page.set_viewport_size({'width':width,'height':1000});section.scroll_into_view_if_needed();page.wait_for_timeout(150)
  check('Readable full-width graphs '+str(width),section.locator('svg').evaluate_all('(es)=>es.every(e=>e.clientHeight>=340&&e.clientWidth>200)') and page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
  for metric in ['kl','accuracy']:
   point=page.locator('#kl-compare-'+metric+' circle[data-series=strict][data-step="200"]');point.focus();tip=page.locator('#kl-compare-'+metric+'-tooltip');check('Tooltip contained '+str(width)+'/'+metric,tip.evaluate('(e)=>{const r=e.getBoundingClientRect(),p=e.parentElement.getBoundingClientRect();return r.left>=p.left-1&&r.right<=p.right+1}'));page.keyboard.press('Escape')
  section.screenshot(path=f'/private/tmp/deepseek-kl-comparison-{width}.png')
 for tab in ['A','C']:
  page.locator('[data-experiment='+tab+']').click();page.wait_for_function('!reasoningDemo.state.busy');check('Comparison restricted to B '+tab,section.is_hidden() and page.locator('#strategy-labs section:visible').count()==2)
 page.locator('[data-experiment=B]').click();page.wait_for_function('!reasoningDemo.state.busy');page.locator('#lab-math').click();check('Math Details preserved',page.locator('#r-details').evaluate('(e)=>e.matches(":modal")'));page.keyboard.press('Escape')
 # A delayed comparison load cannot switch the reader back from a newer tab.
 race=b.new_page(viewport={'width':1024,'height':900});race.goto(f'http://127.0.0.1:{server.server_port}/');race.locator('#reasoning').scroll_into_view_if_needed();race.wait_for_function('window.strategyLabs?.state.candidates&&!reasoningDemo.state.busy')
 def delayed(route):
  time.sleep(.25);route.fulfill(path=str(A/'kl-checkpoints.json'),content_type='application/json')
 race.route('**/kl-checkpoints.json',delayed);race.evaluate("document.querySelector('[data-experiment=B]').click();setTimeout(()=>document.querySelector('[data-experiment=C]').click(),30)");race.wait_for_timeout(600)
 check('Delayed comparison loading respects the latest tab',race.evaluate('reasoningDemo.state.experiment==="C"&&strategyLabs.state.experiment==="C"&&document.getElementById("lab-kl-comparisons").hidden'))
 race.context.close();check('No browser exceptions',not errors);page.context.close();b.close()
server.shutdown();Path('/private/tmp/deepseek-kl-comparison-results.json').write_text(json.dumps({'checks':checks,'errors':errors},indent=2));print('PASS',checks,'KL comparison checks')
