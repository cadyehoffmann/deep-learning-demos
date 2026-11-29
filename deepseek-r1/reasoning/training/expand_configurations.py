"""Add requested coefficient runs using the audited recording pipeline.
Loads the unchanged pretrained float32 checkpoint; preserves every existing run/asset.
Run with the same pinned PyTorch/NumPy environment as record.py.
"""
import copy,hashlib,json,os,pathlib,random,tempfile,time,sys
import numpy as np
import torch
ASSETS=pathlib.Path(__file__).resolve().parents[1]/'assets'
STAGING=pathlib.Path(tempfile.mkdtemp(prefix='deepseek-coefficients-'))
os.environ['DEEPSEEK_RECORD_DIR']=str(STAGING)
import record as r
from homework import *
CONFIGS=[('beta025',.25,0),('beta050',.50,0),('beta075',.75,0),('length015',0,.15),('length020',0,.20)]
def main():
 torch.set_num_threads(2);torch.use_deterministic_algorithms(True)
 verify='--verify' in sys.argv;meta=json.loads((ASSETS/'runs.json').read_text());spec=json.loads((ASSETS/'architecture.json').read_text())
 assert torch.__version__.split('+')[0]==meta['training']['torch'],(torch.__version__,meta['training']['torch'])
 raw=(ASSETS/'base.bin').read_bytes();assert hashlib.sha256(raw).hexdigest()==meta['base']['sha256']
 base=TinyGPT();v=np.frombuffer(raw,dtype='<f4');base.load_state_dict({w['name']:torch.from_numpy(v[w['offset']:w['offset']+w['length']].copy().reshape(w['shape'])) for w in spec['weights']})
 ref=copy.deepcopy(base).eval()
 for p in ref.parameters():p.requires_grad_(False)
 report=[]
 for name,beta,penalty in CONFIGS:
  if name in meta['runs'] and not verify:
   existing=meta['runs'][name];assert existing['beta']==beta and existing['lambda_']==penalty and existing['verifier']=='strict' and existing['initialCheckpoint']==meta['base']['sha256']
   report.append(dict(run=name,metrics=existing['frames'][-1]['metrics']));print('Preserved existing',name,flush=True);continue
  torch.manual_seed(meta['training']['seed']);model=copy.deepcopy(base);opt=torch.optim.AdamW(model.parameters(),lr=meta['training']['learningRate'],weight_decay=0);rng=random.Random(meta['training']['seed']);history=[]
  initial=dict(meta['baseMetrics']);initial['trainingReward']=initial['accuracy']-penalty*initial['length']
  frames=[dict(step=0,asset=meta['base'],metrics=initial,evaluation='base.eval.json')];start=time.perf_counter()
  for step in range(1,201):
   prompts=[make_problem(rng)[0] for _ in range(32)];prompts=[p for p in prompts for _ in range(8)]
   pi=pad_batch(prompts,6);ci=sample_completions(model,pi);comps=[decode(c) for c in ci]
   raw_rewards=torch.tensor([reward_fn(p,c) for p,c in zip(prompts,comps)]);lengths=(ci!=PAD).sum(1).float();final_rewards=raw_rewards-penalty*lengths
   advantages=group_advantages(final_rewards,8);loss,kl=grpo_loss(model,ref,pi,ci,advantages,beta)
   opt.zero_grad();loss.backward();torch.nn.utils.clip_grad_norm_(model.parameters(),1.0);opt.step()
   history.append(dict(step=step,reward=raw_rewards.mean().item(),shapedReward=final_rewards.mean().item(),scratch=sum(is_scratchpad(c) for c in comps)/256,length=lengths.mean().item(),trainingKL=kl))
   if step in r.STEPS:
    asset,_=r.export(model,f'{name}-{step}');before=torch.get_rng_state().clone();metrics=r.measure(model,ref,f'{name}-{step}',penalty,'strict');assert torch.equal(before,torch.get_rng_state())
    frames.append(dict(step=step,asset=asset,metrics=metrics,evaluation=f'{name}-{step}.eval.json'));print(name,step,metrics,'seconds',round(time.perf_counter()-start,1),flush=True)
  # Install only new files after completing a whole run. Never rewrite original files.
  for frame in frames[1:]:
   for file in [frame['asset']['file'],frame['evaluation']]:
    target=ASSETS/file;content=(STAGING/file).read_bytes()
    if target.exists():assert target.read_bytes()==content,file
    else:target.write_bytes(content)
  if verify:
   assert frames==meta['runs'][name]['frames'],name+' frames differ'
   assert history==meta['runs'][name]['history'],name+' optimizer history differs'
   report.append(dict(run=name,weightsAndEvaluationsIdentical=True,optimizerHistoryIdentical=True));continue
  meta['runs'][name]=dict(beta=beta,lambda_=penalty,verifier='strict',initialCheckpoint=meta['base']['sha256'],frames=frames,history=history,seconds=time.perf_counter()-start)
  (ASSETS/'runs.json').write_text(json.dumps(meta,separators=(',',':')))
  report.append(dict(run=name,metrics=frames[-1]['metrics']))
 (ASSETS/('expanded-reproduction.json' if verify else 'expanded-configurations.json')).write_text(json.dumps(dict(configurations=CONFIGS,training=meta['training'],evaluation=meta['eval'],results=report,evaluationRNGPreserved=True),indent=2))
 print('DONE',flush=True)
if __name__=='__main__':main()
