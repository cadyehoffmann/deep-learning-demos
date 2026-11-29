"""Check the homework estimator's direction, token mask and completion weighting."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'reasoning/training'))
import torch
import homework as h
policy,reference=object(),object();current=torch.tensor([[-2.,-3.,-4.],[-1.,-2.,-3.]],requires_grad=True);d=torch.tensor([[1.,8.,9.],[.2,.5,-.4]]);frozen=current.detach()+d
original=h.completion_logprobs
try:
 h.completion_logprobs=lambda model,*args:current if model is policy else frozen
 completions=torch.tensor([[1,h.PAD,h.PAD],[1,2,3]]);advantages=torch.zeros(2)
 loss,kl=h.grpo_loss(policy,reference,torch.zeros((2,6),dtype=torch.long),completions,advantages,.25)
 k=torch.exp(d)-d-1;expected=(k[0,0]+k[1].mean())/2
 assert abs(kl-expected.item())<1e-6
 assert abs(loss.item()-.25*expected.item())<1e-6
 assert abs(kl-(k[0,0]+k[1].sum()).item()/4)>1e-3,'A pooled token mean would misdescribe this implementation'
 loss.backward();assert torch.isfinite(current.grad).all()
 _,disabled=h.grpo_loss(policy,reference,torch.zeros((2,6),dtype=torch.long),completions,advantages,0);assert disabled==0
 print('PASS estimator direction, padding exclusion, equal completion weighting, coefficient, gradients and disabled training KL')
finally:h.completion_logprobs=original
