"""Recorded coefficient comparisons and local dynamic MathJax rendering."""
import functools,hashlib,http.server,json,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];A=ROOT/'reasoning/assets';meta=json.loads((A/'runs.json').read_text());dense=json.loads((A/'all-checkpoints.json').read_text());checks=0
CONFIGS={'B':['strict','beta025','beta050','beta075','beta1'],'C':['strict','length005','length01','length015','length020']};COLORS=['#BAE6FD','#38BDF8','#5271FF','#A78BFA','#D946EF']
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start()
def check(name,ok):
 global checks
 assert ok,name
 checks+=1;print('PASS',name,flush=True)
# Every comparison point is traced to genuine exported weights and evaluated records.
for tab,names in CONFIGS.items():
 schedules=[]
 for name in names:
  frames=dense['runs'][name]['frames'];schedules.append([f['step'] for f in frames])
  for f in frames:
   assert hashlib.sha256((A/f['asset']['file']).read_bytes()).hexdigest()==f['asset']['sha256']
   rows=json.loads((A/f['evaluation']).read_text())['rows'];assert len(rows)==1000
   assert sum(r[2] for r in rows)/1000==f['metrics']['accuracy'] and sum(r[5] for r in rows)/1000==f['metrics']['length']
  check('Genuine source checkpoints '+tab+'/'+name,True)
 check('Consistent recorded checkpoint schedule '+tab,all(s==schedules[0] for s in schedules))
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome');page=b.new_page(viewport={'width':1440,'height':1000},reduced_motion='reduce');errors=[];requests=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url));page.goto(f'http://127.0.0.1:{server.server_port}/');page.wait_for_function('window.deepseek&&window.MathJax?.typesetPromise')
 def math_ready(selector):page.wait_for_function('(s)=>{const es=[...document.querySelectorAll(s)];return es.length>0&&es.every(e=>!!e.querySelector("mjx-container"))}',arg=selector)
 def idle():page.wait_for_function('!reasoningDemo.state.busy&&!strategyLabs.state.busy')
 math_ready('#learning-rate-value .inline-math');check('Demo 1 fixed learning rate typeset',page.locator('#learning-rate-value mjx-container').count()==1)
 page.locator('#math-details').click();page.wait_for_function('document.querySelectorAll("#technical .reference-equation mjx-container").length===4');check('Demo 1 details contain rendered fractions, derivatives, softmax and KL',page.locator('#technical mjx-mfrac').count()>=3 and page.locator('#technical mjx-munderover,#technical mjx-munder').count()>=1);page.keyboard.press('Escape')
 page.locator('#watch').click();page.evaluate('deepseek.playback.speed=20')
 for step in range(1,5):
  page.locator('#next').click();page.wait_for_function('!deepseek.playback.animating')
  if step>=2:math_ready('#responses .reward-value .inline-math')
  if step>=3:math_ready('#responses .advantage .inline-math');check('Dynamic group statistics are typeset',page.locator('#group-statistics mjx-container').count()==2)
 check('Demo 1 numerical update and return remain intact',page.evaluate('deepseek.training.history.length===1&&deepseek.activity==="idle"&&deepseek.camera.scale===1'))
 page.locator('#reasoning').scroll_into_view_if_needed();page.wait_for_function('window.strategyLabs?.state.candidates&&!reasoningDemo.state.busy')
 def snapshot():return page.evaluate('JSON.stringify({run:strategyLabs.state.run,index:strategyLabs.state.index,response:strategyLabs.state.response,playing:strategyLabs.state.playing,token:strategyLabs.state.token,revision:strategyLabs.state.revision,frames:strategyLabs.frames.map(f=>f.step),motion:[strategyLabs.motion.value,strategyLabs.motion.target,strategyLabs.motion.elapsed]})')
 def toggle_unchanged():
  result=page.evaluate('''()=>{const snap=()=>JSON.stringify({run:strategyLabs.state.run,index:strategyLabs.state.index,response:strategyLabs.state.response,playing:strategyLabs.state.playing,token:strategyLabs.state.token,revision:strategyLabs.state.revision,frames:strategyLabs.frames.map(f=>f.step),motion:[strategyLabs.motion.value,strategyLabs.motion.target,strategyLabs.motion.elapsed]});const before=snap();document.getElementById('lab-compare-all').click();return before===snap()}''');return result
 for tab in ['B','C']:
  page.locator('[data-experiment='+tab+']').click();idle();check('Comparison defaults checked '+tab,page.locator('#lab-compare-all').is_checked());symbol='beta' if tab=='B' else 'lambda';metric='kl' if tab=='B' else 'length';chart=page.locator('#lab-secondary-chart')
  check('Exactly two training graphs and no standalone section '+tab,page.locator('#strategy-labs svg').count()==2 and page.locator('#lab-kl-comparisons').count()==0)
  for selected in CONFIGS[tab]:
   value=meta['runs'][selected]['beta' if tab=='B' else 'lambda_'];page.locator('#lab-parameter').evaluate('(e,v)=>e.value=v',value);page.locator('#lab-parameter').dispatch_event('input');idle();math_ready('#lab-accuracy-coefficient,#lab-secondary-coefficient')
   check('Selected typeset coefficients update immediately '+tab+'/'+selected,all(page.locator('#'+id).get_attribute('data-latex')=='\\'+symbol+'='+f'{value:.2f}' for id in ['lab-accuracy-coefficient','lab-secondary-coefficient']))
   page.locator('#lab-after').click();idle();page.locator('#lab-compare-all').check();check('All five trajectories '+tab+'/'+selected,chart.locator('polyline').count()==5)
   expected={name:[f for f in dense['runs'][name]['frames'] if f['step']%10==0] for name in CONFIGS[tab]}
   for name,color in zip(CONFIGS[tab],COLORS):
    points=chart.locator('circle[data-series='+name+']').evaluate_all('(es)=>es.map(e=>[Number(e.dataset.step),Number(e.dataset.value)])');line=chart.locator('polyline[data-series='+name+']');check('Source-exact measurements and colors '+tab+'/'+selected+'/'+name,points==[[f['step'],f['metrics'][metric]] for f in expected[name]] and line.get_attribute('stroke')==color)
    check('Selected solid, others dashed '+tab+'/'+name,line.get_attribute('stroke-dasharray')==('none' if name==selected else '8 5') and line.evaluate('(e)=>Number(e.style.opacity)')==(1 if name==selected else .78))
   check('Selected drawn last and emphasized '+tab,chart.locator('polyline').last.get_attribute('data-series')==selected and chart.locator('polyline[data-series='+selected+']').evaluate('(e)=>Number(e.style.strokeWidth)')==4.5)
   check('Legend matches actual line styles '+tab,page.locator('#lab-secondary-legend>span').evaluate_all('(es,selected)=>es.every(e=>e.dataset.lineStyle===(e.dataset.selected==="true"?"solid":"dashed"))',selected))
   axis=chart.locator('[data-layer=axes]').inner_html();count=len(requests);check('Toggle preserves recorded state '+tab,toggle_unchanged());check('Single mode keeps selected curve, legend and axes '+tab,chart.locator('polyline').count()==1 and page.locator('#lab-secondary-legend>span').count()==1 and chart.locator('polyline').get_attribute('data-series')==selected and chart.locator('[data-layer=axes]').inner_html()==axis);page.wait_for_timeout(30);check('Toggle does not fetch evaluation data '+tab,not any('.eval.json' in u for u in requests[count:]));check('Restore comparison preserves state '+tab,toggle_unchanged())
   check('Pink accuracy remains selected-only '+tab,page.locator('#lab-accuracy-chart polyline').count()==1 and page.locator('#lab-accuracy-chart polyline').evaluate('(e)=>getComputedStyle(e).stroke')=='rgb(244, 114, 182)')
  # Animation and partial segment survive mode switches without resetting the clock.
  page.emulate_media(reduced_motion='no-preference');page.locator('#lab-before').click();idle();page.locator('#lab-play').click();page.wait_for_function('strategyLabs.motion.running&&strategyLabs.motion.value>0');check('Live toggle preserves playing checkpoint and reveal '+tab,toggle_unchanged());page.wait_for_function('strategyLabs.motion.running&&strategyLabs.motion.value>1');check('Live restore preserves playing checkpoint and reveal '+tab,toggle_unchanged());page.locator('#lab-pause').click();idle();saved=snapshot();check('Paused mode switch preserves partial reveal '+tab,toggle_unchanged() and snapshot()==saved);page.locator('#lab-compare-all').check();page.emulate_media(reduced_motion='reduce');page.locator('#lab-after').click();idle()
  for width in [1440,1024,390,320]:
   page.set_viewport_size({'width':width,'height':1000});page.wait_for_timeout(100);check('No horizontal overflow '+tab+'/'+str(width),page.evaluate('document.documentElement.scrollWidth<=innerWidth'));check('Compact graph heading '+tab+'/'+str(width),page.locator('#lab-secondary .r-chart-heading').bounding_box()['height']<130);check('Compact inline comparison control '+tab+'/'+str(width),page.locator('#lab-compare-control').evaluate('(e)=>getComputedStyle(e).display==="flex"&&getComputedStyle(e).flexDirection==="row"'));page.locator('#lab-secondary').screenshot(path='/private/tmp/deepseek-coefficient-'+tab+'-'+str(width)+'.png')
  page.set_viewport_size({'width':1440,'height':1000});page.locator('#lab-math').click();math_ready('#r-details [data-latex]');check('Details formulas render '+tab,page.locator('#r-details mjx-container').count()>10 and page.locator('#r-details mjx-merror').count()==0);check('No raw LaTeX equations in popup '+tab,page.locator('#r-details').evaluate('e=>{const w=document.createTreeWalker(e,NodeFilter.SHOW_TEXT);while(w.nextNode()){if(!w.currentNode.parentElement.closest("mjx-container")&&/\\\\[\\[(]/.test(w.currentNode.textContent))return false;}return true}'));page.keyboard.press('Escape')
 for tab in ['A','D']:
  page.locator('[data-experiment='+tab+']').click();page.wait_for_function('!reasoningDemo.state.busy');page.locator('#lab-math' if tab=='A' else '#rh-details').click();math_ready('#r-details [data-latex]');check('Other Math Details render '+tab,page.locator('#r-details mjx-merror').count()==0 and page.locator('#r-details mjx-container').count()>10);page.keyboard.press('Escape')
 check('No browser or MathJax errors',not errors and page.evaluate('deepseek.mathStatus.errors.length===0'));page.context.close();b.close()
server.shutdown();print('PASS',checks,'coefficient comparison and math checks')
