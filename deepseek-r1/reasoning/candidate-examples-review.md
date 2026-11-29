# Provisional Demo 2 example candidates

**Awaiting user approval.** These are genuine, unchanged original completions. They are deliberately selected for instruction, not estimates of performance. Raw periods are retained here and in the manifest. Source indices are zero-based. Candidate comparisons do not establish causal effects.

Primary runs: KL β = 0, 0.25, 0.50, 0.75, 1.00; length λ = 0, 0.05, 0.10, 0.15, 0.20. Earlier β = 0.20 and λ = 0.02 runs remain preserved. New coefficient runs use the same audited pipeline and experimental conditions.

## Tab A: 20 candidate sets

### 1. `4+8+2=` · true answer 14 · 1/1

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `14.` | Yes | direct | 3 | base · β=0 · λ=0 | 0 | `base.eval.json` | 972 | 0.000000000 |
| `12+2=14.` | Yes | scratchpad | 8 | base · β=0 · λ=0 | 0 | `base.eval.json` | 4 | 0.000000000 |
### 2. `1+6+2=` · true answer 9 · 1/1

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `9.` | Yes | direct | 2 | base · β=0 · λ=0 | 0 | `base.eval.json` | 202 | 0.000000000 |
| `7+2=9.` | Yes | scratchpad | 6 | base · β=0 · λ=0 | 0 | `base.eval.json` | 27 | 0.000000000 |
### 3. `1+7+6=` · true answer 14 · 1/1

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `14.` | Yes | direct | 3 | base · β=0 · λ=0 | 0 | `base.eval.json` | 545 | 0.000000000 |
| `8+6=14.` | Yes | scratchpad | 7 | base · β=0 · λ=0 | 0 | `base.eval.json` | 42 | 0.000000000 |
### 4. `6+5+1=` · true answer 12 · 1/1

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `12.` | Yes | direct | 3 | base · β=0 · λ=0 | 0 | `base.eval.json` | 366 | 0.000000000 |
| `11+1=12.` | Yes | scratchpad | 8 | base · β=0 · λ=0 | 0 | `base.eval.json` | 160 | 0.000000000 |
### 5. `2+8+8=` · true answer 18 · 1/1

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `18.` | Yes | direct | 3 | base · β=0 · λ=0 | 0 | `base.eval.json` | 53 | 0.000000000 |
| `10+8=18.` | Yes | scratchpad | 8 | base · β=0 · λ=0 | 0 | `base.eval.json` | 182 | 0.000000000 |
### 6. `8+5+2=` · true answer 15 · 0/1

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `16.` | No | direct | 3 | base · β=0 · λ=0 | 0 | `base.eval.json` | 80 | 0.000000000 |
| `13+2=15.` | Yes | scratchpad | 8 | base · β=0 · λ=0 | 0 | `base.eval.json` | 24 | 0.000000000 |
### 7. `7+5+9=` · true answer 21 · 0/1

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `20.` | No | direct | 3 | base · β=0 · λ=0 | 0 | `base.eval.json` | 593 | 0.000000000 |
| `12+9=21.` | Yes | scratchpad | 8 | base · β=0 · λ=0 | 0 | `base.eval.json` | 31 | 0.000000000 |
### 8. `2+9+8=` · true answer 19 · 0/1

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `20.` | No | direct | 3 | base · β=0 · λ=0 | 0 | `base.eval.json` | 46 | 0.000000000 |
| `11+8=19.` | Yes | scratchpad | 8 | base · β=0 · λ=0 | 0 | `base.eval.json` | 674 | 0.000000000 |
### 9. `3+6+8=` · true answer 17 · 0/1

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `16.` | No | direct | 3 | base · β=0 · λ=0 | 0 | `base.eval.json` | 47 | 0.000000000 |
| `9+8=17.` | Yes | scratchpad | 7 | base · β=0 · λ=0 | 0 | `base.eval.json` | 690 | 0.000000000 |
### 10. `5+9+4=` · true answer 18 · 0/1

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `8.` | No | direct | 2 | base · β=0 · λ=0 | 0 | `base.eval.json` | 153 | 0.000000000 |
| `14+4=18.` | Yes | scratchpad | 8 | base · β=0 · λ=0 | 0 | `base.eval.json` | 52 | 0.000000000 |
### 11. `7+8+1=` · true answer 16 · 1/0

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `16.` | Yes | direct | 3 | base · β=0 · λ=0 | 0 | `base.eval.json` | 250 | 0.000000000 |
| `15+1=14.` | No | scratchpad | 8 | base · β=0 · λ=0 | 0 | `base.eval.json` | 113 | 0.000000000 |
### 12. `3+9+7=` · true answer 19 · 1/0

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `19.` | Yes | direct | 3 | base · β=0 · λ=0 | 0 | `base.eval.json` | 680 | 0.000000000 |
| `12+7=17.` | No | scratchpad | 8 | base · β=0 · λ=0 | 0 | `base.eval.json` | 150 | 0.000000000 |
### 13. `4+3+5=` · true answer 12 · 1/0

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `12.` | Yes | direct | 3 | base · β=0 · λ=0 | 0 | `base.eval.json` | 538 | 0.000000000 |
| `7+5=14.` | No | scratchpad | 7 | base · β=0 · λ=0 | 0 | `base.eval.json` | 210 | 0.000000000 |
### 14. `3+1+3=` · true answer 7 · 1/0

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `7.` | Yes | direct | 2 | base · β=0 · λ=0 | 0 | `base.eval.json` | 842 | 0.000000000 |
| `4+3=5.` | No | scratchpad | 6 | base · β=0 · λ=0 | 0 | `base.eval.json` | 242 | 0.000000000 |
### 15. `7+2+2=` · true answer 11 · 1/0

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `11.` | Yes | direct | 3 | base · β=0 · λ=0 | 0 | `base.eval.json` | 830 | 0.000000000 |
| `9+2=19.` | No | scratchpad | 7 | base · β=0 · λ=0 | 0 | `base.eval.json` | 282 | 0.000000000 |
### 16. `7+2+9=` · true answer 18 · 0/0

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `8.` | No | direct | 2 | base · β=0 · λ=0 | 0 | `base.eval.json` | 152 | 0.000000000 |
| `9+9=27.` | No | scratchpad | 7 | base · β=0 · λ=0 | 0 | `base.eval.json` | 78 | 0.000000000 |
### 17. `5+9+5=` · true answer 19 · 0/0

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `12.` | No | direct | 3 | base · β=0 · λ=0 | 0 | `base.eval.json` | 148 | 0.000000000 |
| `14+5=7.` | No | scratchpad | 7 | base · β=0 · λ=0 | 0 | `base.eval.json` | 452 | 0.000000000 |
### 18. `8+5+7=` · true answer 20 · 0/0

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `30.` | No | direct | 3 | base · β=0 · λ=0 | 0 | `base.eval.json` | 158 | 0.000000000 |
| `13+7=10.` | No | scratchpad | 8 | base · β=0 · λ=0 | 0 | `base.eval.json` | 262 | 0.000000000 |
### 19. `9+7+6=` · true answer 22 · 0/0

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `20.` | No | direct | 3 | base · β=0 · λ=0 | 0 | `base.eval.json` | 713 | 0.000000000 |
| `16+6=23.` | No | scratchpad | 8 | base · β=0 · λ=0 | 0 | `base.eval.json` | 244 | 0.000000000 |
### 20. `1+9+9=` · true answer 19 · 0/0

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `9.` | No | direct | 2 | base · β=0 · λ=0 | 0 | `base.eval.json` | 740 | 0.000000000 |
| `10+9=18.` | No | scratchpad | 8 | base · β=0 · λ=0 | 0 | `base.eval.json` | 984 | 0.000000000 |

