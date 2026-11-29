"""Reproduce all five KL trajectories and record real evaluations every five updates.
Original assets are immutable. The complete original optimizer histories must match.
"""
import copy,hashlib,json,os,pathlib,random,tempfile,time
import numpy as np
import torch
A=pathlib.Path(__file__).resolve().parents[1]/'assets';TMP=pathlib.Path(tempfile.mkdtemp(prefix='deepseek-dense-kl-'));os.environ['DEEPSEEK_RECORD_DIR']=str(TMP)
import record as r
from homework import *
NAMES=['strict','beta025','beta050','beta075','beta1']
def main():
 torch.set_num_threads(2);torch.use_deterministic_algorithms(True)
 meta=json.loads((A/'runs.json').read_text());spec=json.loads((A/'architecture.json').read_text());legacy=json.loads((A/'reward-hacking-checkpoints.json').read_text())
 assert torch.__version__.split('+')[0]==meta['training']['torch']
 raw=(A/'base.bin').read_bytes();assert hashlib.sha256(raw).hexdigest()==meta['base']['sha256'];v=np.frombuffer(raw,dtype='<f4');base=TinyGPT()
 base.load_state_dict({w['name']:torch.from_numpy(v[w['offset']:w['offset']+w['length']].copy().reshape(w['shape'])) for w in spec['weights']})
 ref=copy.deepcopy(base).eval()
 for p in ref.parameters():p.requires_grad_(False)
 runs={};checks=[]
 for name in NAMES:
  original=meta['runs'][name];assert original['lambda_']==0 and original['verifier']=='strict'
  prior={f['step']:f for f in original['frames']}
  if name=='strict':prior.update({f['step']:f for f in legacy['runs']['strict']['frames']})
  torch.manual_seed(meta['training']['seed']);model=copy.deepcopy(base);opt=torch.optim.AdamW(model.parameters(),lr=meta['training']['learningRate'],weight_decay=0);rng=random.Random(meta['training']['seed']);history=[];frames=[original['frames'][0]];start=time.perf_counter()
  for step in range(1,201):
   prompts=[make_problem(rng)[0] for _ in range(32)];prompts=[p for p in prompts for _ in range(8)];pi=pad_batch(prompts,6);ci=sample_completions(model,pi);comps=[decode(c) for c in ci]
   rewards=torch.tensor([reward_fn(p,c) for p,c in zip(prompts,comps)]);lengths=(ci!=PAD).sum(1).float();advantages=group_advantages(rewards,8);loss,kl=grpo_loss(model,ref,pi,ci,advantages,original['beta'])
   opt.zero_grad();loss.backward();torch.nn.utils.clip_grad_norm_(model.parameters(),1.0);opt.step()
   history.append(dict(step=step,reward=rewards.mean().item(),shapedReward=rewards.mean().item(),scratch=sum(is_scratchpad(c) for c in comps)/256,length=lengths.mean().item(),trainingKL=kl))
   if step%5==0:
    asset,_=r.export(model,f'{name}-{step}');torch_rng=torch.get_rng_state().clone();python_rng=rng.getstate();metrics=r.measure(model,ref,f'{name}-{step}',0,'strict');assert torch.equal(torch_rng,torch.get_rng_state()) and python_rng==rng.getstate()
    frame=dict(step=step,asset=asset,metrics=metrics,evaluation=f'{name}-{step}.eval.json');frames.append(frame)
    if step in prior:
     assert frame==prior[step],f'{name}/{step}: original checkpoint or metric changed'
     assert (TMP/frame['evaluation']).read_bytes()==(A/frame['evaluation']).read_bytes()
     checks.append(dict(run=name,step=step,weightsIdentical=True,evaluationIdentical=True,metricsIdentical=True))
    print(name,step,'original verified' if step in prior else 'new measured checkpoint',round(time.perf_counter()-start,1),flush=True)
  assert history==original['history'],name+': training RNG trajectory changed'
  runs[name]=dict(beta=original['beta'],frames=frames,optimizerHistoryIdentical=True)
 # Install only after every original trajectory and checkpoint is verified.
 new=[]
 for path in TMP.iterdir():
  dest=A/path.name;content=path.read_bytes()
  if dest.exists():assert dest.read_bytes()==content,path.name
  else:dest.write_bytes(content);new.append(path.name)
 manifest=dict(schema=1,interval=5,training=meta['training'],evaluation=meta['eval'],runs=runs,originalComparisons=checks,originalHistoriesIdentical=True,evaluationRNGPreserved=True,newAssets=sorted(new))
 (A/'kl-checkpoints.json').write_text(json.dumps(manifest,separators=(',',':')))
 print('PASS five identical training trajectories; 205 real evaluation frames;',len(new),'new files',flush=True)
if __name__=='__main__':main()
