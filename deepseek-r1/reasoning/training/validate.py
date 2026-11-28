"""Recompute every headline metric and validate the exported TinyGPT assets."""
import hashlib, json, math, pathlib, sys
import torch, numpy as np
from homework import *
ROOT=pathlib.Path(__file__).resolve().parents[1]/'assets'
def close(a,b,tol=1e-6):assert abs(a-b)<=tol,(a,b)
def main():
    torch.set_num_threads(2)
    meta=json.loads((ROOT/'runs.json').read_text());spec=json.loads((ROOT/'architecture.json').read_text())
    assert sum(p.numel() for p in TinyGPT().parameters())==spec['parameters']==102912
    base=TinyGPT();base.load_state_dict(torch.load(ROOT/'base.pt',weights_only=True));base.eval()
    assert reward_fn('3+8+6=','11+6=17.')==1
    assert reward_fn('3+8+6=','11+6=18.')==0
    assert loose_reward('3+8+6=','17+1=18.')==1
    assert reward_fn('3+8+6=','17+1=18.')==0
    assert loose_reward('0+1+1=','12.')==1 # substring, not integer equality
    assert reward_fn('0+1+1=','12.')==0
    assert loose_reward('3+8+6=','18.17')==0
    assert extract_answer('17')==17 and extract_answer('17+0.') is None
    r=torch.tensor([1.,1.,1.,0.]);a=group_advantages(r,4)
    assert torch.allclose(a,(r-r.mean())/(r.std()+1e-4))
    assert torch.equal(group_advantages(torch.ones(8),8),torch.zeros(8))
    close(1-.1*7,.3)
    assert torch.all(torch.expm1(torch.tensor([0.,1.,-1.]))-torch.tensor([0.,1.,-1.])>=0)
    assets={meta['base']['file']:meta['base']};evaluations={};total_rows=0;false_accepts={}
    for name,run in meta['runs'].items():
        assert run['initialCheckpoint']==meta['base']['sha256']
        for h in run['history']:close(h['shapedReward'],h['reward']-run['lambda_']*h['length'])
        assert len(run['history'])==200 and [f['step'] for f in run['frames']]==[0,25,50,100,150,200]
        assert run['frames'][0]['asset']['sha256']==meta['base']['sha256']
        for frame in run['frames']:
            asset=frame['asset'];assets[asset['file']]=asset
            e=json.loads((ROOT/frame['evaluation']).read_text());rows=e['rows'];n=len(rows);assert n==1000;total_rows+=n
            for p,s,strict,loose,scratch,length in rows:
                assert strict==reward_fn(p,s) and loose==loose_reward(p,s) and scratch==is_scratchpad(s) and length==len(s)
                assert 1<=length<=10 and all(c in VOCAB[:-1] for c in s)
                assert '.' not in s[:-1] and (s.endswith('.') or length==10)
            m=frame['metrics'];evaluations[asset['file']]=(rows,m['kl']);close(m['accuracy'],sum(r[2] for r in rows)/n);close(m['loose'],sum(r[3] for r in rows)/n)
            close(m['gap'],sum(r[3]-r[2] for r in rows)/n);close(m['scratch'],sum(r[4] for r in rows)/n);close(m['length'],sum(r[5] for r in rows)/n)
            close(m['trainingReward'],(m['loose'] if run['verifier']=='loose' else m['accuracy'])-run['lambda_']*m['length'])
            assert m['kl']>=0
        false_accepts[name]=round(run['frames'][-1]['metrics']['gap']*1000)
    for file,a in assets.items():
        buf=(ROOT/file).read_bytes();assert hashlib.sha256(buf).hexdigest()==a['sha256'];assert len(buf)==102912*4
        v=np.frombuffer(buf,dtype='<f4');assert np.isfinite(v).all();model=TinyGPT();weights={w['name']:torch.from_numpy(v[w['offset']:w['offset']+w['length']].copy().reshape(w['shape'])) for w in spec['weights']};model.load_state_dict(weights);model.eval()
        # Independently recompute every displayed KL from the checkpoint and saved completions.
        rows,expected_kl=evaluations[file];estimates=[]
        with torch.no_grad():
            for start in range(0,1000,100):
                chunk=rows[start:start+100];pi=pad_batch([r[0] for r in chunk],6);ci=pad_batch([r[1] for r in chunk],10)
                d=completion_logprobs(base,pi,ci)-completion_logprobs(model,pi,ci);mask=(ci!=PAD).float()
                estimates.extend((((torch.expm1(d)-d)*mask).sum(1)/mask.sum(1)).tolist())
        close(sum(estimates)/len(estimates),expected_kl,2e-6)
    # A real gradient step must favor a positively advantaged completion over a negative one.
    probe=copy.deepcopy(base).train();pi=pad_batch(['3+8+6=']*2,6);ci=pad_batch(['11+6=17.','27.'],10)
    before=completion_logprobs(probe,pi,ci).detach();opt=torch.optim.SGD(probe.parameters(),lr=.01)
    loss,_=grpo_loss(probe,base,pi,ci,torch.tensor([1.,-1.]),.1);loss.backward();opt.step()
    after=completion_logprobs(probe,pi,ci).detach();mask=ci!=PAD
    assert after[0][mask[0]].sum()>before[0][mask[0]].sum() and after[1][mask[1]].sum()<before[1][mask[1]].sum()
    # Independent logit fixtures and output-weight orientation.
    for f in json.loads((ROOT/'parity.json').read_text()):
        v=np.frombuffer((ROOT/f['file']).read_bytes(),dtype='<f4');fixture_model=TinyGPT().eval()
        fixture_model.load_state_dict({w['name']:torch.from_numpy(v[w['offset']:w['offset']+w['length']].copy().reshape(w['shape'])) for w in spec['weights']})
        actual=fixture_model(torch.tensor([encode(f['prefix'])]))[0,-1].detach().tolist()
        assert max(abs(a-b) for a,b in zip(actual,f['logits']))<2e-4
    result=dict(checkpoints=len(assets),evaluatedRows=total_rows,finalFalseAccepts=false_accepts,parameters=102912)
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
