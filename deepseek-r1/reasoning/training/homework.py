# Extracted from the completed HW5.1 notebook; see README.md for provenance.
import copy, math, random, time
import torch
import torch.nn as nn
import torch.nn.functional as F
def tqdm(it, **kwargs): return it


VOCAB = list("0123456789+=.") + ["_"]

stoi = {ch: i for i, ch in enumerate(VOCAB)}

itos = {i: ch for ch, i in stoi.items()}

PAD, EOS = stoi["_"], stoi["."]

PROMPT_LEN = 6

MAX_NEW = 10

def encode(s):
    return [stoi[c] for c in s]

def decode(ids):
    return "".join(itos[int(i)] for i in ids if int(i) != PAD)

def make_problem(rng):
    a, b, c = rng.randint(0, 9), rng.randint(0, 9), rng.randint(0, 9)
    return f"{a}+{b}+{c}=", a + b + c

rng = random.Random(0)

def corrupt(x, rng):
    '''Return a plausible *wrong* answer near x.'''
    while True:
        y = x + rng.choice([-10, -2, -1, 1, 2, 10])
        if 0 <= y <= 30 and y != x:
            return y

def teacher_completion(prompt, answer, rng, p_scratch=0.5, p_direct_ok=0.5, p_scratch_ok=0.9):
    '''Write a solution in the scratchpad style (probability p_scratch) or the direct style.'''
    a, b, c = (int(x) for x in prompt[:-1].split("+"))
    if rng.random() < p_scratch:
        final = answer if rng.random() < p_scratch_ok else corrupt(answer, rng)
        return f"{a + b}+{c}={final}."
    final = answer if rng.random() < p_direct_ok else corrupt(answer, rng)
    return f"{final}."

def make_corpus(n, seed=0, **teacher_kw):
    rng = random.Random(seed)
    out = []
    for _ in range(n):
        p, ans = make_problem(rng)
        out.append(p + teacher_completion(p, ans, rng, **teacher_kw))
    return out

def extract_answer(completion):
    '''Return the final number in a completion as an int, or None if there is no well-formed number.'''
    # ----- TODO: Student Implementation Starts Here -----
    # Steps:
    #   1. body = everything before the first "."      e.g. "11+6=17."  ->  "11+6=17"
    body = completion.split(".")[0] # split on the first "."
    #   2. candidate = the text after the last "="       e.g. "11+6=17"   ->  "17"   (a direct answer "17" has no "=")
    candidate = body.split("=")[-1] # split on the last "="
    #   3. return int(candidate) if it is all digits, otherwise None       e.g. "1x" -> None,  "" -> None
    if candidate.isdigit():
      return int(candidate)
    return None

def is_scratchpad(completion):
    '''True if the completion shows a partial sum before the final answer (used for analysis only).'''
    return "=" in completion.split(".")[0]

def reward_fn(prompt, completion):
    '''Verifiable reward: 1.0 if the completion's final number equals the true sum, else 0.0.'''
    a, b, c = (int(x) for x in prompt[:-1].split("+"))
    # ----- TODO: Student Implementation Starts Here -----
    # r(x, y) = 1 if extract_answer(y) == a + b + c else 0.   Note that None never equals an int.
    if extract_answer(completion) == a + b + c:
      return 1.0
    else:
      return 0.0

class Block(nn.Module):
    def __init__(self, d, n_heads):
        super().__init__()
        self.ln1 = nn.LayerNorm(d)
        self.attn = nn.MultiheadAttention(d, n_heads, batch_first=True)
        self.ln2 = nn.LayerNorm(d)
        self.mlp = nn.Sequential(nn.Linear(d, 4 * d), nn.GELU(), nn.Linear(4 * d, d))

    def forward(self, x):
        T = x.size(1)
        causal = torch.triu(torch.ones(T, T, dtype=torch.bool, device=x.device), diagonal=1)
        h = self.ln1(x)
        a, _ = self.attn(h, h, h, attn_mask=causal, need_weights=False)
        x = x + a
        return x + self.mlp(self.ln2(x))

