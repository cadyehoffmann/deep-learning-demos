"""Reload all ten five-update experiments and reproduce every saved trained evaluation."""
import hashlib,json,os,pathlib,tempfile
import numpy as np
import torch
A=pathlib.Path(__file__).resolve().parents[1]/'assets';TMP=pathlib.Path(tempfile.mkdtemp(prefix='deepseek-all-verify-'));os.environ['DEEPSEEK_RECORD_DIR']=str(TMP)
import record as r
from homework import *
def main():
 torch.set_num_threads(2);torch.use_deterministic_algorithms(True)
 data=json.loads((A/'all-checkpoints.json').read_text());meta=json.loads((A/'runs.json').read_text());spec=json.loads((A/'architecture.json').read_text());report=[]
 def load(asset):
  raw=(A/asset['file']).read_bytes();assert len(raw)==411648 and hashlib.sha256(raw).hexdigest()==asset['sha256'];v=np.frombuffer(raw,dtype='<f4');assert np.isfinite(v).all();model=TinyGPT();model.load_state_dict({w['name']:torch.from_numpy(v[w['offset']:w['offset']+w['length']].copy().reshape(w['shape'])) for w in spec['weights']});return model
 ref=load(meta['base']).eval()
 for name,run in data['runs'].items():
  assert [f['step'] for f in run['frames']]==list(range(0,201,5))
  for f in run['frames'][1:]:
   model=load(f['asset']);before=torch.get_rng_state().clone();metrics=r.measure(model,ref,f'{name}-{f["step"]}',run['lambda_'],run['verifier']);assert torch.equal(before,torch.get_rng_state());assert metrics==f['metrics'];raw=(A/f['evaluation']).read_bytes();assert raw==(TMP/f['evaluation']).read_bytes();rows=json.loads(raw)['rows'];assert len(rows)==1000
   for row in rows:assert row[2]==reward_fn(row[0],row[1]) and row[3]==loose_reward(row[0],row[1]) and row[4]==is_scratchpad(row[1]) and row[5]==len(row[1])
   report.append(dict(run=name,step=f['step'],weightsSha256=f['asset']['sha256'],evaluationSha256=hashlib.sha256(raw).hexdigest(),exactEvaluation=True))
  print('PASS all 40 trained checkpoints reproduced:',name,flush=True)
 (A/'all-checkpoint-validation.json').write_text(json.dumps(dict(configurations=10,trainedCheckpoints=400,evaluationCompletions=400000,checkpoints=report,allHistoriesReproduced=data['originalHistoriesIdentical'],evaluationRNGPreserved=True),separators=(',',':')))
 print('PASS 400 trained checkpoints / 400000 byte-identical autoregressive completions',flush=True)
if __name__=='__main__':main()
