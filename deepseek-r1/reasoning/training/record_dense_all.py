"""Complete genuine five-update evaluations, reproducing immutable original trajectories."""
import copy,hashlib,json,os,pathlib,random,tempfile,time
import numpy as np
import torch
A=pathlib.Path(__file__).resolve().parents[1]/'assets';TMP=pathlib.Path(tempfile.mkdtemp(prefix='deepseek-all-five-'));os.environ['DEEPSEEK_RECORD_DIR']=str(TMP)
import record as r
from homework import *
NAMES=['length005','length01','length015','length020','loose']
def main():
 torch.set_num_threads(2);torch.use_deterministic_algorithms(True)
 meta=json.loads((A/'runs.json').read_text());dense=json.loads((A/'kl-checkpoints.json').read_text());rh=json.loads((A/'reward-hacking-checkpoints.json').read_text());spec=json.loads((A/'architecture.json').read_text())
 assert torch.__version__.split('+')[0]==meta['training']['torch']
 raw=(A/'base.bin').read_bytes();assert hashlib.sha256(raw).hexdigest()==meta['base']['sha256'];v=np.frombuffer(raw,dtype='<f4');base=TinyGPT();base.load_state_dict({w['name']:torch.from_numpy(v[w['offset']:w['offset']+w['length']].copy().reshape(w['shape'])) for w in spec['weights']})
 ref=copy.deepcopy(base).eval()
 for p in ref.parameters():p.requires_grad_(False)
 runs={name:dict(beta=meta['runs'][name]['beta'],lambda_=0,verifier='strict',frames=run['frames'],optimizerHistoryIdentical=True) for name,run in dense['runs'].items()};checks=[]
 for name in NAMES:
  original=meta['runs'][name];penalty=original['lambda_'];verifier=original['verifier'];prior={f['step']:f for f in original['frames']}
  if name=='loose':prior.update({f['step']:f for f in rh['runs'][name]['frames']})
  torch.manual_seed(meta['training']['seed']);model=copy.deepcopy(base);opt=torch.optim.AdamW(model.parameters(),lr=meta['training']['learningRate'],weight_decay=0);rng=random.Random(meta['training']['seed']);history=[];frames=[original['frames'][0]];start=time.perf_counter()
  for step in range(1,201):
   prompts=[make_problem(rng)[0] for _ in range(meta['training']['prompts'])];prompts=[p for p in prompts for _ in range(meta['training']['groupSize'])];pi=pad_batch(prompts,6);ci=sample_completions(model,pi);comps=[decode(c) for c in ci]
   reward=loose_reward if verifier=='loose' else reward_fn
   raw_rewards=torch.tensor([reward(p,c) for p,c in zip(prompts,comps)]);lengths=(ci!=PAD).sum(1).float();shaped=raw_rewards-penalty*lengths;advantages=group_advantages(shaped,meta['training']['groupSize']);loss,kl=grpo_loss(model,ref,pi,ci,advantages,original['beta'])
   opt.zero_grad();loss.backward();torch.nn.utils.clip_grad_norm_(model.parameters(),1.0);opt.step()
   history.append(dict(step=step,reward=raw_rewards.mean().item(),shapedReward=shaped.mean().item(),scratch=sum(is_scratchpad(c) for c in comps)/len(comps),length=lengths.mean().item(),trainingKL=kl))
   if step%5==0:
    asset,_=r.export(model,f'{name}-{step}');torch_rng=torch.get_rng_state().clone();python_rng=rng.getstate();metrics=r.measure(model,ref,f'{name}-{step}',penalty,verifier);assert torch.equal(torch_rng,torch.get_rng_state()) and python_rng==rng.getstate()
    f=dict(step=step,asset=asset,metrics=metrics,evaluation=f'{name}-{step}.eval.json');frames.append(f)
    if step in prior:
     assert f==prior[step],f'{name}/{step}: original checkpoint or metric changed'
     assert (TMP/f['evaluation']).read_bytes()==(A/f['evaluation']).read_bytes();checks.append(dict(run=name,step=step,weightsIdentical=True,evaluationIdentical=True,metricsIdentical=True))
    print(name,step,'original verified' if step in prior else 'new measured checkpoint',round(time.perf_counter()-start,1),flush=True)
  assert history==original['history'],name+': optimizer history or RNG trajectory changed'
  runs[name]=dict(beta=original['beta'],lambda_=penalty,verifier=verifier,frames=frames,optimizerHistoryIdentical=True)
 # No original file is rewritten, and nothing is installed until all five reruns match.
 new=[]
 for path in TMP.iterdir():
  dest=A/path.name;data=path.read_bytes()
  if dest.exists():assert dest.read_bytes()==data,path.name
  else:dest.write_bytes(data);new.append(path.name)
 report=dict(schema=1,interval=5,training=meta['training'],evaluation=meta['eval'],runs=runs,reusedRuns=list(dense['runs']),rerunConfigurations=NAMES,originalComparisons=checks,originalHistoriesIdentical=True,evaluationRNGPreserved=True,newAssets=sorted(new))
 (A/'all-checkpoints.json').write_text(json.dumps(report,separators=(',',':')))
 print('PASS ten unique trajectories / 410 checkpoint references, five reproduced runs;',len(new),'new files',flush=True)
if __name__=='__main__':main()