class TinyGPT(nn.Module):
    def __init__(self, vocab_size=len(VOCAB), d_model=64, n_heads=4, n_layers=2, max_len=PROMPT_LEN + MAX_NEW):
        super().__init__()
        self.tok = nn.Embedding(vocab_size, d_model)
        self.pos = nn.Embedding(max_len, d_model)
        self.blocks = nn.ModuleList(Block(d_model, n_heads) for _ in range(n_layers))
        self.ln = nn.LayerNorm(d_model)
        self.head = nn.Linear(d_model, vocab_size, bias=False)

    def forward(self, idx):
        T = idx.size(1)
        x = self.tok(idx) + self.pos(torch.arange(T, device=idx.device))
        for blk in self.blocks:
            x = blk(x)
        return self.head(self.ln(x))

def pad_batch(strings, length):
    '''Right-pad a list of strings into a (B, length) tensor of token ids.'''
    ids = torch.full((len(strings), length), PAD, dtype=torch.long)
    for i, s in enumerate(strings):
        e = encode(s)
        ids[i, :len(e)] = torch.tensor(e)
    return ids

def pretrain(model, corpus, steps=2000, batch_size=128, lr=1e-3, seed=0):
    rng = random.Random(seed)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=0.01)
    losses = []
    for step in tqdm(range(steps), desc="Pretraining"):
        batch = pad_batch(rng.sample(corpus, batch_size), PROMPT_LEN + MAX_NEW)
        logits = model(batch[:, :-1])
        target = batch[:, 1:]
        loss = F.cross_entropy(logits.reshape(-1, logits.size(-1)), target.reshape(-1), ignore_index=PAD)
        opt.zero_grad(); loss.backward(); opt.step()
        losses.append(loss.item())
    return losses

@torch.no_grad()
def sample_completions(model, prompt_ids, max_new=MAX_NEW, temperature=1.0, greedy=False):
    '''Autoregressively sample completions.  Returns completion ids (B, max_new), PAD after the "."'''
    model.eval()
    B = prompt_ids.size(0)
    seq = prompt_ids.clone()
    done = torch.zeros(B, dtype=torch.bool)
    out = torch.full((B, max_new), PAD, dtype=torch.long)
    for t in range(max_new):
        logits = model(seq)[:, -1, :] / temperature
        logits[:, PAD] = -1e9                      # never sample padding
        nxt = logits.argmax(-1) if greedy else torch.multinomial(F.softmax(logits, -1), 1).squeeze(-1)
        nxt = torch.where(done, torch.full_like(nxt, PAD), nxt)
        out[:, t] = nxt
        seq = torch.cat([seq, nxt.unsqueeze(1)], dim=1)
        done |= nxt == EOS
        if done.all():
            break
    model.train()
    return out

def make_eval_set(n=500, seed=12345):
    rng = random.Random(seed)
    return [make_problem(rng) for _ in range(n)]

@torch.no_grad()
def evaluate(model, eval_set, k=1, temperature=1.0, greedy=False):
    '''pass@k: fraction of problems for which at least one of k sampled completions is correct.'''
    prompts = [p for p, _ in eval_set for _ in range(k)]
    prompt_ids = pad_batch(prompts, PROMPT_LEN)
    comp_ids = sample_completions(model, prompt_ids, temperature=temperature, greedy=greedy)
    correct = torch.tensor([reward_fn(p, decode(c)) for p, c in zip(prompts, comp_ids)]).view(-1, k)
    return correct.max(dim=1).values.mean().item()

@torch.no_grad()
def show_samples(model, eval_set, n=8):
    prompts = [p for p, _ in eval_set[:n]]
    comp_ids = sample_completions(model, pad_batch(prompts, PROMPT_LEN))
    for p, c in zip(prompts, comp_ids):
        comp = decode(c)
        print(f"  {p}{comp:<12s} reward={reward_fn(p, comp):.0f}")

def report(model, eval_set, name):
    print(f"{name}:")
    for k in (1, 4, 16):
        print(f"  pass@{k:<2d} = {evaluate(model, eval_set, k=k):.3f}")
    print(f"  greedy  = {evaluate(model, eval_set, k=1, greedy=True):.3f}")

