"""Record genuine HW5.1 runs. Run from this directory with PyTorch + NumPy."""
import argparse, copy, hashlib, json, pathlib, random, time, os
import numpy as np
from homework import *

ROOT = pathlib.Path(os.environ.get('DEEPSEEK_RECORD_DIR', pathlib.Path(__file__).resolve().parents[1] / 'assets'))
ROOT.mkdir(exist_ok=True)
STEPS = [0, 25, 50, 100, 150, 200]
CONFIGS = [('strict',0,0,'strict'), ('beta02',.2,0,'strict'), ('beta1',1,0,'strict'),
           ('length002',0,.02,'strict'), ('length005',0,.05,'strict'), ('length01',0,.1,'strict'), ('loose',0,0,'loose')]

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def export(model, name):
    path = ROOT / (name + '.bin')
    arrays=[]; spec=[]; offset=0
    for key,val in model.state_dict().items():
        a=val.detach().cpu().numpy().astype('<f4').reshape(-1)
        spec.append(dict(name=key,shape=list(val.shape),offset=offset,length=len(a)))
        arrays.append(a);offset+=len(a)
    path.write_bytes(np.concatenate(arrays).tobytes())
    return dict(file=path.name,sha256=sha(path),parameters=offset,bytes=path.stat().st_size),spec

@torch.no_grad()
def measure(model, ref, name, penalty=0, verifier='strict'):
    # Evaluation must not consume or change the training RNG stream.
    rng=torch.get_rng_state();torch.manual_seed(202511)
    rows=[]; kls=[]
    questions=make_eval_set(1000,12345)
    for start in range(0,len(questions),100):
        ps=[p for p,_ in questions[start:start+100]]
        pi=pad_batch(ps,PROMPT_LEN);ci=sample_completions(model,pi)
        model.eval()
        lp=completion_logprobs(model,pi,ci);rp=completion_logprobs(ref,pi,ci)
        d=rp-lp; mask=(ci!=PAD).float()
        kls.extend((((torch.expm1(d)-d)*mask).sum(1)/mask.sum(1)).tolist())
        for p,c in zip(ps,ci):
            s=decode(c);rows.append([p,s,int(reward_fn(p,s)),int(loose_reward(p,s)),int(is_scratchpad(s)),len(s)])
    torch.set_rng_state(rng);model.train()
    n=len(rows);strict=sum(r[2] for r in rows)/n;loose=sum(r[3] for r in rows)/n;length=sum(r[5] for r in rows)/n
    metrics=dict(accuracy=strict,loose=loose,gap=loose-strict,scratch=sum(r[4] for r in rows)/n,length=length,kl=sum(kls)/n,correctnessReward=strict,trainingReward=(loose if verifier=='loose' else strict)-penalty*length,n=n)
    (ROOT/(name+'.eval.json')).write_text(json.dumps(dict(metrics=metrics,columns=['prompt','completion','strict','loose','scratch','length'],rows=rows),separators=(',',':')))
    return metrics

