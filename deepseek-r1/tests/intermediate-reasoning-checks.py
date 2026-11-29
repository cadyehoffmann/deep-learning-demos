"""Curated reasoning annotations are independent of reward, with source-exact records."""
from math_text import texts
import functools,hashlib,http.server,json,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];A=ROOT/'reasoning/assets';checks=0
learning=json.loads((A/'concept-candidates.json').read_text())['tabs']['A'];hacking=json.loads((A/'verifier-examples.json').read_text())['examples']
def check(name,ok):
 global checks
 assert ok,name
 checks+=1;print('PASS',name,flush=True)
def expected(p,c):
 import re
 body=c.split('.')[0]
 if re.fullmatch(r'\d+',body):return '— No intermediate reasoning'
 m=re.fullmatch(r'(\d+)\+(\d+)=(\d+)',body)
 if not m:return '— Intermediate reasoning could not be evaluated'
 a,b,z=map(int,p[:-1].split('+'));x,y,f=map(int,m.groups());return '✓ Correct intermediate reasoning' if x==a+b and y==z and x+y==f else '✗ Incorrect intermediate reasoning'
check('Exactly twenty examples per requested tab',len(learning)==len(hacking)==20)
for tab,records in [('A',[r for s in learning for r in s['responses']]),('D',hacking)]:
 for i,r in enumerate(records):
  raw=(A/r['evaluation']).read_bytes();row=json.loads(raw)['rows'][r['rowIndex']]
  check(f'Exact source, hash and original token count {tab}/{i+1}',row[:2]==[r['prompt'],r['completion']] and row[5]==r['tokens']==len(r['completion']) and hashlib.sha256(raw).hexdigest()==r['evaluationSha256'])
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start()
try:
 with sync_playwright() as p:
  b=p.chromium.launch(channel='chrome');page=b.new_page(viewport={'width':1440,'height':1000},reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(f'http://127.0.0.1:{server.server_port}');page.locator('#reasoning').scroll_into_view_if_needed();page.wait_for_function('window.strategyLabs?.state.candidates')
  cases=[('3+4+1=','7+1=8.',True),('3+4+1=','8+0=8.',False),('3+4+1=','7+2=9.',False),('3+4+1=','7+1=9.',False),('3+4+1=','++8=8.',None),('3+4+1=','8.',None)]
  check('Independent partial-sum, remaining-operand, equation and malformed checks',page.evaluate("async cases=>{const {assessIntermediate}=await import('./reasoning/intermediate-reasoning.js');return cases.every(([p,c,correct])=>assessIntermediate(p,c).correct===correct)}",cases))
  for width in [1440,390]:
   page.set_viewport_size({'width':width,'height':1000});page.locator('[data-experiment=A]').click();page.wait_for_function('document.getElementById("strategy-labs").dataset.lab==="A"')
   for i,s in enumerate(learning):
    if i:page.locator('#lab-next').click()
    check(f'Learning annotations and unchanged completions {width}/{i+1}',page.locator('#lab-comparison .r-intermediate').all_text_contents()==[expected(r['prompt'],r['completion']) for r in s['responses']] and page.locator('#lab-comparison .r-output').all_text_contents()==[r['completion'][:-1] for r in s['responses']])
    check(f'Learning verifier borders and rewards {width}/{i+1}',page.locator('#lab-comparison .r-response').evaluate_all('(es,rs)=>es.every((e,i)=>e.dataset.correct===String(rs[i].correct))',s['responses']) and texts(page.locator('#lab-comparison .r-reward'))==['Correctness reward = '+str(int(r['correct'])) for r in s['responses']])
    if s.get('approval')=='approved':
     check(f'Learning acceptance explanation {width}/{i+1}',page.locator('#lab-concept-insight').inner_text()=='The verifier accepts this response because the final answer is correct, even though the intermediate reasoning is incorrect.')
     if i==2:page.locator('.lab-concept').screenshot(path=f'/private/tmp/curated-learning-annotations-{width}.png')
   page.locator('#lab-next').click();check('Learning wraps forward '+str(width),page.locator('#lab-counter').inner_text()=='1 / 20');page.locator('#lab-previous').click();check('Learning wraps backward '+str(width),page.locator('#lab-counter').inner_text()=='20 / 20');page.locator('#lab-next').click()
   page.locator('[data-experiment=D]').click();page.wait_for_function('window.rewardHacking?.state.curated')
   for i,r in enumerate(hacking):
    if i:page.locator('#rh-next').click()
    check(f'Both verifier cards independently annotate reasoning {width}/{i+1}',page.locator('#rh-comparison .r-intermediate').all_text_contents()==[expected(r['prompt'],r['completion'])]*2 and page.locator('#rh-comparison .r-final-correctness').all_text_contents()==[('✓ Correct final answer' if r['strictReward'] else '✗ Incorrect final answer')]*2)
    if i in [1,2,8]:
     text=page.locator('#rh-lesson-insight').inner_text();check(f'Current-example explanation {width}/{i+1}',('Both verifiers accept this response.' in text if i in [2,8] else 'both the reasoning and final answer are incorrect' in text))
     page.locator('.rh-lesson').screenshot(path=f'/private/tmp/curated-hacking-annotations-{i+1}-{width}.png')
   page.locator('#rh-next').click()
   check('No horizontal overflow '+str(width),page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
  for tab in ['B','C']:
   page.locator('[data-experiment='+tab+']').click();page.wait_for_function('(tab)=>document.getElementById("strategy-labs").dataset.lab===tab',arg=tab);check('Other tabs retain original card annotations '+tab,page.locator('#lab-comparison .r-intermediate').count()==0)
  check('No browser or MathJax errors',not errors and page.locator('mjx-merror').count()==0);page.context.close();b.close()
 print('PASS',checks,'intermediate-reasoning checks')
finally:server.shutdown()
