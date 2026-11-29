"""Independent checkpoint reload, evaluation reproduction, and inference fixtures."""
import copy,hashlib,json,os,pathlib,tempfile
import numpy as np
import torch
A=pathlib.Path(__file__).resolve().parents[1]/'assets';TMP=pathlib.Path(tempfile.mkdtemp(prefix='deepseek-expanded-eval-'));os.environ['DEEPSEEK_RECORD_DIR']=str(TMP)
import record as r
from homework import *
def main():
 torch.set_num_threads(2);torch.use_deterministic_algorithms(True)
 meta=json.loads((A/'runs.json').read_text());spec=json.loads((A/'architecture.json').read_text())
 def load(asset):
  raw=(A/asset['file']).read_bytes();assert len(raw)==asset['bytes'] and hashlib.sha256(raw).hexdigest()==asset['sha256']
  values=np.frombuffer(raw,dtype='<f4');assert len(values)==102912 and np.isfinite(values).all()
  m=TinyGPT();m.load_state_dict({w['name']:torch.from_numpy(values[w['offset']:w['offset']+w['length']].copy().reshape(w['shape'])) for w in spec['weights']});return m
 ref=load(meta['base']).eval();report=[];fixtures=[]
 for name in ['beta025','beta050','beta075','length015','length020']:
  run=meta['runs'][name];assert [f['step'] for f in run['frames']]==[0,25,50,100,150,200] and len(run['history'])==200 and run['initialCheckpoint']==meta['base']['sha256']
  for f in run['frames'][1:]:
   model=load(f['asset']);metrics=r.measure(model,ref,f'{name}-{f["step"]}',run['lambda_'],'strict')
   assert metrics==f['metrics'];raw=(A/f['evaluation']).read_bytes();assert raw==(TMP/f['evaluation']).read_bytes()
   report.append(dict(run=name,step=f['step'],weightsSha256=f['asset']['sha256'],evaluationSha256=hashlib.sha256(raw).hexdigest(),evaluationReproduced=True))
   if f['step']==200:
    with torch.no_grad():
     for prefix in ['3+8+6=','9+9+9=18+9=27']:
      fixtures.append(dict(file=f['asset']['file'],prefix=prefix,logits=model(torch.tensor([encode(prefix)]))[0,-1].tolist()))
  print('PASS reload and exact evaluation reproduction:',name,flush=True)
 (A/'expanded-validation.json').write_text(json.dumps(dict(checkpoints=report,finiteWeights=True,allEvaluationBytesIdentical=True),indent=2))
 (A/'expanded-parity.json').write_text(json.dumps(fixtures))
 print('PASS: 25 trained checkpoints, 25000 exact recorded evaluation completions, 10 browser parity fixtures',flush=True)
if __name__=='__main__':main()
