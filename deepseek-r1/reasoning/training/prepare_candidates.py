"""Build provisional, source-exact A/B/C example sets for explicit user review.
No experimental asset is changed. Exact records, configurations and hashes are retained.
"""
import hashlib,json,pathlib,re,itertools
A=pathlib.Path(__file__).resolve().parents[1]/'assets';META=json.loads((A/'runs.json').read_text())
def records(run,frame):
 raw=(A/frame['evaluation']).read_bytes();data=json.loads(raw);out=[]
 for i,row in enumerate(data['rows']):
  p,c,ok,loose,scratch,tokens=row
  direct=bool(re.fullmatch(r'\d+\.',c));m=re.fullmatch(r'(\d+)\+(\d+)=(\d+)\.',c);nums=list(map(int,p[:-1].split('+')))
  clean=direct or bool(m and int(m[2])==nums[2])
  if not clean:continue
  out.append(dict(prompt=p,completion=c,answer=sum(nums),correct=bool(ok),strategy='scratchpad' if scratch else 'direct',tokens=tokens,run='base' if frame['step']==0 else run,step=frame['step'],beta=0 if frame['step']==0 else META['runs'][run]['beta'],lambda_=0 if frame['step']==0 else META['runs'][run]['lambda_'],checkpointKL=frame['metrics']['kl'],evaluation=frame['evaluation'],rowIndex=i,evaluationSha256=hashlib.sha256(raw).hexdigest(),correctIntermediate=bool(m and int(m[1])==nums[0]+nums[1])))
 return out

def diverse(pool,n,used):
 chosen=[]
 for _ in range(n):
  options=[s for s in pool if s[0]['prompt'] not in used]
  if not options:raise ValueError('Insufficient clean question diversity')
  def score(s):return (10*all(int(x)>0 for x in s[0]['prompt'][:-1].split('+'))+3*sum(r['correctIntermediate'] for r in s)+2*all(r['step']==0 for r in s))
  s=max(options,key=score);chosen.append(s);used.add(s[0]['prompt'])
 return chosen

def main():
 pairpool=[]
 # Both members of each pair come from the same run and checkpoint.
 for run in ['strict','length002','length005','length01']:
  for frame in META['runs'][run]['frames']:
   grouped={}
   for r in records(run,frame):grouped.setdefault(r['prompt'],[]).append(r)
   for rows in grouped.values():
    for direct in [r for r in rows if r['strategy']=='direct']:
     for scratch in [r for r in rows if r['strategy']=='scratchpad']:
      if direct['tokens']<scratch['tokens']:pairpool.append([direct,scratch])
 tabs={};combos=[(True,True),(False,True),(True,False),(False,False)]
 for tab in ['A','C']:
  sets=[];used=set()
  for combo in combos:
   pool=[p for p in pairpool if tuple(r['correct'] for r in p)==combo]
   for pair in diverse(pool,5,used):sets.append(dict(category=f'{int(combo[0])}/{int(combo[1])}',prompt=pair[0]['prompt'],answer=pair[0]['answer'],responses=pair))
  tabs[tab]=sets
 # A matched draw index gives the same question across these genuine final checkpoints.
 runs=['strict','beta025','beta050','beta075','beta1'];lookup=[]
 for run in runs:lookup.append({r['rowIndex']:r for r in records(run,META['runs'][run]['frames'][-1])})
 pool=[[x[i] for x in lookup] for i in sorted(set.intersection(*(set(x) for x in lookup)))]
 categories=[('all-correct',lambda p:all(r['correct'] for r in p)),('stronger-correct',lambda p:not p[0]['correct'] and p[-1]['correct']),('weaker-correct',lambda p:p[0]['correct'] and not p[-1]['correct']),('mixed',lambda p:not all(r['correct'] for r in p) and not(p[0]['correct']!=p[-1]['correct']))]
 used=set();sets=[];availability={}
 for name,pred in categories:
  group=[p for p in pool if pred(p)];availability[name]=len(group)
  # Real data determine whether a category can supply five distinct questions.
  n=min(5,len({p[0]['prompt'] for p in group}-used))
  for p in diverse(group,n,used):sets.append(dict(category=name,prompt=p[0]['prompt'],answer=p[0]['answer'],responses=p))
 for p in diverse(pool,20-len(sets),used):sets.append(dict(category='additional-realistic-variation',prompt=p[0]['prompt'],answer=p[0]['answer'],responses=p))
 tabs['B']=sets
 report=dict(status='provisional-awaiting-user-approval',description='Candidate sets selected for education, never for training response playback or aggregate metrics.',tabs=tabs,klCandidateAvailability=availability,configurations={k:dict(beta=v['beta'],lambda_=v['lambda_']) for k,v in META['runs'].items()})
 (A/'concept-candidates.json').write_text(json.dumps(report,indent=2))
 lines=['# Provisional Demo 2 example candidates','','**Awaiting user approval.** These are genuine, unchanged original completions. They are deliberately selected for instruction, not estimates of performance. Raw periods are retained here and in the manifest. Source indices are zero-based. Candidate comparisons do not establish causal effects.','','Primary runs: KL β = 0, 0.25, 0.50, 0.75, 1.00; length λ = 0, 0.05, 0.10, 0.15, 0.20. Earlier β = 0.20 and λ = 0.02 runs remain preserved. New coefficient runs use the same audited pipeline and experimental conditions.']
 for tab in ['A','B','C']:
  lines+=['',f'## Tab {tab}: 20 candidate sets','']
  for i,s in enumerate(tabs[tab],1):
   lines += [f'### {i}. `{s["prompt"]}` · true answer {s["answer"]} · {s["category"]}','','| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |','|---|---|---|---:|---|---:|---|---:|---:|']
   for r in s['responses']:lines.append(f"| `{r['completion']}` | {'Yes' if r['correct'] else 'No'} | {r['strategy']} | {r['tokens']} | {r['run']} · β={r['beta']} · λ={r['lambda_']} | {r['step']} | `{r['evaluation']}` | {r['rowIndex']} | {r['checkpointKL']:.9f} |")
 lines+=['','## Notes','','A and C include five examples of each correctness pairing, with both responses taken from the same checkpoint. B uses all five primary KL configurations at update 200, with matched question indices and realistic variations; individual examples are not evidence of a distribution-level effect. All token counts include the original period when present.','',f'Available clean matched KL draw categories: `{availability}`.','', 'The approved Reward Hacking examples are untouched. Please approve these candidate IDs or specify replacements before the A/B/C collections are finalized.']
 (A.parent/'candidate-examples-review.md').write_text('\n'.join(lines)+'\n');print('Prepared 20 provisional sets per tab; B availability:',availability)
if __name__=='__main__':main()
