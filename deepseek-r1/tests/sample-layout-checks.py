"""Adaptive sample grid/theme checks at the supported group sizes.
Requires the same optional Playwright and Chrome as browser-checks.py.
"""
import functools
import http.server
import json
from pathlib import Path
import threading
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args):
        pass

def run():
    server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(ROOT)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    results=[]
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(channel='chrome',headless=True)
            page=browser.new_page(viewport={'width':1440,'height':1000})
            errors=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(f'http://127.0.0.1:{server.server_port}/')
            page.wait_for_function('window.deepseek')
            page.emulate_media(reduced_motion='reduce')
            page.evaluate('deepseek.playback.speed=16')
            for width in [1440,1024,390]:
                page.set_viewport_size({'width':width,'height':1000})
                for group in [2,4,8,14,16,32]:
                    page.locator('#reset').click()
                    page.locator('#group').evaluate('(e,g)=>e.value=g',group)
                    page.locator('#group').dispatch_event('change')
                    page.locator('#watch').evaluate('(e)=>{e.click();document.getElementById("play").click()}')
                    before=page.locator('#responses').evaluate('(e)=>Array.from(e.children).map(c=>[c.offsetLeft,c.offsetTop,c.offsetWidth,c.offsetHeight])')
                    for _ in range(3):page.locator('#next').click()
                    page.wait_for_timeout(60)
                    assert page.evaluate("document.querySelectorAll('#connections path[data-role=reward][marker-end]').length===1"),(width,group,'Reward collection must point into group comparison')
                    page.locator('#next').click()
                    page.wait_for_timeout(120)
                    boxes=page.locator('#responses').evaluate('(e)=>Array.from(e.children).map(c=>[c.offsetLeft,c.offsetTop,c.offsetWidth,c.offsetHeight])')
                    assert boxes==before, (width,group,'Card positions changed during the round')
                    assert len(boxes)==group
                    row_tops=sorted(set(b[1] for b in boxes))
                    row_sizes=[sum(b[1]==top for b in boxes) for top in row_tops]
                    if width==1440:
                        expected={2:[2],4:[4],8:[8],14:[7,7],16:[8,8],32:[8,8,8,8]}
                        assert row_sizes==expected[group],(group,row_sizes)
                    assert max(row_sizes)-min(row_sizes)<=1,(width,group,row_sizes)
                    assert page.locator('.response-row').evaluate_all('''es=>es.every(e=>e.scrollHeight<=e.clientHeight+2 && Array.from(e.querySelectorAll('code,.reward,.advantage,.advantage-cue')).every(c=>c.scrollHeight<=c.clientHeight+2 && parseFloat(getComputedStyle(c).fontSize)>=14))'''),(width,group,'Unreadable or overflowing card')
                    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(width,group,'Page overflow')
                    if group>8:
                        assert all(t in ['↑ Encourage','↓ Discourage','No relative learning signal'] for t in page.locator('.advantage-cue').all_text_contents())
                    # Connectors may touch card edges, but no sampled line may cross their interiors.
                    assert page.evaluate('''()=>{const svg=document.getElementById('connections'),base=svg.getBoundingClientRect(),cards=Array.from(document.querySelectorAll('.response-row')).map(e=>e.getBoundingClientRect());return Array.from(svg.querySelectorAll('path.connection')).every(path=>{const n=Math.ceil(path.getTotalLength()/3);for(let i=1;i<n;i++){const q=path.getPointAtLength(path.getTotalLength()*i/n),x=q.x+base.left,y=q.y+base.top;if(cards.some(r=>x>r.left+2&&x<r.right-2&&y>r.top+2&&y<r.bottom-2))return false;}return true;});}'''),(width,group,'Connector enters a card')
                    assert page.evaluate("document.querySelectorAll('#connections path[data-role=advantage][marker-end]').length===deepseek.training.current.params.group"),(width,group,'Advantages must point back into every response')
                    # The advantage return uses a side rail to bypass the now-separate verifier box.
                    assert page.evaluate("""()=>{const svg=document.getElementById('connections'),base=svg.getBoundingClientRect(),v=document.getElementById('verifier').getBoundingClientRect();return [...svg.querySelectorAll('path[data-role=advantage]')].every(p=>{for(let d=2;d<p.getTotalLength()-2;d+=3){const q=p.getPointAtLength(d),x=q.x+base.left,y=q.y+base.top;if(x>v.left+2&&x<v.right-2&&y>v.top+2&&y<v.bottom-2)return false;}return true;});}"""),(width,group,'Advantages cross the verifier explanation')
                    assert page.locator('#connections .connection.active').first.evaluate('(e)=>parseFloat(getComputedStyle(e).strokeWidth)>=2.5'), 'Connectors lack emphasis'
                    # Reconfiguring a disabled input cannot change the captured round's geometry.
                    page.locator('#group').evaluate('(e)=>e.value=2')
                    page.locator('#group').dispatch_event('change')
                    assert page.locator('#responses').evaluate('(e)=>Array.from(e.children).map(c=>[c.offsetLeft,c.offsetTop,c.offsetWidth,c.offsetHeight])')==boxes
                    page.locator('#next').click();page.locator('#next').click()
                    page.wait_for_function('deepseek.activity==="idle"')
                    assert page.evaluate('deepseek.training.history.length===1')
                    assert page.evaluate("""()=>{const svg=document.getElementById('connections'),base=svg.getBoundingClientRect(),path=svg.querySelector('.feedback-path'),boxes=[...document.querySelectorAll('.response-row,#comparison-node,#question-node,#update-node')].map(e=>e.getBoundingClientRect());for(let d=2;d<path.getTotalLength()-2;d+=3){const q=path.getPointAtLength(d),x=q.x+base.left,y=q.y+base.top;if(boxes.some(r=>x>r.left+2&&x<r.right-2&&y>r.top+2&&y<r.bottom-2))return false;}return true;}"""),(width,group,'Repeat connector crosses a box')
                    if (width,group) in [(1440,8),(1440,14),(1440,32),(390,14)]:
                        page.locator('#responses').screenshot(path=f'/private/tmp/deepseek-grid-{width}-{group}.png')
                    results.append({'width':width,'group':group,'rows':row_sizes,'card_width':boxes[0][2],'card_height':boxes[0][3]})
            page.set_viewport_size({'width':1440,'height':1000})
            page.locator('#reset').click()
            page.locator('#group').evaluate('(e)=>e.value=32');page.locator('#group').dispatch_event('change')
            page.locator('#watch').evaluate('(e)=>{e.click();document.getElementById("play").click()}')
            page.evaluate('deepseek.training.configure({example:"correct"})')
            for _ in range(4):page.locator('#next').click()
            assert page.locator('.advantage-cue').all_text_contents()==['No relative learning signal']*32
            assert page.locator('.advantage-cue').evaluate_all('(es)=>es.every(e=>e.scrollHeight<=e.clientHeight+2)'), 'Compact zero-advantage cue overflow'
            page.locator('#reset').click()
            assert page.evaluate('getComputedStyle(document.documentElement).colorScheme==="dark"')
            assert page.evaluate('getComputedStyle(document.body).backgroundColor==="rgb(16, 24, 39)"')
            assert not errors,errors
            assert page.evaluate('deepseek.mathStatus.errors.length===0')
            browser.close()
            print(json.dumps(results,indent=2))
            print('PASS: All 18 adaptive layouts, card contents, balanced rows, connector clearance, round-boundary stability, and dark theme.')
    finally:
        server.shutdown()

if __name__=='__main__':
    run()
