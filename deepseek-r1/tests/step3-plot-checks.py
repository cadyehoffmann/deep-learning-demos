"""Deviation geometry and minimal learning-signal axes across every binary group."""
import functools,http.server,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start()
try:
 with sync_playwright() as p:
  b=p.chromium.launch(channel='chrome');page=b.new_page(viewport={'width':1440,'height':1000},reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)));base=f'http://127.0.0.1:{server.server_port}'
  page.goto(base+'/tests/');page.wait_for_function('window.testResults');assert page.evaluate('testResults.every(t=>t.pass)');print('PASS 22 numerical and engine tests',flush=True)
  page.add_style_tag(url=base+'/style.css')
  page.evaluate("""()=>{document.body.innerHTML='<div id="round-view"><div class="walk-toolbar"></div><div id="comparison-node"><div id="equation"></div><div id="group-insight"></div></div></div>';document.body.style.maxWidth='none';}""")
  result=page.evaluate("""async()=>{
   const {createGroupComparison}=await import('../group-comparison.js'),{statistics}=await import('../model.js');const component=createGroupComparison({onGeometry:()=>{},onExplore:()=>{},interpret:()=>''});let groups=0;
   const eq=(a,b)=>Math.abs(Number(a)-Number(b))<1e-8,attr=(e,n)=>Number(e.getAttribute(n));
   function distribution(svg,stats,g){const marker=svg.querySelector('.mean-marker'),arrows=[...svg.querySelectorAll('.deviation-arrow')],labels=[...svg.querySelectorAll('.deviation-label')];if(svg.querySelectorAll('circle').length!==g)throw Error('Missing dots');if(stats.std<1e-12){if(arrows.length)throw Error('False zero-variance arrows');}else{if(arrows.length!==2||!eq(attr(arrows[0],'x1'),attr(marker,'x1'))||!eq(attr(arrows[1],'x1'),attr(marker,'x1'))||!eq(attr(arrows[0],'y1'),attr(arrows[1],'y1'))||attr(arrows[0],'x2')>=attr(arrows[0],'x1')||attr(arrows[1],'x2')<=attr(arrows[1],'x1')||attr(marker,'y2')<=attr(arrows[0],'y1'))throw Error('Arrows lack shared origin');const a=labels[0].getBBox(),b=labels[1].getBBox();if(a.x+a.width>b.x&&b.x+b.width>a.x&&a.y+a.height>b.y&&b.y+b.height>a.y)throw Error('Overlapping deviation labels');}}
   for(const width of [1280,340]){document.getElementById('comparison-node').style.cssText=`width:${width}px;margin:0`;for(let g=2;g<=32;g++)for(let correct=0;correct<=g;correct++){
    const rewards=Array.from({length:g},(_,i)=>i<correct?1:0),stats=statistics(rewards);component.prepare({number:++groups,rewards},stats);component.frame(4,1);distribution(document.querySelector('#reward-distribution svg'),stats,g);
    const svg=document.querySelector('#learning-signal svg'),axis=svg.querySelectorAll('.advantage-axis-label'),line=svg.querySelector('.mean-marker'),bars=[...svg.querySelectorAll('rect')],headings=[...svg.querySelectorAll('text')].slice(0,2),zero=attr(line,'x1'),max=Number(svg.dataset.axisMax);
    if(axis.length!==1||axis[0].textContent!=='0'||!eq(attr(axis[0],'x'),zero)||attr(axis[0],'y')>=attr(line,'y1')||svg.querySelectorAll('.plot-axis').length||bars.length!==g||Number(svg.dataset.axisMin)!==-max)throw Error('Incorrect minimal symmetric axis');
    const left=2*attr(headings[0],'x')-zero,right=2*attr(headings[1],'x')-zero;
    const headingBounds=headings.map(e=>e.getBBox());if(headingBounds[0].x+headingBounds[0].width>headingBounds[1].x&&headingBounds[0].y+headingBounds[0].height>headingBounds[1].y)throw Error('Overlapping direction headings');
    for(let i=0;i<g;i++){const a=stats.advantages[i],expected=Math.abs(a)*(right-left)/2/max;if(!eq(attr(bars[i],'width'),expected)||!eq(attr(bars[i],'x'),a<0?zero-expected:zero))throw Error('Nonproportional bars');}
   }}return groups;
  }""")
  print('PASS',result,'composition/width cases: shared arrows, no overlaps, zero variance, symmetric proportional bars',flush=True)
  page.goto(base+'/');page.wait_for_function('window.deepseek');page.evaluate('deepseek.playback.speed=100');page.locator('#watch').click()
  for _ in range(3):page.locator('#next').click();page.wait_for_function('!deepseek.playback.animating')
  for width in [1440,390]:
   page.set_viewport_size({'width':width,'height':1000});page.wait_for_timeout(150);page.locator('#explore-composition').click();saved=page.evaluate('JSON.stringify(deepseek.training.snapshot())')
   for correct in [0,1,16,31,32]:
    for field,value in [('hypothetical-size',32),('hypothetical-correct',correct)]:page.locator('#'+field).evaluate('(e,v)=>e.value=v',value);page.locator('#'+field).dispatch_event('input')
    assert page.locator('#hypothetical-distribution circle').count()==32
    assert page.locator('#hypothetical-distribution .deviation-arrow').count()==(0 if correct in [0,32] else 2)
    assert saved==page.evaluate('JSON.stringify(deepseek.training.snapshot())')
    if correct==1:page.locator('#composition-explorer').screenshot(path=f'/private/tmp/step3-deviation-explorer-{width}.png')
   page.locator('#explore-composition').click();page.locator('#comparison-node').screenshot(path=f'/private/tmp/step3-refined-plots-{width}.png')
  assert not errors and page.locator('mjx-merror').count()==0;print('PASS actual walkthrough/explorer, desktop/mobile, no training mutation or browser/math errors',flush=True);page.context.close();b.close()
finally:server.shutdown()
