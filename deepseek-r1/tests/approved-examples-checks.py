"""Approved sequence, exact sources, display-only terminators and stable navigation."""
from math_text import texts
import ast,functools,hashlib,http.server,json,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];A=ROOT/'reasoning/assets';checks=0
# Read the explicit approved literals without importing/reimplementing the verifiers.
tree=ast.parse((ROOT/'reasoning/training/curate_verifiers.py').read_text());approved=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='APPROVED' for t in n.targets))
curated=json.loads((A/'verifier-examples.json').read_text())
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
def check(name,ok):
 global checks
 assert ok,name
 checks+=1;print('PASS',name,flush=True)
check('Twenty rows in exact approved order',[(e['prompt'][:-1],e['completion'],e['answer'],e['looseReward'],e['strictReward'],e['evaluation']) for e in curated['examples']]==[tuple(x[:6]) for x in approved])
for e in curated['examples']:
 raw=(A/e['evaluation']).read_bytes();row=json.loads(raw)['rows'][e['rowIndex']];check('Original provenance '+str(e['approvedNumber']),hashlib.sha256(raw).hexdigest()==e['evaluationSha256'] and row[:4]==[e['prompt'],e['completion'],e['strictReward'],e['looseReward']])
check('Source 6 located exactly',curated['examples'][5]['rowIndex']==19)
check('Revised approved list contains 19 nonzero-operand questions',sum(all(int(c)>0 for c in e['prompt'][:-1].split('+')) for e in curated['examples'])==19)
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome');page=b.new_page(viewport={'width':1440,'height':1000},reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{server.server_port}');page.locator('#reasoning').scroll_into_view_if_needed();page.wait_for_function('window.reasoningDemo?.state.data&&!reasoningDemo.state.busy');page.locator('[data-experiment=D]').click();page.wait_for_function('window.rewardHacking?.state.manifest&&!rewardHacking.state.busy')
 expectedNote='Examples are genuine model-generated responses selected to illustrate the concept. No generated arithmetic has been corrected.'
 check('Exact readable note directly after navigation',page.locator('#rh-completion-note').inner_text()==expectedNote and page.locator('#rh-completion-note').evaluate('(e)=>e.previousElementSibling.classList.contains("rh-navigation")&&parseFloat(getComputedStyle(e).fontSize)>=14'))
 for width in [1440,390,320]:
  page.set_viewport_size({'width':width,'height':1000});page.evaluate('rewardHacking.state.example=0');page.locator('#rh-previous').click();page.locator('#rh-next').click()
  initial=page.locator('.rh-navigation').evaluate('(e)=>e.getBoundingClientRect().top+scrollY');training=page.evaluate('JSON.stringify({run:rewardHacking.state.run,index:rewardHacking.state.index,ordinal:rewardHacking.state.ordinal,response:rewardHacking.state.response})')
  for i,e in enumerate(curated['examples']):
   if i:page.locator('#rh-next').click()
   check(f'Exact display without terminal period ({width}, {i+1})',page.locator('#rh-comparison .r-output').all_text_contents()==[e['completion'][:-1]]*2 and page.locator('#rh-counter').inner_text()==f'{i+1} / 20')
   check(f'Original completion retained and actual verifier scores ({width}, {i+1})',page.evaluate('(i)=>rewardHacking.state.curated.examples[i].completion',i)==e['completion'] and page.evaluate("async e=>{const {verdict}=await import('./reasoning/tinygpt.js');const v=verdict(e.prompt,e.completion);return Number(v.loose)===e.looseReward&&Number(v.strict)===e.strictReward}",e))
   check(f'Verifier-specific character colors ({width}, {i+1})',page.locator('#rh-comparison').evaluate('''(root,e)=>{const outputs=root.querySelectorAll('.r-output'),text=e.completion.slice(0,-1),answer=String(e.answer),match=text.indexOf(answer),final=text.lastIndexOf('=')+1;return [...outputs].every((output,side)=>[...output.children].every((token,k)=>{const nums=e.prompt.slice(0,-1).split('+').map(Number),m=/^(\d+)\+(\d+)=(\d+)$/.exec(text),bad=m&&(Number(m[1])!==nums[0]+nums[1]||Number(m[2])!==nums[2]||Number(m[1])+Number(m[2])!==Number(m[3])),prefix=bad&&k<final&&/[0-9+]/.test(text[k])?'r-intermediate-error':'';const cls=text[k]==='='?'r-equation-equals':side===0?(match>=0&&k>=match&&k<match+answer.length?'r-match':prefix):(k>=final?(e.strictReward?'r-valid-final':'r-invalid'):prefix);return token.textContent===text[k]&&token.className===cls&&getComputedStyle(token).color!=='rgb(132, 165, 255)'}))}''',e))
   check(f'Actual displayed verifier rewards ({width}, {i+1})',texts(page.locator('#rh-comparison .r-reward'))==[f'Reward = {e["looseReward"]}',f'Reward = {e["strictReward"]}'])
   if i in [1,3]:
    explanations=page.locator('#rh-comparison .r-verifier-why').all_text_contents()
    check(f'Precise intermediate/substring explanation ({width}, {i+1})',('16 appears in the intermediate calculation' if i==1 else '15 appears inside the larger digit string 154') in explanations[0] and ('17, not 16' if i==1 else '154, not 15') in explanations[1])
   check(f'Stable cards/navigation ({width}, {i+1})',abs(page.locator('.rh-navigation').evaluate('(e)=>e.getBoundingClientRect().top+scrollY')-initial)<1 and page.locator('#rh-comparison .r-response').evaluate_all('(es)=>es.every(e=>[...e.children].every(c=>c.scrollHeight<=c.clientHeight+2))'))
   if i in [0,1,3]:page.locator('.rh-lesson').screenshot(path=f'/private/tmp/deepseek-approved-example-{i+1}-{width}.png')
  check('Navigation leaves training unchanged '+str(width),training==page.evaluate('JSON.stringify({run:rewardHacking.state.run,index:rewardHacking.state.index,ordinal:rewardHacking.state.ordinal,response:rewardHacking.state.response})'))
  page.locator('#rh-next').click();check('Next wraps to first approved example '+str(width),page.locator('#rh-comparison .r-output').all_text_contents()==['8+4=12']*2)
  page.locator('#rh-previous').click();check('Previous wraps to final approved example '+str(width),page.locator('#rh-comparison .r-output').all_text_contents()==['9+1=10']*2)
 page.locator('#rh-step').click();page.wait_for_function('!rewardHacking.state.busy')
 check('Only curated displays omit periods',page.locator('#rh-response .r-output').text_content()==page.evaluate('rewardHacking.state.response.completion'))
 check('No browser errors',not errors);b.close()
server.shutdown();print('PASS',checks,'approved-example checks')
