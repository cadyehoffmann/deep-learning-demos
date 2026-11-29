"""Watch animation regression: real browser geometry, pause safety, and round bounds.
Uses the same optional Playwright/Chrome installation as browser-checks.py.
"""
import functools
import http.server
import json
from pathlib import Path
import threading
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]

class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

def run():
    server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Handler, directory=str(ROOT)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel='chrome', headless=True)
            page = browser.new_page(viewport={'width':1440, 'height':1000})
            errors = []
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.goto(f'http://127.0.0.1:{server.server_port}/')
            page.wait_for_function('window.deepseek')
            page.evaluate('deepseek.playback.speed=3')
            summaries = []
            for width, group in [(1440, 4), (390, 32), (320, 4)]:
                page.set_viewport_size({'width':width, 'height':1000})
                page.locator('#group').evaluate('(e,g)=>e.value=g', group)
                page.locator('#group').dispatch_event('change')
                before = page.evaluate('deepseek.training.history.length')
                page.evaluate('''window.motionFrames=[];window.captureMotion=true;
                  const started=performance.now();function sample(){if(!captureMotion)return;
                    const flow=document.querySelector('#flow-space').getBoundingClientRect();
                    if(flow.height && (deepseek.activity==='watch' || motionFrames.length))motionFrames.push({time:performance.now()-started,scroll:scrollY,height:document.getElementById('flow-space').offsetHeight,
                      nodes:['question-node','responses','comparison-node','update-node'].map(id=>{
                        const r=document.getElementById(id).getBoundingClientRect();const e=document.getElementById(id);return [e.offsetTop,e.offsetHeight];})});
                    requestAnimationFrame(sample);}requestAnimationFrame(sample);''')
                page.locator('#watch').click();page.wait_for_function('Math.abs(document.querySelector("#round-view .walk-toolbar").getBoundingClientRect().top)<3');page.evaluate('motionFrames=[]');page.locator('#play').click()
                page.wait_for_function('deepseek.training.cursor.stage===4 && deepseek.playback.progress>.8')
                (page.locator('#play').click() if page.evaluate('deepseek.playback.playing') else page.evaluate('deepseek.playback.pause()'))
                signature = '''()=>JSON.stringify({progress:deepseek.playback.progress,state:deepseek.training.snapshot(),
                  tokens:Array.from(document.querySelectorAll('.reward-token')).map(e=>e.style.translate),
                  dots:Array.from(document.querySelectorAll('.signal')).map(e=>[e.getAttribute('cx'),e.getAttribute('cy')])})'''
                assert page.locator('#verifier').evaluate('(e)=>Array.from(e.children).every(c=>c.scrollHeight<=c.clientHeight+2)'), 'Verifier text overflows'
                frozen = page.evaluate(signature)
                page.wait_for_timeout(250)
                assert frozen == page.evaluate(signature), 'Paused animation or model continued moving'
                assert page.evaluate('deepseek.training.cursor.stage===4')
                assert page.locator('#group-insight').evaluate('(e)=>e.scrollHeight<=e.clientHeight+2'), 'Group insight overflows'
                assert page.locator('.response-row').evaluate_all('(es)=>es.every(e=>e.scrollHeight<=e.clientHeight+2 && Array.from(e.querySelectorAll("code,.reward,.advantage,.advantage-cue")).every(c=>c.scrollHeight<=c.clientHeight+2))'), 'Sample labels overflow'
                assert page.evaluate('deepseek.training.current.beforeMetrics.p.every((p,j)=>Math.abs(parseFloat(document.getElementById("fill-"+j).style.width)-100*p)<.06)'), 'Bars moved before the update'
                page.locator('#play').click()
                assert page.evaluate('deepseek.training.cursor.stage===4'), 'Resume skipped a paused stage'
                assert page.locator('#statistics-equation').evaluate('(e)=>e.style.opacity==="1"')
                page.wait_for_function('deepseek.training.cursor.stage===5 && deepseek.playback.progress>.7')
                assert page.locator('#update-node h3').inner_text()=='Use the advantages to update the policy'
                assert page.locator('#update-node').evaluate('(e)=>Array.from(e.children).every(c=>{const r=c.getBoundingClientRect();return r.bottom<=e.getBoundingClientRect().bottom && c.scrollHeight<=c.clientHeight+2;})'), 'Update text overflows its reserved space'
                page.wait_for_function('deepseek.activity==="idle"', timeout=15000)
                page.evaluate('captureMotion=false')
                frames = page.evaluate('motionFrames')
                assert frames, 'No animation frames recorded'
                height_range = max(f['height'] for f in frames)-min(f['height'] for f in frames)
                movements = [max(f['nodes'][i][0] for f in frames)-min(f['nodes'][i][0] for f in frames) for i in range(4)]
                settled = [f['scroll'] for f in frames if f['time']>900]
                scroll_range = max(settled)-min(settled)
                assert height_range<1 and max(movements)<1, (height_range, movements)
                assert page.locator('#round-view .walk-toolbar').evaluate('(e)=>{const r=e.getBoundingClientRect();return r.top>=-1&&r.bottom<innerHeight}'), 'Sticky controls left the viewport'
                assert page.evaluate('deepseek.training.history.length') == before+1
                assert page.locator('#statistics-equation mjx-container').count()>=2
                assert page.locator('#advantage-equation mjx-container').count()>=1
                assert page.locator('mjx-merror').count()==0
                assert page.evaluate('deepseek.mathStatus.errors.length===0')
                summaries.append({'width':width,'group':group,'frames':len(frames),'height_change':height_range,'anchor_movement':movements,'scroll_change':scroll_range})
            assert not errors, errors
            page.context.close()
            browser.close()
            print(json.dumps(summaries, indent=2))
            print('PASS: Stable Watch geometry, retained equations, frozen pause, and exactly one update per round.')
    finally:
        server.shutdown()

if __name__=='__main__':
    run()
