"""Demo 2 browser regression, transformer parity, playback races and Pages-prefix checks."""
import functools, http.server, json, threading, time
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]
class Handler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self,path):
        if path.startswith('/deep-learning-demos/'):path=path[len('/deep-learning-demos'):]
        return super().translate_path(path)
    def log_message(self,*args):pass

def run():
    server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(ROOT)))
    threading.Thread(target=server.serve_forever,daemon=True).start();checks=[];errors=[];failed=[]
    def check(name,value):
        assert value,name
        checks.append(name);print('PASS',name,flush=True)
    try:
      with sync_playwright() as p:
        browser=p.chromium.launch(channel='chrome',headless=True)
        page=browser.new_page(viewport={'width':1440,'height':1000},reduced_motion='reduce')
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('response',lambda r:failed.append(r.url) if r.status>=400 and '127.0.0.1' in r.url else None)
        url=f'http://127.0.0.1:{server.server_port}/deep-learning-demos/deepseek-r1/'
        page.goto(url);page.emulate_media(reduced_motion='no-preference');page.locator('.lesson-next').click();page.wait_for_function('Math.abs(document.getElementById("reasoning").getBoundingClientRect().top)<3')
        check('Lesson transition navigates to and focuses Demo 2',page.locator('#reasoning-title').evaluate('(e)=>e===document.activeElement') and 'four possible responses' in page.locator('.lesson-comparison').inner_text())
        page.emulate_media(reduced_motion='reduce')
        page.wait_for_function('window.reasoningDemo?.state.data && !reasoningDemo.state.busy && reasoningDemo.state.examples',timeout=30000)
        snap=lambda:page.evaluate('reasoningDemo.snapshot')
        def idle():page.wait_for_function('!reasoningDemo.state.busy',timeout=30000)
        def choose(e):
            page.locator('[data-experiment='+e+']').click();idle()
            assert page.evaluate("[...document.querySelectorAll('[data-experiment]')].every(b=>getComputedStyle(b.querySelector('.r-tab-whale')).backgroundColor===(b.getAttribute('aria-pressed')==='true'?'rgb(16, 24, 39)':'rgb(77, 107, 254)'))"),'Tab whale colors do not follow the selected experiment'
        check('Actual checkpoint loaded under a GitHub Pages repository prefix',snap()['frame']['asset']['parameters']==102912 and not failed)
        check('Whale tabs use the requested labels instead of letter badges',page.locator('[data-experiment]').all_text_contents()==[' Learning to Reason',' KL Regularization',' Penalizing Length',' Reward Hacking'])
        check('Tab whales reuse the local asset with navy active and blue inactive colors',page.evaluate("(()=>{const asset=document.querySelector('.policy-whale').src;return [...document.querySelectorAll('[data-experiment]')].every(b=>{const i=b.querySelector('.r-tab-whale'),s=getComputedStyle(i);return i.getAttribute('aria-hidden')==='true'&&s.maskImage.includes(asset)&&s.opacity==='1'&&s.backgroundColor===(b.getAttribute('aria-pressed')==='true'?'rgb(16, 24, 39)':'rgb(77, 107, 254)')&&i.getBoundingClientRect().width<=22})})()"))
        check('Only one Demo 2 visualization and four experiment selectors',page.locator('#reasoning .r-panel').count()==1 and page.locator('[data-experiment]').count()==4)
        check('Primary question is prominent and technically grounded','Will a model learn to show its work' in page.locator('#r-investigation').inner_text() and 'pretraining' in page.locator('#r-description').inner_text())
        check('Initial checkpoint is the shared base',snap()['frame']['asset']['sha256']==page.evaluate('reasoningDemo.state.data.base.sha256'))
        check('Fresh generation uses real non-padding tokens and ends at EOS or cap',all(1<=len(r['completion'])<=10 and '_' not in r['completion'] and (r['completion'].endswith('.') or len(r['completion'])==10) for r in snap()['examples']))
        fixtures=page.evaluate("fetch('reasoning/assets/parity.json').then(r=>r.json())")
        differences=[]
        for f in fixtures:
            logits=page.evaluate('async f=>(await reasoningDemo.logits(f.file,f.prefix)).logits',f)
            differences.append(max(abs(a-b) for a,b in zip(logits,f['logits'])))
        check('KV-cached browser transformer matches PyTorch logits for base and all seven final checkpoints',max(differences)<.0002)
        numerical=page.evaluate("""async()=>{const m=await import('./reasoning/tinygpt.js');return {strict:m.verdict('3+8+6=','11+6=17.').strict,loose:m.verdict('3+8+6=','17+1=18.'),substring:m.verdict('0+1+1=','12.'),period:m.verdict('3+8+6=','18.17'),shaped:m.shapedReward(true,7,.1),kl:m.k3(-2,-2),klPositive:m.k3(-1,-2),seeded:JSON.stringify([m.randomGenerator(42)(),m.randomGenerator(42)()])};}""")
        check('Browser strict and loose verifiers preserve homework semantics',numerical['strict'] and numerical['loose']['loose'] and not numerical['loose']['strict'] and numerical['substring']['loose'] and not numerical['substring']['strict'] and not numerical['period']['loose'])
        check('Length-shaped reward and stable k3 estimator are numerical',abs(numerical['shaped']-.3)<1e-12 and numerical['kl']==0 and numerical['klPositive']>0)
        autoregression=page.evaluate("""async()=>{const m=await import('./reasoning/tinygpt.js'),spec=await fetch('reasoning/assets/architecture.json').then(r=>r.json()),buffer=await fetch('reasoning/assets/base.bin').then(r=>r.arrayBuffer()),model=new m.TinyGPT(spec,buffer);const a=model.generate('3+8+6=',m.randomGenerator(42)),b=model.generate('3+8+6=',m.randomGenerator(42));let prefix='3+8+6=',maxError=0;for(const token of a.trace){const p=m.softmax(model.logits(prefix),true);maxError=Math.max(maxError,Math.abs(p[token.id]-token.probability));prefix+=m.VOCAB[token.id];}return {same:a.completion===b.completion,maxError,tokens:a.trace.length};}""")
        check('Seeded generation is reproducible and each token uses its actual preceding context',autoregression['same'] and autoregression['maxError']<1e-12 and 1<=autoregression['tokens']<=10)
        check('Training conditions match the recorded metadata',page.evaluate("(()=>{const t=reasoningDemo.state.data.training,s=document.getElementById('r-fixed-conditions').textContent;return t.prompts===32&&t.groupSize===8&&t.steps===200&&s.includes('32 questions × 8 responses')&&s.includes('256 completions/update')&&s.includes('KL β = 0')&&s.includes('Length penalty λ = 0')})()"))
        check('Evaluation sample count is separate from training groups','1,000 question draws × 1 completion each = 1,000 completions' in page.locator('#r-evaluation-count').inner_text())
        check('Correctness reward and no extra scratchpad reward are prominent',page.locator('#r-reward-rules').is_visible() and 'Reward = 1' in page.locator('#r-reward-rules').inner_text() and 'Reward = 0' in page.locator('#r-reward-rules').inner_text() and 'no additional reward' in page.locator('#r-reward-rules').inner_text())
        check('Implementation note is concise and playback controls are explicit',page.locator('.r-implementation').inner_text()=='Training checkpoints are precomputed for fast visualization. Responses are generated from the selected model in your browser.' and page.locator('.r-actions button').all_text_contents()==['Watch training','Pause','Step','Reset'])
        check('Conclusion is not revealed at the base model',page.locator('#r-observation-title').inner_text()=='What to notice')
        page.locator('#r-next').evaluate('(e)=>{e.click();e.click()}');idle()
        check('Step advances once to the next genuine saved model',snap()['index']==1 and snap()['frame']['step']==25 and snap()['examples'][1]['file']=='strict-25.bin' and not snap()['playing'])
        page.locator('#r-next').click();idle()
        check('Second step advances to 50 actual completed updates',snap()['frame']['step']==50 and '50 / 200' in page.locator('#r-step').inner_text())
        page.locator('#r-reset').click();idle()
        # Drive genuine visible playback, including a pause while generation is pending.
        page.locator('#r-play').click();page.wait_for_function('reasoningDemo.state.index>=1');page.locator('#r-pause').click();idle();i=snap()['index'];page.wait_for_timeout(2800)
        check('Pause does not advance to another checkpoint',snap()['index']==i and not snap()['playing'])
        paused_file=snap()['frame']['asset']['file'];page.locator('#r-sample').click();idle()
        check('Paused checkpoint supports fresh sampling without restarting',snap()['index']==i and snap()['examples'][1]['file']==paused_file and not snap()['playing'])
        page.evaluate('window.checkpointTimes=[];window.lastRecordedIndex=reasoningDemo.state.index;window.checkpointMonitor=setInterval(()=>{if(reasoningDemo.state.index!==lastRecordedIndex){lastRecordedIndex=reasoningDemo.state.index;checkpointTimes.push(performance.now())}},10)')
        page.locator('#r-play').click();page.wait_for_function('reasoningDemo.state.index===5 && !reasoningDemo.state.busy && !reasoningDemo.state.playing',timeout=25000)
        cadence=page.evaluate('clearInterval(checkpointMonitor);checkpointTimes.slice(1).map((t,i)=>t-checkpointTimes[i])')
        check('Default playback gives each saved checkpoint about 2.5 seconds',len(cadence)>=2 and all(2300<=d<=6000 for d in cadence))
        check('Final A conclusion answers with actual measured changes',page.locator('#r-observation-title').inner_text()=='What did the model learn?' and all(t in page.locator('#r-notice').inner_text() for t in ['61.8%','97.0%','50.9%','99.5%','pretraining']))
        check('Playback finishes at an actual 200-update checkpoint',snap()['frame']['step']==200 and snap()['frame']['metrics']['accuracy']==.97)
        check('Headline values use the 1,000-completion evaluation',page.locator('[data-metric=accuracy] strong').inner_text()=='97.0%' and snap()['frame']['metrics']['n']==1000)
        check('Sampled output belongs to the selected checkpoint',snap()['examples'][1]['file']=='strict-200.bin')
        before=page.locator('#r-metrics').inner_text();page.locator('#r-sample').click();idle()
        check('Sampling changes examples without changing evaluation metrics',before==page.locator('#r-metrics').inner_text())
        check('Correctness outlines and displayed verdicts agree with real samples',page.evaluate("reasoningDemo.state.examples.every((r,i)=>document.getElementById('r-'+(i?'trained':'base')+'-card').dataset.correct===String(r.verdict.strict))"))
        choose('B');page.locator('#r-config').select_option('beta1');idle()
        check('KL coefficient is connected to Demo 1 with a plain-language control description','Demo 1' in page.locator('#r-description').inner_text() and 'Higher β' in page.locator('#r-parameter-help').inner_text())
        check('KL selection uses supported runs and resets to the same base',snap()['index']==0 and snap()['run']=='beta1' and page.locator('#r-config option').count()==3 and page.locator('[data-metric=kl]').count()==1)
        page.locator('#r-play').click();page.wait_for_function('reasoningDemo.state.index>=1');page.locator('#r-reset').click();idle();page.wait_for_timeout(1400)
        check('Reset cancels pending playback and restores the base checkpoint',snap()['index']==0 and not snap()['playing'] and snap()['examples'][1]['file']=='base.bin')
        # A stale in-flight inference or playback callback cannot advance the new experiment.
        page.locator('#r-play').click();page.locator('[data-experiment=C]').click();page.locator('#r-config').select_option('length01');idle();page.wait_for_timeout(1800)
        check('Experiment switching rejects stale playback and inference results',snap()['experiment']=='C' and snap()['run']=='length01' and snap()['index']==0 and not snap()['playing'] and snap()['examples'][1]['file']=='base.bin')
        check('Length reward equation is visible next to the training change',page.locator('#r-reward-equation').is_visible() and 'Number of generated tokens' in page.locator('#r-reward-equation').inner_text())
        check('Length penalty separates correctness and shaped reward', 'Shaped reward' in page.locator('#r-trained-reward').inner_text() and 'shaped training reward' in page.locator('#r-notice').inner_text())
        for experiment,config in [('B','strict'),('B','beta02'),('B','beta1'),('C','strict'),('C','length002'),('C','length005'),('C','length01'),('D','strict')]:
            choose(experiment);page.locator('#r-config').select_option(config);idle()
            for _ in range(5):page.locator('#r-next').click();idle()
            check(f'{config} reveals a conclusion grounded in its own metrics',page.locator('#r-observation-title').inner_text()=='What did the model learn?' and f"{100*snap()['frame']['metrics']['accuracy']:.1f}%" in page.locator('#r-notice').inner_text())
            if experiment=='B':check(f'{config} conclusion cites measured KL',f"{snap()['frame']['metrics']['kl']:.3f}" in page.locator('#r-notice').inner_text())
            if experiment=='C':check(f'{config} conclusion cites measured response length and scratchpad usage',f"{snap()['frame']['metrics']['length']:.2f}" in page.locator('#r-notice').inner_text() and f"{100*snap()['frame']['metrics']['scratch']:.1f}%" in page.locator('#r-notice').inner_text())
            if experiment=='D':check('Strict training example receives zero training reward despite loose acceptance','strict verifier → Reward = 0' in page.locator('#r-actual-reward').inner_text() and snap()['examples'][1]['evaluation']=='strict-200.eval.json' and 'no reward' in page.locator('#r-notice').inner_text())
            check(f'{config} completes with its own checkpoint and genuine recorded metrics',snap()['examples'][1]['file']==config+'-200.bin' and snap()['frame']['step']==200)
        choose('D');page.locator('#r-play').click();page.wait_for_function('reasoningDemo.state.index===5 && !reasoningDemo.state.playing && !reasoningDemo.state.busy',timeout=25000)
        page.wait_for_function('reasoningDemo.state.examples?.[0]?.source==="recorded"')
        check('Loose and strict rates are evaluated on identical completions',page.locator('[data-metric=loose] strong').inner_text()=='98.1%' and page.locator('[data-metric=accuracy] strong').inner_text()=='85.9%' and page.locator('[data-metric=gap] strong').inner_text()=='12.2 points')
        check('Only the selected loose verifier supplies training rewards','Training reward supplied by: Loose verifier' in page.locator('#r-training-reward').inner_text() and 'loose verifier → Reward = 1' in page.locator('#r-actual-reward').inner_text() and 'Evaluation check' in page.locator('#r-base-reward').inner_text())
        check('Final D conclusion uses paired actual acceptance rates',page.locator('#r-observation-title').inner_text()=='What did the model learn?' and all(t in page.locator('#r-notice').inner_text() for t in ['98.1%','85.9%','12.2','122']))
        check('Actual verifier exploit is prominent and labeled as recorded', 'Recorded evaluation false positive' in page.locator('#r-example-source').inner_text() and 'not generated live' in page.locator('#r-example-source').inner_text())
        check('Both verifier cards judge the identical recorded completion',page.locator('#r-base-output').text_content()==page.locator('#r-trained-output').text_content()==snap()['examples'][1]['completion'])
        check('False positive receives green loose reward and red strict reward',page.locator('#r-base-card').get_attribute('data-correct')=='true' and page.locator('#r-trained-card').get_attribute('data-correct')=='false' and page.locator('#r-base-reward').inner_text().startswith('Reward = 1') and page.locator('#r-trained-reward').inner_text().startswith('Reward = 0'))
        check('Verifier exploit highlights answer substring and invalid final field',page.locator('#r-trained-output .r-match').count()>0 and page.locator('#r-trained-output .r-invalid').count()>0)
        check('Recorded completion belongs to the selected checkpoint evaluation',page.evaluate("async()=>{const s=reasoningDemo.snapshot,e=s.examples[1],data=await fetch('reasoning/assets/'+s.frame.evaluation).then(r=>r.json());return e.evaluation===s.frame.evaluation&&data.rows.some(r=>r[0]===e.prompt&&r[1]===e.completion&&r[3]===1&&r[2]===0)}"))
        check('Toy claims distinguish imperfect verification and baseline accuracy','exceeded' in page.locator('#r-notice').inner_text() and 'base' in page.locator('#r-notice').inner_text())
        page.locator('#r-details-open').click();check('Optional math dialog opens with reward and paper context',page.locator('#r-details').evaluate('(e)=>e.matches(":modal")') and page.locator('#r-details a[href*="arxiv"]').count()==3)
        page.keyboard.press('Escape');check('Math dialog dismisses and restores focus',page.locator('#r-details').is_hidden() and page.locator('#r-details-open').evaluate('(e)=>e===document.activeElement'))
        for width in [1440,1024,768,390]:
            page.set_viewport_size({'width':width,'height':1000});page.locator('#reasoning').scroll_into_view_if_needed();page.wait_for_timeout(100)
            check(f'No page or response text overflow at {width}px',page.evaluate("document.documentElement.scrollWidth<=innerWidth && [...document.querySelectorAll('#reasoning .r-output')].every(e=>e.scrollWidth<=e.clientWidth+1)"))
            page.locator('#r-details-open').click();check(f'Details fit viewport at {width}px',page.locator('#r-details').evaluate('(e)=>{const r=e.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth&&r.top>=0&&r.bottom<=innerHeight}'));page.keyboard.press('Escape')
            page.locator('#reasoning').screenshot(path=f'/private/tmp/deepseek-reasoning-{width}.png')
        check('Reduced motion removes token animations',page.locator('.r-token').first.evaluate('(e)=>getComputedStyle(e).animationName==="none"'))
        # Check animated token reveal without using artificial model responses.
        page.emulate_media(reduced_motion='no-preference');page.locator('#r-sample').click();page.wait_for_function('reasoningDemo.state.busy');geometry=page.locator('.r-responses').bounding_box();scroll=page.evaluate('scrollY');idle()
        check('Token reveal preserves response geometry and scroll position',geometry==page.locator('.r-responses').bounding_box() and scroll==page.evaluate('scrollY'))
        check('Normal-motion reveal keeps samples and evaluation state aligned',snap()['examples'][1]['file']=='loose-200.bin' and page.locator('#r-trained-output').text_content()==snap()['examples'][1]['completion'])
        page.locator('#r-sample').evaluate('(e)=>{e.click();document.getElementById("r-reset").click()}');idle();page.wait_for_timeout(500)
        check('Reset during fresh inference restores a recorded example without stale replacement',snap()['index']==0 and all(e.get('source')=='recorded' for e in snap()['examples']) and 'not generated live' in page.locator('#r-example-source').inner_text())
        check('Demo 1 remains independent and available',page.evaluate('deepseek.training.history.length===0 && deepseek.activity==="idle"'))
        check('No local missing assets or browser exceptions',not errors and not failed)
        timings=page.evaluate('reasoningDemo.state.performance')
        page.route('https://**/*',lambda route:route.abort())
        page.reload();page.locator('#reasoning').scroll_into_view_if_needed()
        page.wait_for_function('window.reasoningDemo?.state.examples && !reasoningDemo.state.busy',timeout=30000)
        check('Fresh session runs with external CDNs blocked and no ML runtime download',snap()['examples'][1]['file']=='base.bin' and not snap()['busy'])
        result=dict(checks=len(checks),maxLogitError=max(differences),inferenceMilliseconds=timings,errors=errors,failed=failed)
        Path('/private/tmp/deepseek-reasoning-browser-results.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2));browser.close()
    finally:server.shutdown()
if __name__=='__main__':run()