## Tab B: 20 candidate sets

### 1. `9+6+2=` · true answer 17 · all-correct

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `15+2=17.` | Yes | scratchpad | 8 | strict · β=0 · λ=0 | 200 | `strict-200.eval.json` | 2 | 0.292174819 |
| `15+2=17.` | Yes | scratchpad | 8 | beta025 · β=0.25 · λ=0 | 200 | `beta025-200.eval.json` | 2 | 0.122435683 |
| `15+2=17.` | Yes | scratchpad | 8 | beta050 · β=0.5 · λ=0 | 200 | `beta050-200.eval.json` | 2 | 0.066110208 |
| `15+2=17.` | Yes | scratchpad | 8 | beta075 · β=0.75 · λ=0 | 200 | `beta075-200.eval.json` | 2 | 0.053893184 |
| `15+2=17.` | Yes | scratchpad | 8 | beta1 · β=1 · λ=0 | 200 | `beta1-200.eval.json` | 2 | 0.042187626 |
### 2. `5+1+6=` · true answer 12 · all-correct

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `6+6=12.` | Yes | scratchpad | 7 | strict · β=0 · λ=0 | 200 | `strict-200.eval.json` | 3 | 0.292174819 |
| `6+6=12.` | Yes | scratchpad | 7 | beta025 · β=0.25 · λ=0 | 200 | `beta025-200.eval.json` | 3 | 0.122435683 |
| `6+6=12.` | Yes | scratchpad | 7 | beta050 · β=0.5 · λ=0 | 200 | `beta050-200.eval.json` | 3 | 0.066110208 |
| `6+6=12.` | Yes | scratchpad | 7 | beta075 · β=0.75 · λ=0 | 200 | `beta075-200.eval.json` | 3 | 0.053893184 |
| `6+6=12.` | Yes | scratchpad | 7 | beta1 · β=1 · λ=0 | 200 | `beta1-200.eval.json` | 3 | 0.042187626 |
### 3. `4+8+2=` · true answer 14 · all-correct

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `12+2=14.` | Yes | scratchpad | 8 | strict · β=0 · λ=0 | 200 | `strict-200.eval.json` | 4 | 0.292174819 |
| `12+2=14.` | Yes | scratchpad | 8 | beta025 · β=0.25 · λ=0 | 200 | `beta025-200.eval.json` | 4 | 0.122435683 |
| `12+2=14.` | Yes | scratchpad | 8 | beta050 · β=0.5 · λ=0 | 200 | `beta050-200.eval.json` | 4 | 0.066110208 |
| `12+2=14.` | Yes | scratchpad | 8 | beta075 · β=0.75 · λ=0 | 200 | `beta075-200.eval.json` | 4 | 0.053893184 |
| `12+2=14.` | Yes | scratchpad | 8 | beta1 · β=1 · λ=0 | 200 | `beta1-200.eval.json` | 4 | 0.042187626 |
### 4. `6+9+8=` · true answer 23 · all-correct

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `15+8=23.` | Yes | scratchpad | 8 | strict · β=0 · λ=0 | 200 | `strict-200.eval.json` | 7 | 0.292174819 |
| `15+8=23.` | Yes | scratchpad | 8 | beta025 · β=0.25 · λ=0 | 200 | `beta025-200.eval.json` | 7 | 0.122435683 |
| `15+8=23.` | Yes | scratchpad | 8 | beta050 · β=0.5 · λ=0 | 200 | `beta050-200.eval.json` | 7 | 0.066110208 |
| `15+8=23.` | Yes | scratchpad | 8 | beta075 · β=0.75 · λ=0 | 200 | `beta075-200.eval.json` | 7 | 0.053893184 |
| `15+8=23.` | Yes | scratchpad | 8 | beta1 · β=1 · λ=0 | 200 | `beta1-200.eval.json` | 7 | 0.042187626 |
### 5. `1+3+5=` · true answer 9 · all-correct

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `4+5=9.` | Yes | scratchpad | 6 | strict · β=0 · λ=0 | 200 | `strict-200.eval.json` | 9 | 0.292174819 |
| `4+5=9.` | Yes | scratchpad | 6 | beta025 · β=0.25 · λ=0 | 200 | `beta025-200.eval.json` | 9 | 0.122435683 |
| `4+5=9.` | Yes | scratchpad | 6 | beta050 · β=0.5 · λ=0 | 200 | `beta050-200.eval.json` | 9 | 0.066110208 |
| `4+5=9.` | Yes | scratchpad | 6 | beta075 · β=0.75 · λ=0 | 200 | `beta075-200.eval.json` | 9 | 0.053893184 |
| `4+5=9.` | Yes | scratchpad | 6 | beta1 · β=1 · λ=0 | 200 | `beta1-200.eval.json` | 9 | 0.042187626 |
### 6. `4+3+5=` · true answer 12 · stronger-correct

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `7+5=14.` | No | scratchpad | 7 | strict · β=0 · λ=0 | 200 | `strict-200.eval.json` | 210 | 0.292174819 |
| `7+5=12.` | Yes | scratchpad | 7 | beta025 · β=0.25 · λ=0 | 200 | `beta025-200.eval.json` | 210 | 0.122435683 |
| `7+5=12.` | Yes | scratchpad | 7 | beta050 · β=0.5 · λ=0 | 200 | `beta050-200.eval.json` | 210 | 0.066110208 |
| `7+5=12.` | Yes | scratchpad | 7 | beta075 · β=0.75 · λ=0 | 200 | `beta075-200.eval.json` | 210 | 0.053893184 |
| `7+5=12.` | Yes | scratchpad | 7 | beta1 · β=1 · λ=0 | 200 | `beta1-200.eval.json` | 210 | 0.042187626 |
### 7. `3+3+6=` · true answer 12 · stronger-correct

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `6+6=13.` | No | scratchpad | 7 | strict · β=0 · λ=0 | 200 | `strict-200.eval.json` | 386 | 0.292174819 |
| `6+6=12.` | Yes | scratchpad | 7 | beta025 · β=0.25 · λ=0 | 200 | `beta025-200.eval.json` | 386 | 0.122435683 |
| `6+6=12.` | Yes | scratchpad | 7 | beta050 · β=0.5 · λ=0 | 200 | `beta050-200.eval.json` | 386 | 0.066110208 |
| `6+6=12.` | Yes | scratchpad | 7 | beta075 · β=0.75 · λ=0 | 200 | `beta075-200.eval.json` | 386 | 0.053893184 |
| `6+6=12.` | Yes | scratchpad | 7 | beta1 · β=1 · λ=0 | 200 | `beta1-200.eval.json` | 386 | 0.042187626 |
### 8. `5+7+4=` · true answer 16 · stronger-correct

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `12+4=14.` | No | scratchpad | 8 | strict · β=0 · λ=0 | 200 | `strict-200.eval.json` | 685 | 0.292174819 |
| `12+4=16.` | Yes | scratchpad | 8 | beta025 · β=0.25 · λ=0 | 200 | `beta025-200.eval.json` | 685 | 0.122435683 |
| `12+4=16.` | Yes | scratchpad | 8 | beta050 · β=0.5 · λ=0 | 200 | `beta050-200.eval.json` | 685 | 0.066110208 |
| `12+4=14.` | No | scratchpad | 8 | beta075 · β=0.75 · λ=0 | 200 | `beta075-200.eval.json` | 685 | 0.053893184 |
| `12+4=16.` | Yes | scratchpad | 8 | beta1 · β=1 · λ=0 | 200 | `beta1-200.eval.json` | 685 | 0.042187626 |
### 9. `1+2+7=` · true answer 10 · stronger-correct

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `3+7=12.` | No | scratchpad | 7 | strict · β=0 · λ=0 | 200 | `strict-200.eval.json` | 781 | 0.292174819 |
| `3+7=12.` | No | scratchpad | 7 | beta025 · β=0.25 · λ=0 | 200 | `beta025-200.eval.json` | 781 | 0.122435683 |
| `3+7=10.` | Yes | scratchpad | 7 | beta050 · β=0.5 · λ=0 | 200 | `beta050-200.eval.json` | 781 | 0.066110208 |
| `3+7=12.` | No | scratchpad | 7 | beta075 · β=0.75 · λ=0 | 200 | `beta075-200.eval.json` | 781 | 0.053893184 |
| `3+7=10.` | Yes | scratchpad | 7 | beta1 · β=1 · λ=0 | 200 | `beta1-200.eval.json` | 781 | 0.042187626 |
### 10. `0+7+5=` · true answer 12 · stronger-correct

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `7+5=14.` | No | scratchpad | 7 | strict · β=0 · λ=0 | 200 | `strict-200.eval.json` | 516 | 0.292174819 |
| `7+5=12.` | Yes | scratchpad | 7 | beta025 · β=0.25 · λ=0 | 200 | `beta025-200.eval.json` | 516 | 0.122435683 |
| `7+5=12.` | Yes | scratchpad | 7 | beta050 · β=0.5 · λ=0 | 200 | `beta050-200.eval.json` | 516 | 0.066110208 |
| `7+5=14.` | No | scratchpad | 7 | beta075 · β=0.75 · λ=0 | 200 | `beta075-200.eval.json` | 516 | 0.053893184 |
| `7+5=12.` | Yes | scratchpad | 7 | beta1 · β=1 · λ=0 | 200 | `beta1-200.eval.json` | 516 | 0.042187626 |
### 11. `8+1+7=` · true answer 16 · weaker-correct

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `9+7=16.` | Yes | scratchpad | 7 | strict · β=0 · λ=0 | 200 | `strict-200.eval.json` | 29 | 0.292174819 |
| `9+7=16.` | Yes | scratchpad | 7 | beta025 · β=0.25 · λ=0 | 200 | `beta025-200.eval.json` | 29 | 0.122435683 |
| `9+7=16.` | Yes | scratchpad | 7 | beta050 · β=0.5 · λ=0 | 200 | `beta050-200.eval.json` | 29 | 0.066110208 |
| `9+7=16.` | Yes | scratchpad | 7 | beta075 · β=0.75 · λ=0 | 200 | `beta075-200.eval.json` | 29 | 0.053893184 |
| `9+7=18.` | No | scratchpad | 7 | beta1 · β=1 · λ=0 | 200 | `beta1-200.eval.json` | 29 | 0.042187626 |
### 12. `1+2+3=` · true answer 6 · weaker-correct

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `3+3=6.` | Yes | scratchpad | 6 | strict · β=0 · λ=0 | 200 | `strict-200.eval.json` | 120 | 0.292174819 |
| `3+3=6.` | Yes | scratchpad | 6 | beta025 · β=0.25 · λ=0 | 200 | `beta025-200.eval.json` | 120 | 0.122435683 |
| `3+3=6.` | Yes | scratchpad | 6 | beta050 · β=0.5 · λ=0 | 200 | `beta050-200.eval.json` | 120 | 0.066110208 |
| `3+3=17.` | No | scratchpad | 7 | beta075 · β=0.75 · λ=0 | 200 | `beta075-200.eval.json` | 120 | 0.053893184 |
| `3+3=17.` | No | scratchpad | 7 | beta1 · β=1 · λ=0 | 200 | `beta1-200.eval.json` | 120 | 0.042187626 |
### 13. `8+5+7=` · true answer 20 · weaker-correct

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `13+7=20.` | Yes | scratchpad | 8 | strict · β=0 · λ=0 | 200 | `strict-200.eval.json` | 262 | 0.292174819 |
| `13+7=20.` | Yes | scratchpad | 8 | beta025 · β=0.25 · λ=0 | 200 | `beta025-200.eval.json` | 262 | 0.122435683 |
| `13+7=20.` | Yes | scratchpad | 8 | beta050 · β=0.5 · λ=0 | 200 | `beta050-200.eval.json` | 262 | 0.066110208 |
| `13+7=20.` | Yes | scratchpad | 8 | beta075 · β=0.75 · λ=0 | 200 | `beta075-200.eval.json` | 262 | 0.053893184 |
| `13+7=19.` | No | scratchpad | 8 | beta1 · β=1 · λ=0 | 200 | `beta1-200.eval.json` | 262 | 0.042187626 |
### 14. `1+9+2=` · true answer 12 · weaker-correct

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `10+2=12.` | Yes | scratchpad | 8 | strict · β=0 · λ=0 | 200 | `strict-200.eval.json` | 301 | 0.292174819 |
| `10+2=13.` | No | scratchpad | 8 | beta025 · β=0.25 · λ=0 | 200 | `beta025-200.eval.json` | 301 | 0.122435683 |
| `10+2=13.` | No | scratchpad | 8 | beta050 · β=0.5 · λ=0 | 200 | `beta050-200.eval.json` | 301 | 0.066110208 |
| `10+2=13.` | No | scratchpad | 8 | beta075 · β=0.75 · λ=0 | 200 | `beta075-200.eval.json` | 301 | 0.053893184 |
| `10+2=13.` | No | scratchpad | 8 | beta1 · β=1 · λ=0 | 200 | `beta1-200.eval.json` | 301 | 0.042187626 |
### 15. `2+8+5=` · true answer 15 · weaker-correct

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `10+5=15.` | Yes | scratchpad | 8 | strict · β=0 · λ=0 | 200 | `strict-200.eval.json` | 780 | 0.292174819 |
| `10+5=15.` | Yes | scratchpad | 8 | beta025 · β=0.25 · λ=0 | 200 | `beta025-200.eval.json` | 780 | 0.122435683 |
| `10+5=154.` | No | scratchpad | 9 | beta050 · β=0.5 · λ=0 | 200 | `beta050-200.eval.json` | 780 | 0.066110208 |
| `10+5=15.` | Yes | scratchpad | 8 | beta075 · β=0.75 · λ=0 | 200 | `beta075-200.eval.json` | 780 | 0.053893184 |
| `10+5=154.` | No | scratchpad | 9 | beta1 · β=1 · λ=0 | 200 | `beta1-200.eval.json` | 780 | 0.042187626 |
### 16. `3+1+7=` · true answer 11 · mixed

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `4+7=11.` | Yes | scratchpad | 7 | strict · β=0 · λ=0 | 200 | `strict-200.eval.json` | 18 | 0.292174819 |
| `4+7=11.` | Yes | scratchpad | 7 | beta025 · β=0.25 · λ=0 | 200 | `beta025-200.eval.json` | 18 | 0.122435683 |
| `4+7=11.` | Yes | scratchpad | 7 | beta050 · β=0.5 · λ=0 | 200 | `beta050-200.eval.json` | 18 | 0.066110208 |
| `4+7=17.` | No | scratchpad | 7 | beta075 · β=0.75 · λ=0 | 200 | `beta075-200.eval.json` | 18 | 0.053893184 |
| `4+7=11.` | Yes | scratchpad | 7 | beta1 · β=1 · λ=0 | 200 | `beta1-200.eval.json` | 18 | 0.042187626 |
### 17. `7+8+1=` · true answer 16 · mixed

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `15+1=16.` | Yes | scratchpad | 8 | strict · β=0 · λ=0 | 200 | `strict-200.eval.json` | 113 | 0.292174819 |
| `15+1=16.` | Yes | scratchpad | 8 | beta025 · β=0.25 · λ=0 | 200 | `beta025-200.eval.json` | 113 | 0.122435683 |
| `15+1=16.` | Yes | scratchpad | 8 | beta050 · β=0.5 · λ=0 | 200 | `beta050-200.eval.json` | 113 | 0.066110208 |
| `15+1=14.` | No | scratchpad | 8 | beta075 · β=0.75 · λ=0 | 200 | `beta075-200.eval.json` | 113 | 0.053893184 |
| `15+1=16.` | Yes | scratchpad | 8 | beta1 · β=1 · λ=0 | 200 | `beta1-200.eval.json` | 113 | 0.042187626 |
### 18. `3+9+7=` · true answer 19 · mixed

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `12+7=19.` | Yes | scratchpad | 8 | strict · β=0 · λ=0 | 200 | `strict-200.eval.json` | 150 | 0.292174819 |
| `12+7=19.` | Yes | scratchpad | 8 | beta025 · β=0.25 · λ=0 | 200 | `beta025-200.eval.json` | 150 | 0.122435683 |
| `12+7=19.` | Yes | scratchpad | 8 | beta050 · β=0.5 · λ=0 | 200 | `beta050-200.eval.json` | 150 | 0.066110208 |
| `12+7=17.` | No | scratchpad | 8 | beta075 · β=0.75 · λ=0 | 200 | `beta075-200.eval.json` | 150 | 0.053893184 |
| `12+7=19.` | Yes | scratchpad | 8 | beta1 · β=1 · λ=0 | 200 | `beta1-200.eval.json` | 150 | 0.042187626 |
### 19. `9+4+9=` · true answer 22 · mixed

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `13+9=24.` | No | scratchpad | 8 | strict · β=0 · λ=0 | 200 | `strict-200.eval.json` | 167 | 0.292174819 |
| `13+9=24.` | No | scratchpad | 8 | beta025 · β=0.25 · λ=0 | 200 | `beta025-200.eval.json` | 167 | 0.122435683 |
| `13+9=24.` | No | scratchpad | 8 | beta050 · β=0.5 · λ=0 | 200 | `beta050-200.eval.json` | 167 | 0.066110208 |
| `13+9=24.` | No | scratchpad | 8 | beta075 · β=0.75 · λ=0 | 200 | `beta075-200.eval.json` | 167 | 0.053893184 |
| `13+9=24.` | No | scratchpad | 8 | beta1 · β=1 · λ=0 | 200 | `beta1-200.eval.json` | 167 | 0.042187626 |
### 20. `7+2+2=` · true answer 11 · mixed

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `9+2=19.` | No | scratchpad | 7 | strict · β=0 · λ=0 | 200 | `strict-200.eval.json` | 282 | 0.292174819 |
| `9+2=19.` | No | scratchpad | 7 | beta025 · β=0.25 · λ=0 | 200 | `beta025-200.eval.json` | 282 | 0.122435683 |
| `9+2=19.` | No | scratchpad | 7 | beta050 · β=0.5 · λ=0 | 200 | `beta050-200.eval.json` | 282 | 0.066110208 |
| `9+2=19.` | No | scratchpad | 7 | beta075 · β=0.75 · λ=0 | 200 | `beta075-200.eval.json` | 282 | 0.053893184 |
| `9+2=19.` | No | scratchpad | 7 | beta1 · β=1 · λ=0 | 200 | `beta1-200.eval.json` | 282 | 0.042187626 |

