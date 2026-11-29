"""Reproduce audited runs and add every-ten-update Reward Hacking checkpoints.
Writes new assets only after all original weights, evaluations and training logs match.
"""
import copy, hashlib, json, os, pathlib, random, tempfile
import numpy as np
import torch
ASSETS=pathlib.Path(__file__).resolve().parents[1]/'assets'
STAGING=pathlib.Path(tempfile.mkdtemp(prefix='deepseek-checkpoints-'))
os.environ['DEEPSEEK_RECORD_DIR']=str(STAGING)
import record as r
from homework import *
def main():
 torch.set_num_threads(2);torch.use_deterministic_algorithms(True)
 meta=json.loads((ASSETS/'runs.json').read_text());spec=json.loads((ASSETS/'architecture.json').read_text())
 base=TinyGPT();v=np.frombuffer((ASSETS/'base.bin').read_bytes(),dtype='<f4')
 base.load_state_dict({w['name']:torch.from_numpy(v[w['offset']:w['offset']+w['length']].copy().reshape(w['shape'])) for w in spec['weights']})
 ref=copy.deepcopy(base).eval()
 for p in ref.parameters():p.requires_grad_(False)
 extended={};comparisons=[]
 for name in ['strict','loose']:
  run=meta['runs'][name];torch.manual_seed(meta['training']['seed']);model=copy.deepcopy(base);opt=torch.optim.AdamW(model.parameters(),lr=meta['training']['learningRate'],weight_decay=0);rng=random.Random(meta['training']['seed'])
  frames=[run['frames'][0]];history=[]
  for step in range(1,201):
   prompts=[make_problem(rng)[0] for _ in range(32)];prompts=[p for p in prompts for _ in range(8)]
   pi=pad_batch(prompts,6);ci=sample_completions(model,pi);comps=[decode(c) for c in ci]
   reward=loose_reward if name=='loose' else reward_fn
   raw=torch.tensor([reward(p,c) for p,c in zip(prompts,comps)]);lengths=(ci!=PAD).sum(1).float();advantages=group_advantages(raw,8)
   loss,kl=grpo_loss(model,ref,pi,ci,advantages,0);opt.zero_grad();loss.backward();torch.nn.utils.clip_grad_norm_(model.parameters(),1.0);opt.step()
   history.append(dict(step=step,reward=raw.mean().item(),shapedReward=raw.mean().item(),scratch=sum(is_scratchpad(c) for c in comps)/256,length=lengths.mean().item(),trainingKL=kl))
   if step%10==0 or step in r.STEPS:
    asset,_=r.export(model,f'{name}-{step}');before=torch.get_rng_state().clone();metrics=r.measure(model,ref,f'{name}-{step}',0,name)
    assert torch.equal(before,torch.get_rng_state()),'Evaluation changed training RNG'
    frame=dict(step=step,asset=asset,metrics=metrics,evaluation=f'{name}-{step}.eval.json')
    original=next((f for f in run['frames'] if f['step']==step),None)
    if original:
     assert asset==original['asset'],f'{name}-{step}: weights differ'
     assert (STAGING/frame['evaluation']).read_bytes()==(ASSETS/frame['evaluation']).read_bytes(),f'{name}-{step}: evaluation differs'
     assert metrics==original['metrics'],f'{name}-{step}: metrics differ'
     comparisons.append(dict(run=name,step=step,sha256=asset['sha256'],evaluationIdentical=True))
    if step%10==0:frames.append(frame)
    print(name,step,'verified' if original else 'new',flush=True)
  assert history==run['history'],f'{name}: training history differs'
  extended[name]=dict(frames=frames)
 # Validate everything before copying any additional assets; original assets are immutable.
 originalNames={name for run in meta['runs'].values() for frame in run['frames'] for name in [frame['asset']['file'],frame['evaluation']]}
 new=[]
 for f in STAGING.iterdir():
  target=ASSETS/f.name
  if target.exists():assert target.read_bytes()==f.read_bytes(),f'Existing asset differs: {f.name}'
  else:target.write_bytes(f.read_bytes())
  if f.name not in originalNames:new.append(f.name)
 report=dict(schema=1,training=meta['training'],evaluation=meta['eval'],runs=extended,originalComparisons=comparisons,newAssets=sorted(new),evaluationRNGPreserved=True,originalHistoriesIdentical=True)
 (ASSETS/'reward-hacking-checkpoints.json').write_text(json.dumps(report,separators=(',',':')))
 print('PASS: all original weights, evaluations and histories identical;',len(new),'new assets; staging',STAGING,flush=True)
if __name__=='__main__':main()