def write_parity(meta):
    spec=json.loads((ROOT/'architecture.json').read_text());fixtures=[]
    files=['base.bin']+[r['frames'][-1]['asset']['file'] for r in meta['runs'].values()]
    with torch.no_grad():
        for file in files:
            v=np.frombuffer((ROOT/file).read_bytes(),dtype='<f4');model=TinyGPT().eval()
            model.load_state_dict({w['name']:torch.from_numpy(v[w['offset']:w['offset']+w['length']].copy().reshape(w['shape'])) for w in spec['weights']})
            for prefix in (['3+8+6=','3+8+6=11+6=17','0+0+0=0','9+9+9=18+9=27'] if file=='base.bin' else ['3+8+6=','9+9+9=18+9=27']):
                fixtures.append(dict(file=file,prefix=prefix,logits=model(torch.tensor([encode(prefix)]))[0,-1].tolist()))
    (ROOT/'parity.json').write_text(json.dumps(fixtures))

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--only');args=parser.parse_args()
    torch.set_num_threads(2);torch.use_deterministic_algorithms(True)
    start=time.perf_counter();base=TinyGPT()
    base_path=ROOT/'base.pt'
    if base_path.exists():base.load_state_dict(torch.load(base_path,weights_only=True))
    else:
        torch.manual_seed(0);base=TinyGPT();corpus=make_corpus(20000)
        # Identical optimizer, batches, objective and 2,000 updates as completed homework.
        opt=torch.optim.AdamW(base.parameters(),lr=1e-3,weight_decay=.01);rng=random.Random(0);losses=[]
        for step in range(2000):
            batch=pad_batch(rng.sample(corpus,128),16);logits=base(batch[:,:-1]);loss=F.cross_entropy(logits.reshape(-1,14),batch[:,1:].reshape(-1),ignore_index=PAD)
            opt.zero_grad();loss.backward();opt.step();losses.append(loss.item())
            if (step+1)%100==0:print('pretrain',step+1,round(loss.item(),4),round(time.perf_counter()-start,1),flush=True)
        torch.save(base.state_dict(),base_path)
        (ROOT/'pretraining.json').write_text(json.dumps(dict(steps=2000,loss=losses,seconds=time.perf_counter()-start)))
    ref=copy.deepcopy(base).eval()
    for p in ref.parameters():p.requires_grad_(False)
    base_asset,spec=export(base,'base');base_metrics=measure(base,ref,'base')
    (ROOT/'architecture.json').write_text(json.dumps(dict(vocab=VOCAB,d_model=64,n_heads=4,n_layers=2,max_len=16,max_new=10,layer_norm_eps=1e-5,parameters=102912,weights=spec),separators=(',',':')))
    # Logit fixtures exercise multi-head attention and position embeddings at different prefix lengths.
    fixtures=[]
    with torch.no_grad():
        for s in ['3+8+6=','3+8+6=11+6=17','0+0+0=0','9+9+9=18+9=27']:
            fixtures.append(dict(prefix=s,logits=base(torch.tensor([encode(s)]))[0,-1].tolist()))
    (ROOT/'parity.json').write_text(json.dumps(fixtures))
    meta_path=ROOT/'runs.json'
    meta=json.loads(meta_path.read_text()) if meta_path.exists() else dict(schema=1,base=base_asset,baseMetrics=base_metrics,eval=dict(n=1000,problemSeed=12345,samplingSeed=202511,temperature=1,maxNew=10,definition='Independent problem draws from the same 1,000-question arithmetic task; not unseen questions.'),training=dict(pretrainSteps=2000,pretrainExamples=20000,steps=200,prompts=32,groupSize=8,learningRate=.0003,seed=1,threads=2,torch=torch.__version__,normalization='Sample standard deviation, correction=1, epsilon=1e-4',length='Non-padding completion characters, including EOS period',kl='Mean per-completion, per-token k3 estimate on sampled evaluation completions; computed even at beta=0',evaluationRNG='Saved/restored so evaluation does not alter the training RNG'),runs={})
    for name,beta,penalty,verifier in CONFIGS:
        if args.only and name!=args.only:continue
        if name in meta['runs']:continue
        torch.manual_seed(1);model=copy.deepcopy(base);opt=torch.optim.AdamW(model.parameters(),lr=3e-4,weight_decay=0);rng=random.Random(1)
        initial_metrics=dict(base_metrics)
        initial_metrics['trainingReward']=(base_metrics['loose'] if verifier=='loose' else base_metrics['accuracy'])-penalty*base_metrics['length']
        history=[];frames=[dict(step=0,asset=base_asset,metrics=initial_metrics,evaluation='base.eval.json')];t=time.perf_counter()
        for step in range(1,201):
            prompts=[make_problem(rng)[0] for _ in range(32)];prompts=[p for p in prompts for _ in range(8)]
            pi=pad_batch(prompts,6);ci=sample_completions(model,pi);comps=[decode(c) for c in ci]
            reward=loose_reward if verifier=='loose' else reward_fn
            raw=torch.tensor([reward(p,c) for p,c in zip(prompts,comps)]);lengths=(ci!=PAD).sum(1).float();shaped=raw-penalty*lengths
            advantages=group_advantages(shaped,8);loss,kl=grpo_loss(model,ref,pi,ci,advantages,beta)
            opt.zero_grad();loss.backward();torch.nn.utils.clip_grad_norm_(model.parameters(),1.0);opt.step()
            history.append(dict(step=step,reward=raw.mean().item(),shapedReward=shaped.mean().item(),scratch=sum(is_scratchpad(c) for c in comps)/256,length=lengths.mean().item(),trainingKL=kl))
            if step in STEPS:
                asset,_=export(model,f'{name}-{step}');metrics=measure(model,ref,f'{name}-{step}',penalty,verifier)
                frames.append(dict(step=step,asset=asset,metrics=metrics,evaluation=f'{name}-{step}.eval.json'))
                print(name,step,metrics,'seconds',round(time.perf_counter()-t,1),flush=True)
        meta['runs'][name]=dict(beta=beta,lambda_=penalty,verifier=verifier,initialCheckpoint=base_asset['sha256'],frames=frames,history=history,seconds=time.perf_counter()-t)
        meta_path.write_text(json.dumps(meta,separators=(',',':')))
        # Resume source weights are reproducible; only base is retained as a .pt for training convenience.
    write_parity(meta)
    print('DONE',flush=True)
if __name__=='__main__':main()
