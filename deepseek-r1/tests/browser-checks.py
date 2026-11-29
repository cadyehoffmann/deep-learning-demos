"""Optional regression runner. Requires Python playwright and installed Chrome.
Run from any directory: python3 deepseek-r1/tests/browser-checks.py
The test server mounts the repository under /deep-learning-demos/.
"""
from math_text import texts
import functools
import http.server
import json
from pathlib import Path
import threading
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
class Handler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        prefix = '/deep-learning-demos'
        if path.startswith(prefix + '/'):
            path = path[len(prefix):]
        return super().translate_path(path)
    def log_message(self, *args):
        pass

def run():
    server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Handler, directory=str(ROOT)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    checks = []
    def check(name, condition):
        assert condition, name
        checks.append(name)
        print('PASS:', name, flush=True)
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel='chrome', headless=True)
            page = browser.new_page(viewport={'width':1440, 'height':900})
            errors = []
            page.on('pageerror', lambda e: errors.append(str(e)))
            base = f'http://127.0.0.1:{server.server_port}/deep-learning-demos/deepseek-r1/'
            page.goto(base + 'tests/')
            page.wait_for_function('window.testResults')
            numerical = page.evaluate('window.testResults')
            check('All numerical and state tests', all(t['pass'] for t in numerical))
            page.goto(base)
            page.wait_for_function('window.deepseek')
            snap=lambda:page.evaluate('JSON.stringify(deepseek.training.snapshot())')
            history=lambda:page.evaluate('deepseek.training.history.length')
            click=lambda selector:page.locator(selector).click()
            def idle():page.wait_for_function('deepseek.activity==="idle"',timeout=15000)
            def reset():click('#reset');idle()
            def parameter(name,value):
                page.locator('#'+name).evaluate('(e,v)=>e.value=v',str(value));page.locator('#'+name).dispatch_event('change')
            def watch_paused():
                page.locator('#watch').evaluate('(e)=>e.click()')
                check('Watch starts one paused round with exclusive state ownership',page.evaluate('deepseek.activity==="watch" && !deepseek.playback.playing') and page.locator('#train').is_disabled())
            def computed_readouts():
                return page.evaluate("""()=>{const t=deepseek.training;const r=t.current;const p=r.committed?r.afterMetrics:r.beforeMetrics;return p.p.every((v,j)=>{const d=100*(v-.25);const value=Math.abs(d)<.05?'±0.0':(d>0?'↑ +':'↓ −')+Math.abs(d).toFixed(1);return document.getElementById('prob-'+j).textContent===(100*v).toFixed(1)+'%'&&document.getElementById('change-'+j).textContent===value+' percentage points';}) && document.getElementById('expected-correctness').textContent===(100*p.expected).toFixed(1)+'%' && document.getElementById('kl-value').textContent===p.kl.toFixed(3) && Number(document.getElementById('completed').textContent)===t.history.length;}""")
            check('Default view has one policy and four large equal bars',page.locator('#policy-bars .candidate').count()==4 and page.locator('#policy-bars').count()==1 and page.locator('#round-view').is_hidden() and computed_readouts())
            check('Dark collection tokens style page and panels',page.evaluate('getComputedStyle(document.documentElement).colorScheme==="dark" && getComputedStyle(document.body).backgroundColor==="rgb(16, 24, 39)" && getComputedStyle(document.querySelector(".training-panel")).backgroundColor==="rgb(25, 36, 56)"'))
            check('Only requested primary controls and three metrics remain',page.locator('.actions button').all_text_contents()==['Watch 1 round','Train 25 rounds','Reset'] and page.locator('.parameters input').count()==2 and page.locator('.metrics>div').count()==3)
            check('History advanced controls and learning-rate UI are absent',page.locator('#rate,#speed,#mode,#previous,#seed,#example,#history-dialog,#settings-dialog,#reward-chart,table').count()==0 and page.locator('#relative dialog').count()==1)
            check('Fixed tested learning rate and genuine sampling configured',page.evaluate('deepseek.training.config.rate===.3 && deepseek.training.config.example==="sample"'))
            check('Parameter descriptions and initial reference markers are present',all(page.locator('#'+i).get_attribute('aria-describedby') for i in ['group','beta']) and all(v==25 for v in page.locator('.marker').evaluate_all('(es)=>es.map(e=>parseFloat(e.style.left))')))
            check('Probability bars share one color',len(set(page.locator('#policy-bars .fill').evaluate_all('(es)=>es.map(e=>getComputedStyle(e).backgroundColor)')))==1)
            check('Main training panel fits a desktop viewport',page.locator('.training-panel').evaluate('(e)=>e.getBoundingClientRect().height<=innerHeight'))
            page.screenshot(path='/private/tmp/deepseek-policy-initial.png',full_page=True)
            click('#train')
            page.wait_for_function('deepseek.training.history.length>=2')
            check('Accelerated mode performs successive real rounds with diagram hidden',page.evaluate('deepseek.activity==="batch"') and page.locator('#round-view').is_hidden() and page.locator('#watch').is_disabled())
            page.locator('#train').dispatch_event('click');page.locator('#watch').dispatch_event('click')
            idle()
            check('Repeated clicks cannot overlap or duplicate a 25-round batch',history()==25 and computed_readouts())
            check('All batch updates match a separate genuine engine run',page.evaluate("""async()=>{const {Training}=await import('./training.js');const t=new Training();t.configure({rate:.3});t.fastForward(25);return JSON.stringify(t.snapshot())===JSON.stringify(deepseek.training.snapshot());}"""))
            original=snap();page.wait_for_timeout(250)
            check('Batch completion leaves no pending extra updates',original==snap())
            watch_paused()
            check('Watching after batch inherits the trained policy',page.evaluate('JSON.stringify(deepseek.training.current.before)===JSON.stringify(deepseek.training.history.at(-1).after) && deepseek.training.current.number===26'))
            click('#next')
            page.evaluate('window.watchCards=Array.from(document.querySelectorAll(".response-row"))')
            check('Unverified sample cards use neutral full outlines without placeholders',page.locator('.response-row').evaluate_all('(es)=>es.every(e=>getComputedStyle(e).borderTopWidth==="4px" && getComputedStyle(e).borderLeftWidth==="4px" && getComputedStyle(e).borderColor==="rgb(113, 133, 164)")') and page.locator('.response-row .track, .response-row .fill').count()==0 and page.locator('#round-view').inner_text().count('—')==0)
            check('Sampling heading is attached to the original cards and verifier follows them',page.evaluate("(()=>{const h=document.getElementById('sampling-heading').getBoundingClientRect(),c=document.getElementById('responses').getBoundingClientRect(),v=document.getElementById('verifier').getBoundingClientRect();return h.bottom<=c.top&&c.top-h.bottom<=34&&v.top>=c.bottom&&document.querySelectorAll('#responses').length===1&&document.getElementById('sampling-heading').textContent.includes('independently sampled')})()") and page.locator('#verifier').evaluate('(e)=>e.classList.contains("stage-pending")'))
            check('Sampling reveals real outcomes without future rewards',page.locator('.response-row').count()==4 and set(page.locator('.reward').all_text_contents())=={''})
            click('#next');page.wait_for_function('!deepseek.playback.animating')
            check('Verification colors the entire card outline with actual correctness',page.evaluate('Array.from(document.querySelectorAll(".response-row")).every((e,i)=>getComputedStyle(e).borderColor===(deepseek.training.current.rewards[i]===1?"rgb(66, 201, 154)":"rgb(255, 100, 124)"))'))
            check('Reward verification is explicit and group-size micro-label is removed',page.locator('#verifier h3').inner_text()=='Assign rewards' and 'Reward = 1' in page.locator('#verifier').inner_text() and 'same rule' in page.locator('#verifier').inner_text() and page.locator('#group-source').count()==0)
            check('Sample response values are large enough to read',page.locator('.response-text').first.evaluate('(e)=>parseFloat(getComputedStyle(e).fontSize)>=18') and page.locator('.reward-value').first.evaluate('(e)=>parseFloat(getComputedStyle(e).fontSize)>=20'))
            check('Verification shows rewards but hides advantages','correct' in page.locator('#responses').inner_text().lower() and set(texts(page.locator('.advantage')))=={''})
            click('#next');page.wait_for_function('document.querySelector("#equation mjx-container")')
            check('Group mean and standard deviation use actual values',page.evaluate('document.querySelector("#equation").textContent.includes(deepseek.training.current.stats.mean.toFixed(3)) && document.querySelector("#equation").textContent.includes(deepseek.training.current.stats.std.toFixed(3))'))
            page.locator('.response-choice').nth(1).click()
            page.wait_for_function('deepseek.training.current.stats.std<1e-12 || document.querySelector("#equation").textContent.includes("A2")')
            check('Selected advantage is calculated in the diagram',page.locator('#comparison-node').is_visible() and page.locator('.advantage').count()==4)
            click('#next')
            check('Watched update is committed exactly once',history()==26)
            check('Update displays actual before/after probabilities for all categories',page.evaluate('(()=>{const r=deepseek.training.current;return r.afterMetrics.p.every((p,j)=>document.getElementById("update-before-"+j).textContent==="Before "+(100*r.beforeMetrics.p[j]).toFixed(1)+"%"&&document.getElementById("update-after-"+j).textContent==="After "+(100*p).toFixed(1)+"%");})()'))
            check('Update is concise and emphasizes the next sampled group',page.locator('#update-node h3').inner_text()=='Use the advantages to update the policy' and page.locator('.cause-step, #logit-explanation').count()==0 and page.locator('#feedback').inner_text()=='The next group is sampled from these updated probabilities.')
            check('Watch keeps the same response cards across stages',page.evaluate('watchCards.every((e,i)=>e===document.querySelectorAll(".response-row")[i])'))
            check('Previously revealed statistics remain alongside advantages',page.locator('#statistics-equation mjx-container').count()>=2 and page.locator('#advantage-equation mjx-container').count()>=1)
            check('Supporting notice and math button stay hidden through Step 4',page.locator('.under-visual').is_hidden() and page.locator('#math-details').is_disabled() and page.locator('#relative>.experiment').is_hidden())
            page.wait_for_function('!deepseek.playback.animating');click('#next');idle()
            click('#math-details');original=snap();progress=page.evaluate('deepseek.playback.progress');page.wait_for_timeout(250)
            check('Mathematical Details uses the same dark theme',page.locator('#technical').evaluate('(e)=>getComputedStyle(e).backgroundColor==="rgb(25, 36, 56)" && getComputedStyle(e).color==="rgb(231, 237, 249)"'))
            check('Math popup opens after completion without changing training',page.locator('#technical').evaluate('(e)=>e.matches(":modal")') and snap()==original and page.evaluate('deepseek.playback.progress')==progress and not page.evaluate('deepseek.playback.animating'))
            page.wait_for_function('document.querySelectorAll("#technical mjx-container").length>=3')
            page.keyboard.press('Escape')
            check('Math Escape dismissal preserves state and focus',snap()==original and page.locator('#math-details').evaluate('(e)=>e===document.activeElement'))
            page.evaluate('deepseek.playback.speed=8');click('#play');page.locator('#next').dispatch_event('click');page.locator('#next').dispatch_event('click')
            idle()
            check('Stepping rapidly at the final stage cannot start another round',history()==26 and page.evaluate('deepseek.training.cursor.stage===6') and computed_readouts())
            click('#train');idle()
            check('Batch after a watched round adds exactly 25 updates',history()==51 and computed_readouts())
            watch_paused();original=snap();page.wait_for_timeout(250)
            check('Paused watcher does not sample or train by itself',snap()==original)
            reset();page.wait_for_timeout(250)
            check('Reset cancels watcher and restores compact initial state',history()==0 and page.locator('#round-view').is_hidden() and page.evaluate('deepseek.training.current.outcomes.length===0') and all(t=='' for t in page.locator('.response-text').all_text_contents()) and computed_readouts())
            click('#train');page.wait_for_function('deepseek.training.history.length>=3');reset();original=snap();page.wait_for_timeout(600)
            check('Reset during batch cancels all pending callbacks',history()==0 and snap()==original and computed_readouts())
            # Automatic watch must stop itself after one round, with no exposed speed control.
            page.evaluate('deepseek.playback.speed=8');click('#watch');click('#play');idle()
            check('Automatic watch stops after exactly one round',history()==1 and page.evaluate('deepseek.training.cursor.stage===6 && !deepseek.playback.playing'))
            click('#watch');click('#play');idle()
            check('Watching another round reuses learned state and adds one update',history()==2 and page.evaluate('JSON.stringify(deepseek.training.history[1].before)===JSON.stringify(deepseek.training.history[0].after)'))
            page.screenshot(path='/private/tmp/deepseek-policy-watch.png',full_page=True)
            # Replay invariance remains a numerical-engine property; user-facing history controls are gone.
            original=snap();page.evaluate('deepseek.training.previous();deepseek.training.next()')
            check('Underlying replay still preserves optimizer history and RNG',snap()==original)
            reset();parameter('group',8);parameter('beta',0);click('#train');idle()
            weak=page.evaluate('deepseek.training.history.at(-1).afterMetrics.kl')
            reset();parameter('beta',2);click('#train');idle()
            check('Suggested KL comparison illustrates stronger pull at the tested fixed rate',page.evaluate('deepseek.training.history.at(-1).afterMetrics.kl')<weak and page.evaluate('deepseek.training.history.every(r=>r.params.group===8 && r.params.rate===.3 && r.params.beta===2)'))
            check('Probability labels spell out the initial value and percentage-point change',page.locator('.initial-probability').all_text_contents()==['Initially 25.0%']*4 and all('percentage points' in t for t in page.locator('.probability-change').all_text_contents()) and not any(' pp' in t for t in page.locator('.probability-change').all_text_contents()))
            check('Cumulative deltas stay relative to the initial policy',computed_readouts() and page.locator('.probability-change.positive').count()>0 and page.locator('.probability-change.negative').count()>0)
            parameter('group',32);watch_paused();click('#next');click('#next');click('#next');click('#next')
            check('Large watched groups retain all real samples',page.locator('.response-row').count()==32)
            page.wait_for_function('!deepseek.playback.animating');click('#next');idle()
            for width in [1440,1024,768,390]:
                page.set_viewport_size({'width':width,'height':1000});page.wait_for_timeout(100)
                check(f'No horizontal page overflow with large groups at {width}px',page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
                click('#math-details')
                check(f'Math popup fits {width}px',page.locator('#technical').evaluate('(e)=>{const r=e.getBoundingClientRect();return r.left>=0 && r.right<=innerWidth && r.top>=0 && r.bottom<=innerHeight}'))
                page.locator('#technical .close-dialog').click()
            reset();parameter('group',4);parameter('beta',.04);page.emulate_media(reduced_motion='reduce')
            watch_paused();click('#next')
            check('Reduced motion reveals full sampled answers without spatial animation',page.locator('.response-row').first.evaluate('(e)=>e.style.opacity==="1" && e.style.transform==="translateY(0px)"'))
            reset();page.evaluate('deepseek.training.reset(42)');watch_paused()
            for _ in range(3):click('#next')
            check('Cards use full labels and computed contribution cues',texts(page.locator('.reward-value')).count('Reward = 1')==3 and page.locator('.advantage-cue').all_text_contents().count('↑ Encourage this response')==3 and page.locator('.advantage-cue').all_text_contents().count('↓ Discourage this response')==1 and all(t.startswith('Advantage = ') for t in texts(page.locator('.advantage'))))
            check('Group insight explains the actual three-to-one imbalance',all(t in page.locator('#group-insight').inner_text() for t in ['strong negative advantage','−1.732','smaller positive advantage','+0.577','The same reward can produce different advantages']) and 'not a guaranteed net probability change' in page.locator('#notice').inner_text())
            reset()
            seed=page.evaluate("""async()=>{const {sample,verify,CANDIDATES}=await import('./model.js');for(let seed=0;seed<10000;seed++){const o=sample([.25,.25,.25,.25],4,seed).outcomes;if(o.every(j=>verify(CANDIDATES[j].text)===1))return seed;}throw Error('No seed found');}""")
            page.evaluate('(seed)=>deepseek.training.reset(seed)',seed);watch_paused()
            for _ in range(3):click('#next')
            check('Identical rewards show neutral zero-advantage indicators',page.evaluate('deepseek.training.current.stats.std===0') and page.locator('.advantage-cue').all_text_contents()==['No relative learning signal']*4 and all('Advantage = +0.00'==t for t in texts(page.locator('.advantage'))))
            reset();page.screenshot(path='/private/tmp/deepseek-policy-mobile.png',full_page=True)
            check('No JavaScript or MathJax errors',errors==[] and page.locator('mjx-merror').count()==0 and page.evaluate('deepseek.mathStatus.errors.length===0'))
            browser.close()
            print(json.dumps({'numerical_tests':len(numerical),'functional_checks':len(checks),'browser_errors':errors},indent=2))
    finally:
        server.shutdown()
if __name__=='__main__':run()
