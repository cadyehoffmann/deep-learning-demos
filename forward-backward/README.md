# Backpropagation Complexity Visualizer

An interactive visualization of forward and backward propagation through a general $n$-layer neural network, including tensor dimensions, gradient flow, and the time and space complexity of those computations.

[▶ Launch Interactive Demo](https://cadyehoffmann.github.io/deep-learning-demos/forward-backward/)

Follow values forward and gradients backward through a continuous computation graph. Then explore four time-complexity cases and four space-complexity cases, with operation costs, storage states, and step-by-step derivations.

## The Network

The demo represents a batch passing through a network with equally sized layers:

- **$n$:** number of layers
- **$b$:** number of examples in the batch
- **$d$:** width of each layer, or dimension of each example's representation

| Tensor | Meaning | Dimensions |
|---|---|---|
| $X_i$ | Input to layer $i$; batch examples are columns | $d\times b$ |
| $W_i$ | Layer $i$ weight matrix | $d\times d$ |
| $Z_i$ | Layer $i$ pre-activation | $d\times b$ |
| $\partial L/\partial W_i$ | Weight gradient | $d\times d$ |
| $\partial L/\partial X_i$ | Input gradient | $d\times b$ |
| $\partial L/\partial Z_i$ | Pre-activation gradient | $d\times b$ |
| $L$ | Loss | Scalar |

This is a symbolic tensor walkthrough: it explains the computations and their costs rather than training a numerical dataset.

## Forward Propagation

At layer $i$, matrix multiplication produces:

$$
Z_i=W_iX_i,
\qquad
(d\times d)(d\times b)\longrightarrow d\times b.
$$

Between layers, the elementwise activation produces the next input:

$$
X_{i+1}=\sigma(Z_i),\qquad i<n.
$$

After the final matrix multiplication, the function $f$ maps $Z_n$ to the scalar loss:

$$
L=f(Z_n).
$$

The forward chain runs left to right. Weight matrices feed vertically into their matrix multiplications, and ellipses show repetition through intermediate layers.

## Backpropagation and Gradient Branching

The backward pass begins at $L$ and proceeds right to left. At a matrix multiplication, the upstream gradient $\partial L/\partial Z_i$ produces gradients with respect to both inputs, $W_i$ and $X_i$.

**Weight-gradient branch:**

$$
\frac{\partial L}{\partial W_i}
=\frac{\partial L}{\partial Z_i}X_i^T,
\qquad
(d\times b)(b\times d)\longrightarrow d\times d.
$$

This branch stops at the layer's parameter gradient. Its result can be retained for a parameter update; it is not the gradient passed to the preceding layer.

**Continuing input-gradient branch:**

$$
\frac{\partial L}{\partial X_i}
=W_i^T\frac{\partial L}{\partial Z_i},
\qquad
(d\times d)(d\times b)\longrightarrow d\times b.
$$

For $i>1$, that input gradient continues backward through the preceding activation:

$$
\frac{\partial L}{\partial Z_{i-1}}
=\frac{\partial L}{\partial X_i}\odot\sigma'(Z_{i-1}).
$$

Here $\odot$ denotes elementwise multiplication. The result becomes the upstream gradient for the preceding layer, where the same branching pattern repeats. There is no preceding activation before the first input $X_1$.

The main walkthrough ends with a completed-network view of the forward and backward chains together. The complexity visualizations retain this continuous-chain structure.

## Time Complexity

Time measures scalar arithmetic work. The derivations use ordinary dense matrix multiplication and constant work per activation entry. The final function $f$ and its backward computation are assumed not to dominate the layer costs.

### Operation Costs

- **Forward matrix multiplication:** $Z_i$ has $db$ entries, each computed by a length-$d$ dot product, giving $O(db\cdot d)=O(bd^2)$.
- **Forward activation:** constant work for each of $db$ entries gives $O(bd)$.
- **Weight gradient:** $\partial L/\partial W_i$ has $d^2$ entries, each a length-$b$ dot product, giving $O(d^2b)=O(bd^2)$.
- **Input gradient:** $\partial L/\partial X_i$ has $db$ entries, each a length-$d$ dot product, giving $O(bd^2)$.
- **Activation backward:** elementwise multiplication over $db$ entries gives $O(bd)$.

### Four Cases

| Case | Computation | Time |
|---|---|---|
| 1. Inference Only | Forward computation without gradients | $O(nbd^2)$ |
| 2. Forward Pass — Save for Backpropagation | Same forward computation, retaining intermediate values | $O(nbd^2)$ |
| 3. Full Backward Pass | Weight gradients and continuing input gradients throughout the network | $O(nbd^2)$ |
| 4. Gradient for $W_1$ Only | Continue backward through all necessary layers; compute only the first weight gradient | $O(nbd^2)$ |

**Cases 1 and 2:** across $n$ layers,

$$
n[O(bd^2)+O(bd)]=O(nbd^2+nbd)=O(nbd^2).
$$

Saving the forward values changes memory use but not the leading arithmetic cost.

**Case 3:** backward work per layer combines two matrix multiplications and activation backward:

$$
O(bd^2)+O(bd^2)+O(bd)=O(2bd^2+bd).
$$

Across the network this is $O(nbd^2)$.

**Case 4:** at layers $n$ through $2$, skip the weight-gradient branches but still compute the input gradients and activation derivatives needed to reach layer $1$. At layer $1$, compute $\partial L/\partial W_1$ and omit $\partial L/\partial X_1$:

$$
(n-1)[O(bd^2)+O(bd)]+O(bd^2)=O(nbd^2).
$$

Skipping branches reduces the work, but traversal through the layers keeps the same asymptotic order.

In cases 3 and 4, the displayed time result counts the **backward pass**. The prerequisite forward chain remains visible for context. Including its runtime would leave the same asymptotic order.

## Space Complexity

Space measures stored scalar entries, not arithmetic operations. All four displayed space results **exclude model-weight storage**:

$$
M_{\mathrm{net}}=O(nd^2).
$$

The analysis follows ordinary backpropagation with saved forward values, without checkpointing or recomputation. Working gradient buffers are reused rather than accumulated at every layer; requested weight-gradient results are retained.

### Four Cases

| Case | Storage accounted for | Peak space, excluding model weights |
|---|---|---|
| 1. Inference Only | A constant number of reusable forward buffers | $O(bd)$ |
| 2. Forward Pass — Save for Backpropagation | Forward intermediate values across all layers | $O(nbd)$ |
| 3. Full Backward Pass | Forward cache, working gradients, and all weight gradients | $O(nbd+nd^2)$ |
| 4. Gradient for $W_1$ Only | Forward cache, working gradients, and one weight gradient | $O(nbd+d^2)$ |

**Case 1 — reusable forward buffers:** each working $X_i$ or $Z_i$ contains $db$ entries. A constant number of buffers costs $O(db+db)=O(bd)$. Old values are discarded or their storage reused, so memory does not accumulate across $n$ layers.

**Case 2 — forward cache:** retaining $O(bd)$ intermediate values per layer requires:

$$
n\cdot O(bd)=O(nbd).
$$

**Case 3 — all weight gradients:** combine the forward cache, two working gradient buffers, and $n$ weight-gradient matrices:

$$
O(nbd)+O(bd)+O(bd)+nO(d^2)
=O(nbd+2bd+nd^2)
=O(nbd+nd^2).
$$

**Case 4 — one weight gradient:** the forward cache and working buffers remain, but only the $d\times d$ first-layer weight gradient is retained:

$$
O(nbd)+O(bd)+O(bd)+O(d^2)
=O(nbd+2bd+d^2)
=O(nbd+d^2).
$$

The space results for cases 3 and 4 include the saved forward cache as well as backward-pass storage. Repeated tensor labels in the diagram refer to the same values, not extra allocations.

## Interaction

The main network has its own **Previous**, **Next**, and **Reset** controls. Step through the forward pass, trace the backward branches, and reach the completed-network view at Step 23.

The independent complexity section provides:

- **Time Complexity** and **Space Complexity** filters.
- Four case selectors under each filter.
- **Previous**, **Next**, and **Reset walkthrough** controls.
- Tensor dimensions, operation annotations, and component-by-component derivations.
- Horizontal scrolling for the full network chain.

Cases 1 and 2 step through forward computation. Cases 3 and 4 begin at the loss on the right and step only through backpropagation, keeping the completed forward chain visible. Space cases 3 and 4 begin with the forward cache already saved and show changing working-buffer and retained-gradient states.

### Visual Guide

- **Blue chain:** forward propagation, left to right.
- **Red chain:** backward propagation, right to left, with terminating weight-gradient branches.
- **Green operation:** the operation currently being analyzed.
- **Gray pulsing tensors:** the operands consumed by that operation.
- **Active blue/red result:** the output revealed in the next walkthrough step.
- **Dimmed/dashed elements:** skipped computations or released storage, identified by their labels.

An operation contributes **runtime**; its inputs, outputs, and retained values contribute **storage**. For example, computing a weight gradient costs $O(bd^2)$, while storing its $d\times d$ result costs $O(d^2)$.

## Purpose

This demo makes matrix dimensions, gradient branching, repeated layer computations, and the different time and memory requirements of inference and backpropagation visible in one computation graph.

It is part of a collection of interactive visualizations for understanding deep learning algorithms and papers.

## References

The forward/backward derivative-flow and automatic-differentiation perspective is motivated in part by [Baydin et al. (2018), *Automatic Differentiation in Machine Learning: a Survey*](https://papers.baulab.info/papers/also/Baydin-2018.pdf), by Atilim Gunes Baydin, Barak A. Pearlmutter, Alexey Andreyevich Radul, and Jeffrey Mark Siskind. *Journal of Machine Learning Research*, 18(153), 1–43. The paper provides a conceptual reference for the relationship between automatic differentiation and backpropagation.

The specific four time-complexity cases, four space-complexity cases, and their derivations come from Exercise 2.3 of the Deep Learning backpropagation homework and the accompanying course notes represented by this demo, not from Baydin et al.
