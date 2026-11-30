"""Continuous recorded playback: source-exact points, linear clock, frozen pause and discrete steps."""
import functools,hashlib,http.server,json,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];A=ROOT/'reasoning/assets';records=json.loads((A/'all-checkpoints.json').read_text());checks=0
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=s.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{s.server_port}'
def check(name,ok):
 global checks
 assert ok,name
 checks+=1;print('PASS',name,flush=True)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(channel='chrome');ctx=b.new_context(viewport={'width':1440,'height':1000},record_video_dir='/private/tmp/demo2-continuous-video');page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(base);page.locator('#reasoning').scroll_into_view_if_needed();page.wait_for_function('window.strategyLabs?.state.candidates&&!reasoningDemo.state.busy')
  for tab in ['A','B','C','D']:
   page.locator('[data-experiment='+tab+']').click();page.wait_for_function('!reasoningDemo.state.busy');prefix='rh' if tab=='D' else 'lab';controller='rewardHacking' if tab=='D' else 'strategyLabs';page.locator('[data-evaluation-interval="5"]').click();page.wait_for_function('!'+controller+'.state.busy');page.locator('#'+prefix+'-reset').click()
   if tab in ['B','C']:
    check('Redundant graph badges absent '+tab,page.locator('#lab-accuracy-coefficient,#lab-secondary-coefficient').count()==0)
   page.evaluate('''c=>{window.framesAudit=[];function f(){const x=window[c];if(x.state.playing&&x.motion.running)framesAudit.push({value:x.motion.value,time:x.motion.last,step:x.frame.step,index:x.state.index});requestAnimationFrame(f);}requestAnimationFrame(f);}''',controller)
   page.locator('#'+prefix+'-play').click();page.wait_for_function(controller+'.motion.value>17');page.locator('#'+prefix+'-pause').click();page.wait_for_function('!'+controller+'.state.busy');value=page.evaluate(controller+'.motion.value');step=page.evaluate(controller+'.frame.step');run=page.evaluate(controller+'.state.run')
   check('Recorded counter trails visual interpolation '+tab,step<=value<step+5 and step%5==0)
   audit=page.evaluate('framesAudit');rates=[(y['value']-x['value'])/(y['time']-x['time']) for x,y in zip(audit,audit[1:]) if y['time']>x['time'] and x['time']>0];check('Constant velocity through measured checkpoints '+tab,len(rates)>20 and all(abs(v-.004)<1e-8 for v in rates))
   check('No repeated stops at checkpoints '+tab,all(y['value']>x['value'] for x,y in zip(audit,audit[1:]) if y['time']>x['time'] and x['time']>0))
   frozen=page.evaluate('''c=>({v:window[c].motion.value,response:window[c].state.response,clip:[...document.querySelectorAll('#reasoning svg[data-visual-update]')].map(e=>[e.id,e.dataset.visualUpdate]),usage:document.getElementById('lab-direct-fill').style.width})''',controller);page.wait_for_timeout(220);check('Pause freezes every animation '+tab,frozen==page.evaluate('''c=>({v:window[c].motion.value,response:window[c].state.response,clip:[...document.querySelectorAll('#reasoning svg[data-visual-update]')].map(e=>[e.id,e.dataset.visualUpdate]),usage:document.getElementById('lab-direct-fill').style.width})''',controller))
   if tab!='D':
    check('Both graphs share the same timeline '+tab,page.locator('#lab-accuracy-chart').get_attribute('data-visual-update')==page.locator('#lab-secondary-chart').get_attribute('data-visual-update')) if tab!='A' else None
    check('Usage bars interpolate endpoints on that clock '+tab,page.evaluate('''()=>{const s=strategyLabs,a=s.frames[s.state.index],b=s.frames[s.state.index+1],t=(s.motion.value-a.step)/(b.step-a.step),direct=1-(a.metrics.scratch+(b.metrics.scratch-a.metrics.scratch)*t);return Math.abs(parseFloat(document.getElementById('lab-direct-fill').style.width)-100*direct)<1e-3&&getComputedStyle(document.getElementById('lab-direct-fill')).transitionDuration==='0s';}'''))
    check('Usage counts remain measured values '+tab,page.locator('#lab-scratch-usage').inner_text().startswith('Scratchpad '+format(100*records['runs'][run]['frames'][step//5]['metrics']['scratch'],'.1f')+'%'))
   metric='accuracy' if tab=='D' else 'overall';chart='#rh-chart' if tab=='D' else '#lab-accuracy-chart';points=page.locator(chart+' circle[data-series='+metric+']').evaluate_all('(es)=>es.map(e=>[Number(e.dataset.step),Number(e.dataset.value)])');check('All plotted points are genuine, with no synthetic measurements '+tab,points==[[f['step'],f['metrics']['accuracy']] for f in records['runs'][run]['frames']])
   check('Future checkpoint markers stay hidden '+tab,page.locator(chart+' circle').evaluate_all('(es)=>es.every(e=>Number(e.dataset.step)<=Number(e.closest("svg").dataset.visualUpdate)+1e-8||e.style.visibility==="hidden")'))
   response=page.evaluate(controller+'.state.response');row=json.loads((A/response['evaluation']).read_text())['rows'][response['rowIndex']];check('Response is from the displayed measured checkpoint '+tab,response['evaluation']==next(f for f in records['runs'][run]['frames'] if f['step']==step)['evaluation'] and row[:2]==[response['prompt'],response['completion']])
   if tab in ['B','C']:
    selected=page.locator('#lab-accuracy-chart polyline[data-series='+run+']');pink=page.locator('#lab-accuracy-chart polyline[data-series=overall]');check('Selected solid line and pink dashes remain distinct '+tab,selected.evaluate('(e)=>Number(e.style.strokeWidth)')==3.5 and pink.evaluate('(e)=>Number(e.style.strokeWidth)')==2.8 and selected.get_attribute('points')==pink.get_attribute('points'));check('Selected legend is bold and series-colored '+tab,page.locator('#lab-accuracy-legend [data-selected=true]').evaluate('(e)=>Number(getComputedStyle(e).fontWeight)>=700&&getComputedStyle(e).color!==getComputedStyle(e.parentElement).color'))
    page.locator('#lab-accuracy-compare-all').uncheck();check('Compare All preserves paused progress '+tab,page.evaluate(controller+'.motion.value')==value and page.locator('#lab-accuracy-chart polyline').count()==2);page.locator('#lab-compare-all').check()
   caption='#rh-alignment' if tab=='D' else '#lab-accuracy-interpretation';check('Readable graph interpretation '+tab,page.locator(caption).is_visible() and page.locator(caption).evaluate('(e)=>parseFloat(getComputedStyle(e).fontSize)>=16') and len(page.locator(caption).inner_text())>35)
   page.locator(chart).scroll_into_view_if_needed();page.screenshot(path=f'/private/tmp/continuous-{tab}.png');page.locator('#'+prefix+'-play').click();page.wait_for_function(controller+'.motion.value>'+str(value+2));page.locator('#'+prefix+'-pause').click();check('Resume continues instead of restarting '+tab,page.evaluate(controller+'.motion.value')>value)
   current=page.evaluate(controller+'.frame.step');page.locator('#'+prefix+'-step').click();page.wait_for_function('!'+controller+'.state.busy');check('Manual step is discrete and exact '+tab,page.evaluate(controller+'.motion.value')==current+5 and page.evaluate(controller+'.frame.step')==current+5 and not page.evaluate(controller+'.motion.running'))
   # Changing interval remaps the actual visual cursor, never the global 200 target.
   page.locator('[data-evaluation-interval="25"]').click();page.wait_for_function('!'+controller+'.state.busy');check('Interval maps to previous recorded measurement '+tab,page.evaluate(controller+'.frame.step')==((current+5)//25)*25)
   page.locator('#'+prefix+'-reset').click();check('Reset clears playback '+tab,page.evaluate(controller+'.motion.value')==0 and not page.evaluate(controller+'.state.started'))
   page.locator('#'+prefix+'-play').click();page.wait_for_function(controller+'.motion.running&&'+controller+'.motion.value>0');page.evaluate('c=>{const m=window[c].motion;m.tick(m.last+m.remaining+1)}',controller);check('Automatic completion uses the final real checkpoint '+tab,page.evaluate(controller+'.frame.step===200&&!'+controller+'.state.playing&&!'+controller+'.motion.pending'));page.locator('#'+prefix+'-reset').click()
  # Responsive legends and graph captions after configuration changes.
  page.emulate_media(reduced_motion='reduce')
  for width in [1440,390]:
   page.set_viewport_size({'width':width,'height':1000})
   for tab,param in [('B',1),('C',.2)]:
    page.locator('[data-experiment='+tab+']').click();page.wait_for_function('!reasoningDemo.state.busy');page.locator('#lab-parameter').evaluate('(e,v)=>e.value=v',param);page.locator('#lab-parameter').dispatch_event('input');page.locator('#lab-after').click();page.wait_for_function('!strategyLabs.state.busy');run=page.evaluate('strategyLabs.state.run');check('Parameter selection updates emphasized legend '+str((tab,width)),page.locator('#lab-accuracy-legend [data-selected=true]').get_attribute('data-series')==run and page.locator('#lab-secondary-legend [data-selected=true]').get_attribute('data-series')==run);check('No horizontal overflow '+str((tab,width)),page.evaluate('document.documentElement.scrollWidth<=innerWidth'));page.locator('#lab-accuracy-chart').scroll_into_view_if_needed();page.screenshot(path=f'/private/tmp/continuous-layout-{tab}-{width}.png')
  for tab,symbol,values in [('B','β',[0,.25,.5,.75,1]),('C','λ',[0,.05,.1,.15,.2])]:
   page.locator('[data-experiment='+tab+']').click();page.wait_for_function('!reasoningDemo.state.busy')
   for param in values:
    page.locator('#lab-parameter').evaluate('(e,v)=>e.value=v',param);page.locator('#lab-parameter').dispatch_event('input');page.locator('#lab-after').click();page.wait_for_function('!strategyLabs.state.busy')
    for compare in [False,True]:
     page.locator('#lab-accuracy-compare-all').set_checked(compare)
     expected=f'True accuracy ({symbol} = {param:.2f})'
     check('Pink label identifies selected run '+str((tab,param,compare)),page.locator('#lab-accuracy-legend [data-series=overall]').text_content()==expected)
     check('Pink tooltip identifies selected run '+str((tab,param,compare)),page.locator('#lab-accuracy-chart circle[data-series=overall]').last.get_attribute('aria-label').startswith(expected))
     run=page.evaluate('strategyLabs.state.run');pink=page.locator('#lab-accuracy-chart polyline[data-series=overall]');selected=page.locator('#lab-accuracy-chart polyline[data-series='+run+']')
     check('Identical correctness curves remain coincident '+str((tab,param,compare)),pink.get_attribute('points')==selected.get_attribute('points'))
     check('Comparison lines stay thin '+str((tab,param,compare)),page.locator('#lab-accuracy-chart polyline').evaluate_all('(es)=>es.every(e=>Number(e.style.strokeWidth)<=3.5)'))
  page.locator('[data-experiment=D]').click();page.wait_for_function('!reasoningDemo.state.busy');page.locator('#rh-after').click();page.wait_for_function('!rewardHacking.state.busy')
  check('Loose verifier uses thin strokes',page.locator('#rh-chart polyline').evaluate_all('(es)=>es.map(e=>Number(e.style.strokeWidth)).sort((a,b)=>a-b).join()')=='2.8,3.5')
  page.locator('[data-rh-verifier=strict]').click();page.locator('#rh-after').click();page.wait_for_function('!rewardHacking.state.busy');check('Strict verifier retains original thick strokes',page.locator('#rh-chart polyline').evaluate_all('(es)=>es.map(e=>Number(e.style.strokeWidth)).sort((a,b)=>a-b).join()')=='4,7')
  check('No browser or math errors',not errors and page.locator('mjx-merror').count()==0);print('VIDEO',page.video.path(),flush=True);ctx.close();b.close()
 print('PASS',checks,'continuous playback checks')
finally:s.shutdown()
