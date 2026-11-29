"""Retained transformer numerical checks plus static Pages-prefix compatibility.
A/B/C UI contracts are covered exhaustively in four-tabs-checks.py.
"""
import functools,http.server,json,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
PREFIX='/deep-learning-demos/deepseek-r1'
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
 def translate_path(self,path):return super().translate_path(path[len(PREFIX):] if path.startswith(PREFIX) else path)
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start();checks=0
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome');page=b.new_page(viewport={'width':1440,'height':1000},reduced_motion='reduce');errors=[];failed=[];requests=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url));page.on('response',lambda r:failed.append(r.url) if r.status>=400 else None);page.goto(f'http://127.0.0.1:{server.server_port}{PREFIX}/');page.locator('#reasoning').scroll_into_view_if_needed();page.wait_for_function('window.strategyLabs?.state.candidates&&!reasoningDemo.state.busy')
 def check(name,ok):
  global checks
  assert ok,name
  checks+=1;print('PASS',name,flush=True)
 check('All four whale tabs load under a GitHub Pages repository prefix',page.locator('[data-experiment]').count()==4 and page.locator('.r-tab-whale').count()==4 and not failed)
 check('Initial recorded UI does not download model weights',not any('.bin' in x for x in requests))
 fixtures=json.loads((ROOT/'reasoning/assets/parity.json').read_text())+json.loads((ROOT/'reasoning/assets/expanded-parity.json').read_text());diff=[]
 for f in fixtures:
  actual=page.evaluate('async f=>(await reasoningDemo.logits(f.file,f.prefix)).logits',f);error=max(abs(a-b) for a,b in zip(actual,f['logits']));diff.append(error);check('Original PyTorch logit fixture '+f['file']+' '+f['prefix'],error<.0002)
 result=page.evaluate("""async()=>{const m=await import('./reasoning/tinygpt.js'),spec=await fetch('reasoning/assets/architecture.json').then(r=>r.json()),buffer=await fetch('reasoning/assets/base.bin').then(r=>r.arrayBuffer()),model=new m.TinyGPT(spec,buffer),a=model.generate('3+8+6=',m.randomGenerator(123)),b=model.generate('3+8+6=',m.randomGenerator(123));let prefix='3+8+6=',error=0;for(const t of a.trace){const p=m.softmax(model.logits(prefix),true);error=Math.max(error,Math.abs(p[t.id]-t.probability));prefix+=m.VOCAB[t.id];}return {same:a.completion===b.completion,error,tokens:a.trace.length,completion:a.completion}}""")
 check('Autoregressive context and seeded generation remain genuine',result['same'] and result['error']<1e-12 and 1<=result['tokens']<=10)
 for width in [1440,1024,390,320]:
  page.set_viewport_size({'width':width,'height':1000})
  for tab in ['A','B','C','D']:
   page.locator('[data-experiment='+tab+']').click();page.wait_for_function('!reasoningDemo.state.busy');check(f'Prefix-safe {tab} at {width}px',page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
 page.route('https://**/*',lambda route:route.abort());page.reload();page.locator('#reasoning').scroll_into_view_if_needed();page.wait_for_function('window.strategyLabs?.state.candidates&&!reasoningDemo.state.busy');check('Recorded UI works without external ML runtime or CDN',page.locator('#lab-comparison .r-response').count()==2)
 check('No browser errors or missing local assets',not errors and not failed);b.close()
server.shutdown();print(json.dumps({'checks':checks,'maxLogitError':max(diff),'errors':errors,'failed':failed}));print('PASS',checks,'inference/prefix checks')
