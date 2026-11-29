"""Independently recompute strategy metrics from unchanged original completions."""
import json,pathlib,re,hashlib
ROOT=pathlib.Path(__file__).resolve().parents[1];A=ROOT/'assets';meta=json.loads((A/'runs.json').read_text());out={}
for run in [name for name,value in meta['runs'].items() if value['verifier']=='strict']:
 result=[]
 for f in meta['runs'][run]['frames']:
  raw=(A/f['evaluation']).read_bytes();rows=json.loads(raw)['rows'];d=[];s=[]
  for row in rows:
   body=row[1].split('.')[0];field=body.split('=')[-1];answer=sum(map(int,row[0][:-1].split('+')));correct=bool(re.fullmatch(r'\d+',field)) and int(field)==answer;scratch='=' in body
   assert correct==bool(row[2]) and scratch==bool(row[4]) and len(row[1])==row[5]
   (s if scratch else d).append(correct)
  n=len(rows);du=len(d)/n;su=len(s)/n;da=sum(d)/len(d) if d else None;sa=sum(s)/len(s) if s else None;overall=(sum(d)+sum(s))/n;mean_length=sum(len(r[1]) for r in rows)/n;weighted=du*(da or 0)+su*(sa or 0)
  assert abs(overall-weighted)<1e-12
  assert overall==f['metrics']['accuracy'] and su==f['metrics']['scratch'] and mean_length==f['metrics']['length']
  final_reward=overall-meta['runs'][run]['lambda_']*mean_length;assert abs(final_reward-f['metrics']['trainingReward'])<1e-12
  result.append(dict(step=f['step'],evaluation=f['evaluation'],sha256=hashlib.sha256(raw).hexdigest(),n=n,directCount=len(d),scratchCount=len(s),directAccuracy=da,scratchAccuracy=sa,directUsage=du,scratchUsage=su,accuracy=overall,weightedAccuracy=weighted,meanLength=mean_length,meanFinalReward=final_reward,kl=f['metrics']['kl']))
 out[run]=result
(ROOT/'strategy-metrics-validation.json').write_text(json.dumps(dict(runs=out,definition='Scratchpad: equals sign before first period. Correctness: original strict final-integer parser. Tokens: original completion characters including EOS.',originalEvaluationsUnchanged=True),indent=2))
print('PASS:',sum(len(frames) for frames in out.values()),'configuration/checkpoint metric sets and weighted identities match recorded evaluations.')