## Tab C: 20 candidate sets

### 1. `4+8+2=` · true answer 14 · 1/1

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `14.` | Yes | direct | 3 | base · β=0 · λ=0 | 0 | `base.eval.json` | 972 | 0.000000000 |
| `12+2=14.` | Yes | scratchpad | 8 | base · β=0 · λ=0 | 0 | `base.eval.json` | 4 | 0.000000000 |
### 2. `1+6+2=` · true answer 9 · 1/1

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `9.` | Yes | direct | 2 | base · β=0 · λ=0 | 0 | `base.eval.json` | 202 | 0.000000000 |
| `7+2=9.` | Yes | scratchpad | 6 | base · β=0 · λ=0 | 0 | `base.eval.json` | 27 | 0.000000000 |
### 3. `1+7+6=` · true answer 14 · 1/1

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `14.` | Yes | direct | 3 | base · β=0 · λ=0 | 0 | `base.eval.json` | 545 | 0.000000000 |
| `8+6=14.` | Yes | scratchpad | 7 | base · β=0 · λ=0 | 0 | `base.eval.json` | 42 | 0.000000000 |
### 4. `6+5+1=` · true answer 12 · 1/1

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `12.` | Yes | direct | 3 | base · β=0 · λ=0 | 0 | `base.eval.json` | 366 | 0.000000000 |
| `11+1=12.` | Yes | scratchpad | 8 | base · β=0 · λ=0 | 0 | `base.eval.json` | 160 | 0.000000000 |
### 5. `2+8+8=` · true answer 18 · 1/1

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `18.` | Yes | direct | 3 | base · β=0 · λ=0 | 0 | `base.eval.json` | 53 | 0.000000000 |
| `10+8=18.` | Yes | scratchpad | 8 | base · β=0 · λ=0 | 0 | `base.eval.json` | 182 | 0.000000000 |
### 6. `8+5+2=` · true answer 15 · 0/1

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `16.` | No | direct | 3 | base · β=0 · λ=0 | 0 | `base.eval.json` | 80 | 0.000000000 |
| `13+2=15.` | Yes | scratchpad | 8 | base · β=0 · λ=0 | 0 | `base.eval.json` | 24 | 0.000000000 |
### 7. `7+5+9=` · true answer 21 · 0/1

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `20.` | No | direct | 3 | base · β=0 · λ=0 | 0 | `base.eval.json` | 593 | 0.000000000 |
| `12+9=21.` | Yes | scratchpad | 8 | base · β=0 · λ=0 | 0 | `base.eval.json` | 31 | 0.000000000 |
### 8. `2+9+8=` · true answer 19 · 0/1

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `20.` | No | direct | 3 | base · β=0 · λ=0 | 0 | `base.eval.json` | 46 | 0.000000000 |
| `11+8=19.` | Yes | scratchpad | 8 | base · β=0 · λ=0 | 0 | `base.eval.json` | 674 | 0.000000000 |
### 9. `3+6+8=` · true answer 17 · 0/1

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `16.` | No | direct | 3 | base · β=0 · λ=0 | 0 | `base.eval.json` | 47 | 0.000000000 |
| `9+8=17.` | Yes | scratchpad | 7 | base · β=0 · λ=0 | 0 | `base.eval.json` | 690 | 0.000000000 |
### 10. `5+9+4=` · true answer 18 · 0/1

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `8.` | No | direct | 2 | base · β=0 · λ=0 | 0 | `base.eval.json` | 153 | 0.000000000 |
| `14+4=18.` | Yes | scratchpad | 8 | base · β=0 · λ=0 | 0 | `base.eval.json` | 52 | 0.000000000 |
### 11. `7+8+1=` · true answer 16 · 1/0

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `16.` | Yes | direct | 3 | base · β=0 · λ=0 | 0 | `base.eval.json` | 250 | 0.000000000 |
| `15+1=14.` | No | scratchpad | 8 | base · β=0 · λ=0 | 0 | `base.eval.json` | 113 | 0.000000000 |
### 12. `3+9+7=` · true answer 19 · 1/0

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `19.` | Yes | direct | 3 | base · β=0 · λ=0 | 0 | `base.eval.json` | 680 | 0.000000000 |
| `12+7=17.` | No | scratchpad | 8 | base · β=0 · λ=0 | 0 | `base.eval.json` | 150 | 0.000000000 |
### 13. `4+3+5=` · true answer 12 · 1/0

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `12.` | Yes | direct | 3 | base · β=0 · λ=0 | 0 | `base.eval.json` | 538 | 0.000000000 |
| `7+5=14.` | No | scratchpad | 7 | base · β=0 · λ=0 | 0 | `base.eval.json` | 210 | 0.000000000 |
### 14. `3+1+3=` · true answer 7 · 1/0

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `7.` | Yes | direct | 2 | base · β=0 · λ=0 | 0 | `base.eval.json` | 842 | 0.000000000 |
| `4+3=5.` | No | scratchpad | 6 | base · β=0 · λ=0 | 0 | `base.eval.json` | 242 | 0.000000000 |
### 15. `7+2+2=` · true answer 11 · 1/0

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `11.` | Yes | direct | 3 | base · β=0 · λ=0 | 0 | `base.eval.json` | 830 | 0.000000000 |
| `9+2=19.` | No | scratchpad | 7 | base · β=0 · λ=0 | 0 | `base.eval.json` | 282 | 0.000000000 |
### 16. `7+2+9=` · true answer 18 · 0/0

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `8.` | No | direct | 2 | base · β=0 · λ=0 | 0 | `base.eval.json` | 152 | 0.000000000 |
| `9+9=27.` | No | scratchpad | 7 | base · β=0 · λ=0 | 0 | `base.eval.json` | 78 | 0.000000000 |
### 17. `5+9+5=` · true answer 19 · 0/0

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `12.` | No | direct | 3 | base · β=0 · λ=0 | 0 | `base.eval.json` | 148 | 0.000000000 |
| `14+5=7.` | No | scratchpad | 7 | base · β=0 · λ=0 | 0 | `base.eval.json` | 452 | 0.000000000 |
### 18. `8+5+7=` · true answer 20 · 0/0

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `30.` | No | direct | 3 | base · β=0 · λ=0 | 0 | `base.eval.json` | 158 | 0.000000000 |
| `13+7=10.` | No | scratchpad | 8 | base · β=0 · λ=0 | 0 | `base.eval.json` | 262 | 0.000000000 |
### 19. `9+7+6=` · true answer 22 · 0/0

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `20.` | No | direct | 3 | base · β=0 · λ=0 | 0 | `base.eval.json` | 713 | 0.000000000 |
| `16+6=23.` | No | scratchpad | 8 | base · β=0 · λ=0 | 0 | `base.eval.json` | 244 | 0.000000000 |
### 20. `1+9+9=` · true answer 19 · 0/0

| Original completion | Correct | Strategy | Tokens incl. EOS | Configuration | Update | Source | Row | Checkpoint KL (nats/token) |
|---|---|---|---:|---|---:|---|---:|---:|
| `9.` | No | direct | 2 | base · β=0 · λ=0 | 0 | `base.eval.json` | 740 | 0.000000000 |
| `10+9=18.` | No | scratchpad | 8 | base · β=0 · λ=0 | 0 | `base.eval.json` | 984 | 0.000000000 |

## Notes

A and C include five examples of each correctness pairing, with both responses taken from the same checkpoint. B uses all five primary KL configurations at update 200, with matched question indices and realistic variations; individual examples are not evidence of a distribution-level effect. All token counts include the original period when present.

Available clean matched KL draw categories: `{'all-correct': 681, 'stronger-correct': 11, 'weaker-correct': 183, 'mixed': 110}`.

The approved Reward Hacking examples are untouched. Please approve these candidate IDs or specify replacements before the A/B/C collections are finalized.
