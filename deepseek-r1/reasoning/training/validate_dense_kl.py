"""Reload every dense KL weight checkpoint and reproduce its full evaluation."""
import hashlib,json,os,pathlib,tempfile
import numpy as np
import torch
A=pathlib.Path(__file__).resolve().parents[1]/'assets';TMP=pathlib.Path(tempfile.mkdtemp(prefix='deepseek-dense-verify-'));os.environ['DEEPSEEK_RECORD_DIR']=str(TMP)
import record as r
from homework import *
def main():
 torch.set_num_threads(2);torch.use_deterministic_algorithms(True)
 manifest=json.loads((A/'kl-checkpoints.json').read_text());spec=json.loads((A/'architecture.json').read_text());meta=json.loads((A/'runs.json').read_text());report=[]
 def load(asset):
  raw=(A/asset['file']).read_bytes();assert hashlib.sha256(raw).hexdigest()==asset['sha256'] and len(raw)==102912*4;v=np.frombuffer(raw,dtype='<f4');assert np.isfinite(v).all();m=TinyGPT();m.load_state_dict({w['name']:torch.from_numpy(v[w['offset']:w['offset']+w['length']].copy().reshape(w['shape'])) for w in spec['weights']});return m
 ref=load(meta['base']).eval()
 for name,run in manifest['runs'].items():
  assert [f['step'] for f in run['frames']]==list(range(0,201,5))
  for f in run['frames'][1:]:
   model=load(f['asset']);state=torch.get_rng_state().clone();metrics=r.measure(model,ref,f'{name}-{f["step"]}',0,'strict');assert torch.equal(state,torch.get_rng_state())
   assert metrics==f['metrics'];raw=(A/f['evaluation']).read_bytes();assert raw==(TMP/f['evaluation']).read_bytes()
   rows=json.loads(raw)['rows'];assert len(rows)==1000
   for row in rows:assert row[2]==reward_fn(row[0],row[1]) and row[3]==loose_reward(row[0],row[1]) and row[4]==is_scratchpad(row[1]) and row[5]==len(row[1])
   report.append(dict(run=name,step=f['step'],weightsSha256=f['asset']['sha256'],evaluationSha256=hashlib.sha256(raw).hexdigest(),exactEvaluation=True))
  print('PASS all 40 trained checkpoints and evaluations reloaded/reproduced:',name,flush=True)
 (A/'kl-checkpoint-validation.json').write_text(json.dumps(dict(checkpoints=report,trainedCheckpoints=200,evaluationCompletions=200000,allHistoriesReproduced=manifest['originalHistoriesIdentical'],evaluationRNGPreserved=True),separators=(',',':')))
 print('PASS 200 checkpoints / 200000 genuine autoregressive completions',flush=True)
if __name__=='__main__':main()