def completion_logprobs(model, prompt_ids, comp_ids):
    '''Returns the per-token log-probabilities of each completion. Shape (B, L).'''

    # Concatenate prompts and completions into full sequences
    seq = torch.cat([prompt_ids, comp_ids], dim=1)

    # Predict the next token at each position
    logits = model(seq[:, :-1])
    logp = F.log_softmax(logits, dim=-1)

    # Shift the sequence by one position to obtain the target tokens
    target = seq[:, 1:]

    # Extract the log-probability of each actual target token
    tok_logp = logp.gather(-1, target.unsqueeze(-1)).squeeze(-1)

    # Return only the completion positions (exclude prompt tokens)
    return tok_logp[:, prompt_ids.size(1) - 1:]

def group_advantages(rewards, group_size, normalize_std=True, eps=1e-4):
    '''Computes group-relative advantages for completions sharing the same prompt.
    Input and output shape: (B*G,), where B is the number of prompts
    and G is the number of completions per prompt.
    '''
    # ----- TODO: Student Implementation Starts Here -----

    # 1. Reshape rewards into groups of completions sharing the same prompt
    # Shape: (B, G)
    r = rewards.view(-1, group_size)

    # 2. Subtract each group's mean reward
    # keepdim=True preserves shape (B, 1) for broadcasting
    advantages = r - r.mean(dim=1, keepdim=True)

    # 3. Optionally normalize by each group's standard deviation
    # eps prevents division by zero when all rewards are identical
    if normalize_std:
        advantages = advantages / (r.std(dim=1, keepdim=True) + eps)

    # 4. Flatten advantages back to the original shape (B*G,)
    return advantages.view(-1)

def grpo_loss(model, ref_model, prompt_ids, comp_ids, advantages, beta=0.0):
    '''Computes the policy-gradient loss with an optional KL penalty.
    Returns the total loss and mean KL divergence estimate.
    '''

    # Identify real tokens (1) and padding tokens (0)
    mask = (comp_ids != PAD).float()

    # Compute completion token log-probabilities under the current policy
    logp = completion_logprobs(model, prompt_ids, comp_ids)

    # Count real tokens per completion (clamp to prevent division by zero)
    n_tok = mask.sum(dim=1).clamp(min=1)

    # ----- TODO: Student Implementation Starts Here -----

    # Tensor shapes (B = total completions, L = padded completion length):
    #   logp:       (B, L) - per-token log-probabilities (carries gradients)
    #   mask:       (B, L) - identifies non-padding tokens
    #   n_tok:      (B,)   - number of real tokens per completion
    #   advantages: (B,)   - group-relative advantage per completion

    # 1. Compute the policy-gradient term for each completion
    # Exclude padding, normalize by length, and weight by advantage
    pg = -advantages * (logp * mask).sum(dim=1) / n_tok

    # 2. Compute the KL penalty if regularization is enabled
    if beta > 0:

        # Compute reference log-probabilities without tracking gradients
        # The reference model remains frozen during RL training
        with torch.no_grad():
            ref_logp = completion_logprobs(ref_model, prompt_ids, comp_ids)

        # Compute the difference between reference and current log-probabilities
        d = ref_logp - logp

        # Estimate KL divergence using the k3 estimator
        # Exclude padding and normalize by completion length
        kl = ((torch.exp(d) - d - 1) * mask).sum(dim=1) / n_tok

    else:
        # No KL penalty when beta is zero
        kl = torch.zeros_like(pg)

    # 3. Combine the policy-gradient and weighted KL terms
    # Average across all completions to obtain a scalar loss
    loss = (pg + beta * kl).mean()

    # 4. Return the differentiable loss and mean KL for logging
    return loss, kl.mean().item()

def loose_reward(prompt, completion):
    '''A sloppy verifier: 1.0 if the correct answer appears anywhere before the period.'''
    a, b, c = (int(x) for x in prompt[:-1].split("+"))
    return 1.0 if str(a + b + c) in completion.split(".")[0] else 0.0
