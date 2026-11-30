# Deep Learning Demos

Interactive visualizations for understanding deep learning algorithms and papers.

## 1. Perceptron

### 1.1 [Rosenblatt's Perceptron Algorithm](./perceptron/)

[▶ Launch Interactive Demo](https://cadyehoffmann.github.io/deep-learning-demos/perceptron/)

An interactive visualization of the perceptron learning algorithm. Watch the model identify misclassified points, apply the perceptron update rule, and see how each update changes both the decision boundary in data space and the weight vector in weight space.

**Concepts:** linear classification, decision boundaries, weight vectors, perceptron updates, data space, and weight space.

## 2. Backpropagation

Start with **2.1** to see how backpropagation trains a concrete neural network. **2.2** generalizes the forward/backward computations to an $n$-layer tensor view and explains their time and space costs.

### 2.1 [Backpropagation Training Visualizer](./backprop/)

[▶ Launch Interactive Demo](https://cadyehoffmann.github.io/deep-learning-demos/backprop/)

A concrete numerical walkthrough of forward propagation, prediction/loss, backpropagation through the chain rule, gradients, gradient descent, and parameter updates. Interpret weight gradients using the “penny” question and watch the small network train over repeated iterations.

**Concepts:** forward propagation, sigmoid activations, prediction, loss, backpropagation, chain rule, gradients, gradient descent, weight and bias updates, and neural network training.

Conceptual reference: [Rumelhart, Hinton & Williams (1986)](https://www.nature.com/articles/323533a0) for learning through backpropagation.

### 2.2 [Backpropagation Complexity Visualizer](./forward-backward/)

[▶ Launch Interactive Demo](https://cadyehoffmann.github.io/deep-learning-demos/forward-backward/)

A general $n$-layer tensor view of forward propagation and backpropagation. Follow gradient branching, inspect tensor dimensions, and explore four time-complexity cases and four space-complexity cases to understand the computational costs of inference and training.

**Concepts:** matrix multiplication, activations, tensor dimensions, gradient flow, weight-gradient and input-gradient branches, time complexity, saved forward values, reusable gradient buffers, and space complexity.

Conceptual reference: [Baydin et al. (2018)](https://papers.baulab.info/papers/also/Baydin-2018.pdf) for derivative flow and automatic differentiation. The eight complexity cases and derivations follow the course exercise and notes.

## 3. DeepSeek-R1

### 3.1 [DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning](./deepseek-r1/)

[▶ Launch Interactive Demos](https://cadyehoffmann.github.io/deep-learning-demos/deepseek-r1/)

Two interactive demonstrations accompany the DeepSeek-R1 paper. **Learning from Relative Rewards** follows a five-stage policy update over four fixed response categories. **How Rewards Shape Reasoning** explores correctness rewards, KL regularization, length penalties, and imperfect verifiers using genuine recorded training and evaluations of a 102,912-parameter transformer. These educational GRPO-style implementations differ from the paper’s full objective.

Developed with ChatGPT and Codex assistance, iterative human review, mathematical verification, and testing; see the [collection documentation](./deepseek-r1/README.md).

**Concepts:** Group Relative Policy Optimization (GRPO), verifiable rewards, KL regularization, scratchpad behavior, and reward hacking.

Conceptual reference: [DeepSeek-AI (2025)](https://arxiv.org/abs/2501.12948).
