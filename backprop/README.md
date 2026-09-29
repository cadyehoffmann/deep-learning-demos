# Backpropagation Training Visualizer

A concrete numerical walkthrough of neural-network training: forward propagation, prediction and loss, backpropagation through the chain rule, gradients, gradient descent, and parameter updates.

[▶ Launch Interactive Demo](https://cadyehoffmann.github.io/deep-learning-demos/backprop/)

Follow one example through a small network, inspect the calculations and derivatives, and watch repeated training change the prediction, loss, weights, and biases.

## The Network

The network contains:

- **2 inputs:** $x_1$ and $x_2$
- **2 hidden neurons:** $h_1$ and $h_2$
- **1 output:** the prediction $\hat y$
- **6 weights:** $w_1$ through $w_6$
- **3 biases:** $b_1$, $b_2$, and $b_3$
- **Sigmoid activations:** $\sigma(z)=1/(1+e^{-z})$
- **Squared-error loss:** $L=\tfrac12(\hat y-y)^2$, where $y$ is the target

The hidden neurons compute weighted sums followed by activations:

$$
z_1=w_1x_1+w_2x_2+b_1,\qquad h_1=\sigma(z_1)
$$

$$
z_2=w_3x_1+w_4x_2+b_2,\qquad h_2=\sigma(z_2).
$$

The output neuron combines the hidden activations:

$$
z_3=w_5h_1+w_6h_2+b_3,\qquad \hat y=\sigma(z_3).
$$

## Forward Propagation and Loss

The forward pass evaluates the network from inputs to loss:

**Inputs → hidden layer → prediction → loss**

The demo walks through each computation individually, showing the numerical values in the network alongside a detailed calculation for the current operation. This distinguishes the weighted sums $z_1,z_2,z_3$ from the activated values $h_1,h_2,\hat y$.

The prediction is compared with the target using:

$$
L=\frac12(\hat y-y)^2.
$$

## Backpropagation and the Chain Rule

Backpropagation moves through the computation graph in the opposite direction. At each operation, the chain rule combines:

**Upstream gradient × local derivative = whole gradient**

- **Upstream gradient:** how the loss responds to a downstream value.
- **Local derivative:** how the current operation responds to its input.
- **Whole gradient:** their product, which continues backward through the network.

For example, the output neuron gives:

$$
\frac{\partial L}{\partial \hat y}=\hat y-y,
\qquad
\frac{\partial \hat y}{\partial z_3}=\hat y(1-\hat y),
$$

$$
\frac{\partial L}{\partial z_3}
=\frac{\partial L}{\partial \hat y}
\frac{\partial \hat y}{\partial z_3}.
$$

The demo exposes these calculations one operation at a time, tracing the numerical gradients back to the derivatives that produced them. Weight gradients describe how sensitive the loss is to each weight; bias gradients are used when updating the biases too.

## The “Penny” Question

Select a weight to interpret its gradient as a small-change estimate:

**If this weight changed by one penny, approximately how much would the loss change?**

For a change $\Delta w=0.01$,

$$
\Delta L\approx\frac{\partial L}{\partial w}\Delta w.
$$

This connects the derivative calculated during backpropagation to a concrete interpretation of the loss's sensitivity. It is a local approximation, not an exact prediction for arbitrary weight changes.

## Gradient Descent and Parameter Updates

Backpropagation calculates the gradients. Gradient descent uses them to change the parameters:

$$
w_{\mathrm{new}}=w_{\mathrm{old}}-\eta\frac{\partial L}{\partial w},
\qquad
b_{\mathrm{new}}=b_{\mathrm{old}}-\eta\frac{\partial L}{\partial b},
$$

where $\eta$ is the learning rate. The update moves each parameter opposite its gradient to seek a lower loss. The size of that update depends on the learning rate.

## Watching the Network Learn

Each training iteration repeats:

**Forward pass → loss → backward pass → gradients → parameter update**

Repeated training uses the current input example and target. The training history tracks:

- Prediction $\hat y$
- Loss
- Weights $w_1$ through $w_6$
- Biases $b_1$ through $b_3$

This lets you observe how parameter updates affect the prediction and loss over time.

## Interaction

1. Set the inputs, target, biases, and learning rate.
2. Choose **Train 1**, **Train 25**, or **Train 100**.
3. Use **Step Forward** to inspect the forward calculations.
4. Use **Step Backward** to follow backpropagation and inspect upstream gradients and local derivatives.
5. Select a weight to explore the Penny Question.
6. Use **Update Weights** to apply gradient descent to the weights and biases.

**Train 1** is the manual walkthrough mode. With **Train 25** or **Train 100** selected, complete the first forward/backward/update cycle manually; the demo then runs the remaining iterations automatically and displays the training history. **Reset** returns the demo to its initial state.

## Purpose

This demo makes the relationship between forward propagation, weighted sums and activations, prediction error, derivatives, the chain rule, gradients, and gradient-descent updates visible through concrete numerical calculations.

It is part of a collection of interactive visualizations for understanding deep learning algorithms and papers.

## References

The conceptual foundation for this demo's backpropagation learning is [Rumelhart, Hinton & Williams (1986), *Learning representations by back-propagating errors*](https://www.nature.com/articles/323533a0). David E. Rumelhart, Geoffrey E. Hinton, and Ronald J. Williams. *Nature*, 323, 533–536.

The demo uses a small numerical network to illustrate these learning principles; its particular network, interface, and explanatory examples are educational implementation choices.
