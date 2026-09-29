const steps = [
  // =========================================================
  // INITIAL STATE — BEFORE FORWARD PASS
  // =========================================================
  {
    phase: "ready",
    title: "Ready",
    networkStatus:
      "Begin with the input batch \\(X_1\\).",
    description:
      "Follow the values from left to right through the forward pass.",
    equation: `
      \\[
      X_1 \\rightarrow Z_1 \\rightarrow X_2
      \\rightarrow \\cdots \\rightarrow Z_n \\rightarrow L
      \\]
    `,
    active: []
  },
  // =========================================================
  // FORWARD PASS — LAYER 1
  // =========================================================
  // STEP 1
  {
    phase: "forward",
    title: "Input X₁",
    networkStatus:
      "\\(X_1\\) is the input batch entering the first layer.",
    description:
      "The forward pass begins with the input batch X₁.",
    equation: `
      \\[
      X_1 \\in \\mathbb{R}^{d \\times b}
      \\]
    `,
    active: ["x1"]
  },
  // STEP 2
  {
    phase: "forward",
    title: "Multiply W₁ by X₁",
    networkStatus:
      "Multiply \\(W_1\\) by \\(X_1\\) to compute \\(Z_1\\).",
    description:
      "The weight matrix W₁ and input X₁ are the two inputs to the matrix multiplication.",
    equation: `
      \\[
      W_1X_1
      \\]
    `,
    // Orange tensors participating in this computation
    active: ["x1", "w1"],
    // Operation currently being performed
    operation: ["mm1"]
  },
  // STEP 3
  {
    phase: "forward",
    title: "Compute Z₁",
    networkStatus:
      "\\(Z_1 = W_1 X_1\\).",
    description:
      "The matrix multiplication produces the pre-activation Z₁.",
    equation: `
      \\[
      \\boxed{Z_1 = W_1X_1}
      \\]
      \\[
      (d\\times d)(d\\times b)
      \\rightarrow
      (d\\times b)
      \\]
    `,
    active: ["z1"]
  },
  // STEP 4
  {
    phase: "forward",
    title: "Apply the Activation",
    networkStatus:
      "Apply the activation function \\(\\sigma\\) to \\(Z_1\\) to compute \\(X_2\\).",
    description:
      "The sigmoid activation function is applied elementwise to Z₁.",
    equation: `
      \\[
      \\sigma(Z_1)
      \\]
    `,
    // Z₁ is the value currently entering the activation function.
    active: ["z1"],
    // σ is the operation currently being applied.
    operation: ["sigmoid1"]
  },
  // STEP 5
  {
    phase: "forward",
    title: "Compute X₂",
    networkStatus:
      "\\(X_2 = \\sigma(Z_1)\\).",
    description:
      "The output of the activation becomes X₂, which is the input to the next layer.",
    equation: `
      \\[
      \\boxed{X_2 = \\sigma(Z_1)}
      \\]
      \\[
      (d\\times b)
      \\rightarrow
      (d\\times b)
      \\]
    `,
    active: ["x2"]
  },
  // =========================================================
  // INTERMEDIATE LAYERS
  // =========================================================
  // STEP 6
  {
    phase: "forward",
    title: "Continue Through the Network",
    networkStatus:
      "The same matrix multiplication and activation operations repeat through the intermediate layers.",
    description:
      "Each layer uses its input Xᵢ and weights Wᵢ to compute Zᵢ, then applies the activation to produce Xᵢ₊₁.",
    equation: `
      \\[
      Z_i = W_iX_i
      \\]
      \\[
      X_{i+1} = \\sigma(Z_i)
      \\]
    `,
    active: [],
    // Wiggle the ellipsis to show computation continuing
    // through the intermediate layers.
    wiggle: ["ellipsis"]
  },
  // =========================================================
  // FINAL LAYER
  // =========================================================
  // STEP 7
  {
    phase: "forward",
    title: "Input Xₙ",
    networkStatus:
      "\\(X_n\\) is the input to the final layer.",
    description:
      "After passing through the intermediate layers, the network reaches Xₙ.",
    equation: `
      \\[
      X_n \\in \\mathbb{R}^{d \\times b}
      \\]
    `,
    active: ["xn"]
  },
  // STEP 8
  {
    phase: "forward",
    title: "Multiply Wₙ by Xₙ",
    networkStatus:
      "Multiply \\(W_n\\) by \\(X_n\\) to compute \\(Z_n\\).",
    description:
      "The final weight matrix Wₙ and Xₙ enter the matrix multiplication.",
    equation: `
      \\[
      W_nX_n
      \\]
    `,
    // Xₙ and Wₙ are the values entering the matrix multiplication.
    active: ["xn", "wn"],
    // MM is the operation currently being performed.
    operation: ["mmn"]
  },
  // STEP 9
  {
    phase: "forward",
    title: "Compute Zₙ",
    networkStatus:
      "\\(Z_n = W_n X_n\\).",
    description:
      "The final matrix multiplication produces Zₙ.",
    equation: `
      \\[
      \\boxed{Z_n = W_nX_n}
      \\]
      \\[
      (d\\times d)(d\\times b)
      \\rightarrow
      (d\\times b)
      \\]
    `,
    active: ["zn"]
  },
  // STEP 10
  {
    phase: "forward",
    title: "Apply f",
    networkStatus:
      "Apply the final function \\(f\\) to \\(Z_n\\) to compute the loss \\(L\\).",
    description:
      "The final function maps Zₙ to the scalar loss.",
    equation: `
      \\[
      f(Z_n)
      \\]
    `,
    // Zₙ is the value entering the final function.
    active: ["zn"],
    // f is an operation, so it pulses gray rather than turning orange.
    operation: ["loss-function"]
  },
  // STEP 11
  {
    phase: "forward",
    title: "Compute the Loss",
    networkStatus:
      "\\(L = f(Z_n)\\).",
    description:
      "The forward pass is complete. The network has produced the scalar loss L.",
    equation: `
      \\[
      \\boxed{L = f(Z_n)}
      \\]
    `,
    active: ["loss"]
  },
    // =========================================================
  // BACKWARD PASS
  // =========================================================
  // STEP 12
  {
    phase: "backward",
    title: "Begin Backpropagation",
    networkStatus:
      "Begin the backward pass at the loss \\(L\\).",
    description:
      "Backpropagation starts at the scalar loss and moves from right to left through the network.",
    equation: `
      \\[
      \\boxed{L}
      \\]
    `,
    activeBackward: ["loss"],
    derivativeLabels: []
  },
  // STEP 13
  {
    phase: "backward",
    title: "Backpropagate Through f",
    networkStatus:
      "Move backward through \\(f\\) to compute \\(\\frac{\\partial L}{\\partial Z_n}\\).",
    description:
      "The loss sends its gradient backward through the final function f.",
    equation: `
      \\[
      L
      \\rightarrow
      \\frac{\\partial L}{\\partial Z_n}
      \\]
    `,
    activeBackward: ["loss"],
    operation: ["loss-function"],
    derivativeLabels: []
  },
  // STEP 14
  {
    phase: "backward",
    title: "Gradient at Zₙ",
    networkStatus:
      "The backward pass has produced \\(\\frac{\\partial L}{\\partial Z_n}\\).",
    description:
      "This is the upstream gradient entering the final matrix multiplication.",
    equation: `
      \\[
      \\boxed{
      \\frac{\\partial L}{\\partial Z_n}
      }
      \\in
      \\mathbb{R}^{d\\times b}
      \\]
    `,
    derivativeLabels: ["zn"]
  },
  // STEP 15
  {
    phase: "backward",
    title: "Branch at Layer n",
    networkStatus:
      "\\(\\frac{\\partial L}{\\partial Z_n}\\) produces \\(\\frac{\\partial L}{\\partial W_n}\\) and \\(\\frac{\\partial L}{\\partial X_n}\\).",
    description:
      "The weight gradient stops at this layer. The input gradient continues backward.",
    equation: `
      \\[
      \\boxed{
      \\frac{\\partial L}{\\partial W_n}
      =
      \\frac{\\partial L}{\\partial Z_n}X_n^T
      }
      \\]
      \\[
      \\boxed{
      \\frac{\\partial L}{\\partial X_n}
      =
      W_n^T\\frac{\\partial L}{\\partial Z_n}
      }
      \\]
    `,
    derivativeLabels: ["zn"],
    backwardStage: "branch-n"
  },
  // STEP 16
  {
    phase: "backward",
    title: "Continue Through the Activation",
    networkStatus:
      "\\(\\frac{\\partial L}{\\partial X_n}\\) continues backward to compute \\(\\frac{\\partial L}{\\partial Z_{n-1}}\\).",
    description:
      "The continuing gradient passes backward through the activation.",
    equation: `
      \\[
      \\boxed{
      \\frac{\\partial L}{\\partial Z_{n-1}}
      =
      \\frac{\\partial L}{\\partial X_n}
      \\odot
      \\sigma'(Z_{n-1})
      }
      \\]
    `,
    derivativeLabels: ["zn"],
    backwardStage: "zn-1-arrives"
  },
  // STEP 17
  {
    phase: "backward",
    title: "Gradient at Zₙ₋₁",
    networkStatus:
      "\\(\\frac{\\partial L}{\\partial Z_{n-1}}\\) is now the upstream gradient for the previous layer.",
    description:
      "The same backward pattern now begins at layer n−1.",
    equation: `
      \\[
      \\boxed{
      \\frac{\\partial L}{\\partial Z_{n-1}}
      }
      \\]
    `,
    derivativeLabels: ["zn"],
    backwardStage: "zn-1-inline"
  },
  // STEP 18
  {
    phase: "backward",
    title: "Branch at Layer n−1",
    networkStatus:
        "\\(\\frac{\\partial L}{\\partial Z_{n-1}}\\) now produces \\(\\frac{\\partial L}{\\partial W_{n-1}}\\) and \\(\\frac{\\partial L}{\\partial X_{n-1}}\\).",
    description:
        "The same branching pattern repeats at the previous layer.",
    equation: `
        \\[
        \\boxed{
        \\frac{\\partial L}{\\partial W_{n-1}}
        }
        \\qquad
        \\boxed{
        \\frac{\\partial L}{\\partial X_{n-1}}
        }
        \\]
    `,
    derivativeLabels: ["zn"],
    showPreviousLayerBranch: true
 },
  // STEP 19
  {
    phase: "backward",
    title: "Continue to Zₙ₋₂",
    networkStatus:
      "\\(\\frac{\\partial L}{\\partial X_{n-1}}\\) continues backward to \\(\\frac{\\partial L}{\\partial Z_{n-2}}\\).",
    description:
      "The same activation-backward step repeats.",
    equation: `
      \\[
      \\boxed{
      \\frac{\\partial L}{\\partial Z_{n-2}}
      =
      \\frac{\\partial L}{\\partial X_{n-1}}
      \\odot
      \\sigma'(Z_{n-2})
      }
      \\]
    `,
    derivativeLabels: ["zn"],
    backwardStage: "zn-2"
  },
  // STEP 20
  {
    phase: "backward",
    title: "Repeat Through Intermediate Layers",
    networkStatus:
      "The same backward pattern repeats through the intermediate layers.",
    description:
      "Each upstream Z-gradient branches into a weight gradient and an input gradient, and the input gradient continues backward.",
    equation: `
      \\[
      \\frac{\\partial L}{\\partial Z_i}
      \\rightarrow
      \\left\\{
      \\begin{array}{l}
      \\frac{\\partial L}{\\partial W_i}
      \\\\[6pt]
      \\frac{\\partial L}{\\partial X_i}
      \\end{array}
      \\right.
      \\]
    `,
    derivativeLabels: ["zn"],
    backwardStage: "repeat"
  },
  // STEP 21
  {
    phase: "backward",
    title: "Reach Z₁",
    networkStatus:
      "After repeating through the intermediate layers, backpropagation reaches \\(\\frac{\\partial L}{\\partial Z_1}\\).",
    description:
      "The backward pass has now reached the first layer.",
    equation: `
      \\[
      \\boxed{
      \\frac{\\partial L}{\\partial Z_1}
      }
      \\]
    `,
    derivativeLabels: ["zn"],
    backwardStage: "z1"
  },
  // STEP 22
  {
    phase: "complete",
    title: "First-Layer Gradients",
    networkStatus:
      "\\(\\frac{\\partial L}{\\partial Z_1}\\) produces the final two gradients \\(\\frac{\\partial L}{\\partial W_1}\\) and \\(\\frac{\\partial L}{\\partial X_1}\\).",
    description:
      "The backward pass is complete. Every layer has produced its weight gradient, and the gradient has propagated all the way to X₁.",
    equation: `
      \\[
      \\boxed{
      \\frac{\\partial L}{\\partial W_1}
      =
      \\frac{\\partial L}{\\partial Z_1}X_1^T
      }
      \\]
      \\[
      \\boxed{
      \\frac{\\partial L}{\\partial X_1}
      =
      W_1^T\\frac{\\partial L}{\\partial Z_1}
      }
      \\]
    `,
    derivativeLabels: ["zn"],
    backwardStage: "branch-1"
  },
    // STEP 23
  {
    phase: "complete",
    title: "Complete Forward and Backward Pass",
    networkStatus:
      "The full forward pass computes the loss, and the full backward pass propagates gradients from the loss back through every layer.",
    description:
      "The complete computation is shown below: values move forward through the network, while gradients move backward and produce a weight gradient at every layer.",
    equation: `
      \\[
      \\textbf{Forward:}\\qquad
      X_1
      \\rightarrow Z_1
      \\rightarrow X_2
      \\rightarrow Z_2
      \\rightarrow \\cdots
      \\rightarrow X_n
      \\rightarrow Z_n
      \\rightarrow L
      \\]

      \\[
      \\textbf{Backward:}\\qquad
      L
      \\rightarrow
      \\frac{\\partial L}{\\partial Z_n}
      \\rightarrow
      \\frac{\\partial L}{\\partial X_n}
      \\rightarrow
      \\frac{\\partial L}{\\partial Z_{n-1}}
      \\rightarrow \\cdots
      \\rightarrow
      \\frac{\\partial L}{\\partial Z_1}
      \\rightarrow
      \\frac{\\partial L}{\\partial X_1}
      \\]
    `,
    derivativeLabels: ["zn"],
    backwardStage: "summary"
  }
];
let currentStep = 0;
const nextButton = document.getElementById("next-btn");
const backButton = document.getElementById("back-btn");
const resetButton = document.getElementById("reset-btn");
const titleElement = document.getElementById("step-title");
const descriptionElement = document.getElementById("step-description");
const equationElement = document.getElementById("equation");
const networkStatus = document.getElementById("network-status");
const stepNumber = document.getElementById("step-number");
const phaseLabel = document.getElementById("phase-label");
const stepLabel = document.getElementById("step-label");
function separateBackwardChains(
  leftEdgeId,
  rightEdgeId,
  gap = 28
) {
  const leftEdge =
    document.getElementById(leftEdgeId);

  const rightEdge =
    document.getElementById(rightEdgeId);

  if (!leftEdge || !rightEdge) return;


  // =======================================================
  // ELEMENTS THAT MAKE UP THE LEFT GRAY FORWARD CHAIN
  // =======================================================

  const forwardIds = [
    "x1",
    "w1",
    "mm1",
    "z1",
    "sigmoid1",
    "x2"//,
    //"ellipsis"
  ];

  const forwardNodes =
    forwardIds
      .map(id => document.getElementById(id))
      .filter(Boolean);

  if (!forwardNodes.length) return;


  // =======================================================
  // FIND THE ORIGINAL BOUNDS OF THE GRAY CHAIN
  // =======================================================

  const rects =
    forwardNodes.map(node =>
      node.getBoundingClientRect()
    );

  const chainLeft =
    Math.min(...rects.map(r => r.left));

  const chainRight =
    Math.max(...rects.map(r => r.right));

  const chainWidth =
    chainRight - chainLeft;


  // =======================================================
  // FIND HOW MUCH WIDTH IS ACTUALLY AVAILABLE
  //
  // Keep the LEFT edge fixed.
  // The gray chain may extend only as far as:
  //
  //     new red gradient - desired gap
  // =======================================================

  const rightRect =
    rightEdge.getBoundingClientRect();

  const availableRight =
    rightRect.left - gap;

  const availableWidth =
    availableRight - chainLeft;


  // Already fits.
  if (chainWidth <= availableWidth) {
    return;
  }


  // =======================================================
  // CALCULATE ONE UNIFORM SCALE
  //
  // Everything gets smaller by the SAME percentage.
  // =======================================================

  const scale =
    Math.max(
      0.55,
      Math.min(
        1,
        availableWidth / chainWidth
      )
    );


  // =======================================================
  // SCALE EVERY GRAY NODE AROUND THE SAME LEFT ANCHOR
  //
  // We scale:
  //   1. each node's size
  //   2. each node's distance from the chain's left edge
  //
  // This preserves the original spacing/layout exactly.
  // =======================================================

  const panelRect =
    networkPanel.getBoundingClientRect();

  // Move the ENTIRE scaled gray network left.
  // This does not change its scale or internal spacing.
  const GRAY_LEFT_SHIFT = 70;

  forwardNodes.forEach(node => {

    const rect =
      node.getBoundingClientRect();

    const originalLeft =
      rect.left - panelRect.left;

    const anchorLeft =
      chainLeft - panelRect.left;

    const distanceFromAnchor =
      originalLeft - anchorLeft;

    const scaledDistance =
      distanceFromAnchor * scale;

    const shiftX =
      scaledDistance -
      distanceFromAnchor;


    node.style.transformOrigin =
      "left center";

    node.style.transform =
      `translateX(${shiftX - GRAY_LEFT_SHIFT}px) scale(${scale})`;
  });

  // =======================================================
    // POSITION THE ELLIPSIS AFTER THE SCALED X2
    //
    // Don't scale its old absolute spacing independently.
    // Keep it a fixed visual distance after X2.
    // =======================================================




  // =======================================================
  // REDRAW ARROWS FROM THE NEW SCALED POSITIONS
  // =======================================================

    // =======================================================
// SCALE THE EXISTING GRAY FORWARD ARROWS
//
// The nodes were scaled around chainLeft.
// Do the exact same thing to every gray arrow endpoint.
// This preserves the original arrow lengths and spacing.
// =======================================================

const forwardArrowIds = [
  "forward-x1-mm1",
  "forward-mm1-z1",
  "forward-z1-sigmoid1",
  "forward-sigmoid1-x2",
  "forward-x2-ellipsis"
];

const anchorX =
  chainLeft - panelRect.left;



forwardArrowIds.forEach(id => {

  const arrow =
    document.getElementById(id);

  if (!arrow) return;

  // Save the ORIGINAL geometry once.
  if (!arrow.dataset.originalX1) {
    arrow.dataset.originalX1 =
      arrow.getAttribute("x1");

    arrow.dataset.originalY1 =
      arrow.getAttribute("y1");

    arrow.dataset.originalX2 =
      arrow.getAttribute("x2");

    arrow.dataset.originalY2 =
      arrow.getAttribute("y2");
  }

  const originalX1 =
    parseFloat(arrow.dataset.originalX1);

  const originalY1 =
    parseFloat(arrow.dataset.originalY1);

  const originalX2 =
    parseFloat(arrow.dataset.originalX2);

  const originalY2 =
    parseFloat(arrow.dataset.originalY2);


  // Scale horizontal position around the same
  // left-hand anchor used for the nodes.
  arrow.setAttribute(
    "x1",
    anchorX +
    (originalX1 - anchorX) * scale - GRAY_LEFT_SHIFT
  );

  arrow.setAttribute(
    "x2",
    anchorX +
    (originalX2 - anchorX) * scale - GRAY_LEFT_SHIFT
  );


  // Keep vertical centers where they are.
  arrow.setAttribute(
    "y1",
    originalY1
  );

  arrow.setAttribute(
    "y2",
    originalY2
  );

  // Scale arrow thickness/head too.
  arrow.style.strokeWidth =
    `${scale}`;
});


// =======================================================
// SCALE + POSITION THE ELLIPSIS WITH THE CHAIN
// =======================================================

const ellipsis =
  document.getElementById("ellipsis");

if (ellipsis) {

  const ellipsisRect =
    ellipsis.getBoundingClientRect();

  // Save its original position once.
  if (!ellipsis.dataset.originalLeft) {
    ellipsis.dataset.originalLeft =
      ellipsisRect.left - panelRect.left;
  }

  const originalLeft =
    parseFloat(
      ellipsis.dataset.originalLeft
    );

  const distanceFromAnchor =
    originalLeft - anchorX;

  const scaledDistance =
    distanceFromAnchor * scale;

  const shiftX =
    scaledDistance -
    distanceFromAnchor;

  ellipsis.style.transformOrigin =
    "left center";

  ellipsis.style.transform =
    `translateX(${shiftX - GRAY_LEFT_SHIFT}px) scale(${scale})`;
}


// =======================================================
// KEEP W1 -> MM ARROW ATTACHED TO THE SCALED GRAY CHAIN
// =======================================================

const weightArrow =
  document.querySelector(
    '.layer[data-layer="1"] .weight-arrow'
  );

const mm1 =
  document.getElementById("mm1");

if (weightArrow && mm1) {

  // Match MM's CURRENT transform every time
  // separateBackwardChains() runs.
  weightArrow.style.transformOrigin =
    "center bottom";

  // Step 17 uses a smaller gray chain,
  // so the arrow needs a slightly larger left correction.
  const arrowNudge =
    scale < 0.7 ? -18 : -10;

  weightArrow.style.transform =
    `${mm1.style.transform} translateX(${arrowNudge}px)`;
}


// =======================================================
// NOW RESTORE THE BACKWARD ARROWS
// =======================================================

requestAnimationFrame(() => {

  hideForwardArrow("ellipsis", "xn");
  hideForwardArrow("xn", "mmn");
  hideForwardArrow("mmn", "zn");
  hideForwardArrow("zn", "loss-function");
  hideForwardArrow("loss-function", "loss");


  redrawCurrentBackwardArrows();


});
}
function compactBackwardChain(
  nodeScale = 0.72,
  spacingScale = 0.82,
  shiftRight = 150
) {
  const panelRect =
    networkPanel.getBoundingClientRect();

  const fixedRedIds = [
    "loss",
    "loss-function",
    "zn"
  ];

  fixedRedIds.forEach(id => {
    const node =
      document.getElementById(id);

    if (!node) return;

    node.style.transition = "none";

    node.style.transformOrigin =
      "center center";

    node.style.transform =
      `translateX(${shiftRight}px) scale(${nodeScale})`;
  });


  const movableRedIds = [
    "branch-grad-wn",
    "branch-grad-xn",
    "grad-zn-prev-active",
    "grad-zn-prev-upstream",
    "grad-wn1-active",
    "grad-xn1-active"
  ];

  const movableNodes =
    movableRedIds
      .map(id => document.getElementById(id))
      .filter(Boolean);

  if (!movableNodes.length) {
    requestAnimationFrame(() => {
      redrawCurrentBackwardArrows();
    });
    return;
  }


  const zn =
    document.getElementById("zn");

  if (!zn) return;

  const znRect =
    zn.getBoundingClientRect();

  const anchorX =
    znRect.left -
    panelRect.left;


  const geometry =
    movableNodes.map(node => {

      const rect =
        node.getBoundingClientRect();

      return {
        node,

        left:
          rect.left -
          panelRect.left,

        top:
          rect.top -
          panelRect.top
      };
    });


  geometry.forEach(
    ({ node, left, top }) => {

      node.style.transition =
        "none";

      node.style.transform =
        "";

      node.style.left =
        `${left}px`;

      node.style.top =
        `${top}px`;

      node.style.transformOrigin =
        "left center";
    }
  );


  void networkPanel.offsetWidth;


  geometry.forEach(
    ({ node, left }) => {

      const distanceFromAnchor =
        left - anchorX;

      const compressedDistance =
        distanceFromAnchor * spacingScale;

      let moveX =
  compressedDistance -
  distanceFromAnchor +
  shiftRight;


// Keep the final-layer Wn / Xn branch
// the same visual length as the other branches.
if (
  node.id === "branch-grad-wn" ||
  node.id === "branch-grad-xn"
) {
  moveX -= 8;
}

      node.style.transition =
        "none";

      node.style.transform =
        `translateX(${moveX}px) scale(${nodeScale})`;
    }
  );


  void networkPanel.offsetWidth;


  requestAnimationFrame(() => {

    void networkPanel.offsetWidth;

    redrawCurrentBackwardArrows();

  });
}
function clearHighlights() {
    const dynamicLayoutIds = [
        "x1",
        "w1",
        "mm1",
        "z1",
        "sigmoid1",
        "x2",
        "ellipsis",
        "zn",
        "loss-function",
        "loss"
    ];
    dynamicLayoutIds.forEach(id => {
    const node =
        document.getElementById(id);
    if (!node) return;

    // Restore the gray forward network only when
    // we are going back to a step before Step 20.
    if (currentStep < 20) {
      node.style.visibility = "";
    }

        // IMPORTANT:
        // When a new step renders, reset the previous layout
        // INSTANTLY instead of letting CSS animate the node back.
        //
        // Otherwise getBoundingClientRect() sees the node while
        // it is still moving, and the red arrows are calculated
        // from stale/intermediate positions.

        const previousTransition =
            node.style.transition;


        node.style.transition =
            "none";

        node.style.transform =
            "";

        delete node.dataset.backwardShiftX;


        // Force the browser to commit the reset immediately.
        void node.offsetWidth;


        // Restore the normal CSS transition behavior.
        node.style.transition =
            previousTransition;
    });

    // Reset the layer-1 W1 -> MM arrow too.
  // It does not have an ID in dynamicLayoutIds,
  // so it must be reset separately.
  const layer1WeightArrow =
    document.querySelector(
      '.layer[data-layer="1"] .weight-arrow'
    );

  if (layer1WeightArrow) {

    const previousTransition =
      layer1WeightArrow.style.transition;

    layer1WeightArrow.style.transition =
      "none";

    layer1WeightArrow.style.transform =
      "";
    layer1WeightArrow.style.transformOrigin =
      "";

   // Restore it only when returning to a step
  // before the late backward-pass layout.
  if (currentStep < 20) {
    layer1WeightArrow.style.visibility = "";
  }


    void layer1WeightArrow.offsetWidth;

    layer1WeightArrow.style.transition =
      previousTransition;
  }
  // -------------------------------------------------------
  // REMOVE ORDINARY ACTIVE STATES
  // -------------------------------------------------------
  document
    .querySelectorAll(
      ".forward-active, " +
      ".backward-active, " +
      ".weight-gradient-active, " +
      ".operation-active, " +
      ".ellipsis-wiggle"
    )
    .forEach(element => {
      element.classList.remove(
        "forward-active",
        "backward-active",
        "weight-gradient-active",
        "operation-active",
        "ellipsis-wiggle"
      );
    });
  // -------------------------------------------------------
  // REMOVE TEMPORARY GRADIENT BOXES
  // -------------------------------------------------------
  document
    .querySelectorAll(".temporary-gradient-node")
    .forEach(element => element.remove());

    // -------------------------------------------------------
// RED BACKWARD ELLIPSIS VISIBILITY
//
// It belongs only to Steps 20, 21, and 22.
// Do NOT remove it because later gradient construction
// depends on this element existing.
// -------------------------------------------------------
const backwardRepeat =
  document.getElementById("backward-repeat");

if (backwardRepeat) {
  backwardRepeat.style.display =
    currentStep >= 20 && currentStep <= 22
      ? ""
      : "none";
}


  // -------------------------------------------------------
  // RESTORE ORIGINAL FORWARD NODES
  // -------------------------------------------------------
  const mmn = document.getElementById("mmn");
  const wn = document.getElementById("wn");
  const xn = document.getElementById("xn");
  const x2 = document.getElementById("x2");
  const zn = document.getElementById("zn");
  const network = document.getElementById("network");
  const finalLayer = document.querySelector(
    '.layer[data-layer="n"]'
  );
  const finalWeightArrow =
    finalLayer?.querySelector(".weight-arrow");
  if (mmn) {
    mmn.classList.remove("backward-hidden");
  }
  if (wn) {
    wn.classList.remove("backward-source-hidden");
  }
  if (finalWeightArrow) {
    finalWeightArrow.classList.remove(
      "backward-source-hidden"
    );
  }
  if (xn) {
    xn.classList.remove("backward-source-hidden");
  }
  if (x2) {
    x2.classList.remove("backward-source-hidden");
  }
  // -------------------------------------------------------
  // RESTORE ELLIPSIS
  // -------------------------------------------------------
  const ellipsis = document.getElementById("ellipsis");
  if (ellipsis) {
    ellipsis.classList.remove("derivative-mode");
    ellipsis.innerHTML = `
      <span class="ellipsis-dot">·</span>
      <span class="ellipsis-dot">·</span>
      <span class="ellipsis-dot">·</span>
    `;
  }
}
function setBackwardLabels(step) {
  const xnLabel = document.getElementById("xn-label");
  const znLabel = document.getElementById("zn-label");
  const wnLabel = document.getElementById("wn-label");
  // Reset all three labels first.
  if (xnLabel) {
    xnLabel.innerHTML = "X<sub>n</sub>";
  }
  if (znLabel) {
    znLabel.innerHTML = "Z<sub>n</sub>";
  }
  if (wnLabel) {
    wnLabel.innerHTML = "W<sub>n</sub>";
  }
  if (!step.derivativeLabels) return;
  if (
    step.derivativeLabels.includes("zn") &&
    znLabel
  ) {
    znLabel.innerHTML =
      "\\(\\frac{\\partial L}{\\partial Z_n}\\)";
  }
  if (
    step.derivativeLabels.includes("xn") &&
    xnLabel
  ) {
    xnLabel.innerHTML =
      "\\(\\frac{\\partial L}{\\partial X_n}\\)";
  }
  if (
    step.derivativeLabels.includes("wn") &&
    wnLabel
  ) {
    wnLabel.innerHTML =
      "\\(\\frac{\\partial L}{\\partial W_n}\\)";
  }
}

let step22Snapshot = null;

function captureStep22Snapshot() {
  const panel =
    document.querySelector(".network-panel");

  if (!panel) return;

  // ---------------------------------------------------------
  // Every visible red node that belongs to the completed
  // Step-22 backward computation.
  //
  // Do NOT maintain a hand-written ID list.
  // Capture what is actually rendered.
  // ---------------------------------------------------------

  const redNodes =
    Array.from(
      panel.querySelectorAll(
        ".temporary-gradient-node, " +
        ".backward-repeat, " +
        "#zn.backward-active, " +
        "#loss-function.backward-active, " +
        "#loss.backward-active"
      )
    ).filter(node => {
      const style =
        window.getComputedStyle(node);

      const rect =
        node.getBoundingClientRect();

      return (
        style.display !== "none" &&
        style.visibility !== "hidden" &&
        rect.width > 0 &&
        rect.height > 0
      );
    });


  const redArrows =
    Array.from(
      panel.querySelectorAll(
        "#network-arrows .backward-arrow"
      )
    );


  if (!redNodes.length) {
    console.warn(
      "Step 22 snapshot: no backward nodes found."
    );

    return;
  }


  const panelRect =
    panel.getBoundingClientRect();


  // ---------------------------------------------------------
  // Find the visual bounding box of the WHOLE Step-22
  // backward drawing.
  // ---------------------------------------------------------

  const nodeRects =
    redNodes.map(node =>
      node.getBoundingClientRect()
    );


  let minLeft =
    Math.min(
      ...nodeRects.map(r => r.left)
    );

  let maxRight =
    Math.max(
      ...nodeRects.map(r => r.right)
    );

  let minTop =
    Math.min(
      ...nodeRects.map(r => r.top)
    );

  let maxBottom =
    Math.max(
      ...nodeRects.map(r => r.bottom)
    );


  // Include arrow endpoints in the bounds too.

  redArrows.forEach(line => {

    const x1 =
      parseFloat(
        line.getAttribute("x1")
      ) + panelRect.left;

    const y1 =
      parseFloat(
        line.getAttribute("y1")
      ) + panelRect.top;

    const x2 =
      parseFloat(
        line.getAttribute("x2")
      ) + panelRect.left;

    const y2 =
      parseFloat(
        line.getAttribute("y2")
      ) + panelRect.top;


    minLeft =
      Math.min(minLeft, x1, x2);

    maxRight =
      Math.max(maxRight, x1, x2);

    minTop =
      Math.min(minTop, y1, y2);

    maxBottom =
      Math.max(maxBottom, y1, y2);
  });


  const width =
    maxRight - minLeft;

  const height =
    maxBottom - minTop;


  // ---------------------------------------------------------
  // Clone nodes using their EXACT rendered Step-22 positions.
  // ---------------------------------------------------------

  const nodes =
    redNodes.map(node => {

      const rect =
        node.getBoundingClientRect();

      const clone =
        node.cloneNode(true);

      // Save the original ID so Step 23 can identify
      // individual copied nodes without duplicating DOM IDs.
      clone.dataset.sourceId =
        node.id || "";



      // IDs cannot be duplicated.
      clone.removeAttribute("id");


      // IMPORTANT:
      // getBoundingClientRect() already contains every scale /
      // translation used to make Step 22 look correct.
      //
      // Therefore the clone receives the FINAL rendered size
      // and position and gets NO old transform.

      clone.style.position =
        "absolute";

      clone.style.left =
        `${rect.left - minLeft}px`;

      clone.style.top =
        `${rect.top - minTop}px`;

      clone.style.width =
        `${rect.width}px`;

      clone.style.height =
        `${rect.height}px`;

      clone.style.transform =
        "none";

      clone.style.transformOrigin =
        "center center";

      clone.style.margin =
        "0";

      clone.style.visibility =
        "visible";

      clone.style.opacity =
        "1";

      clone.style.transition =
        "none";

      return clone;
    });


  // ---------------------------------------------------------
  // Save arrow geometry relative to the same bounding box.
  // ---------------------------------------------------------

  const arrows =
    redArrows.map(line => {

      const x1 =
        parseFloat(
          line.getAttribute("x1")
        ) +
        panelRect.left -
        minLeft;

      const y1 =
        parseFloat(
          line.getAttribute("y1")
        ) +
        panelRect.top -
        minTop;

      const x2 =
        parseFloat(
          line.getAttribute("x2")
        ) +
        panelRect.left -
        minLeft;

      const y2 =
        parseFloat(
          line.getAttribute("y2")
        ) +
        panelRect.top -
        minTop;


      return {
        id: line.id,
        x1,
        y1,
        x2,
        y2
      };
    });


  step22Snapshot = {
    width,
    height,
    nodes,
    arrows
  };
}

function renderCompletePassSummary() {
  const network =
    document.querySelector(".network");

  if (!network) return;

    // Remove the ORIGINAL Step-22 backward ellipsis.
  // The correct copy is already saved inside step22Snapshot.
  const oldBackwardRepeat =
    document.getElementById("backward-repeat");

  if (oldBackwardRepeat) {
    oldBackwardRepeat.remove();
  }

  if (!step22Snapshot) {
    console.warn(
      "Cannot render Step 23: Step 22 snapshot is missing."
    );

    return;
  }


  // =========================================================
  // SAVE ORIGINAL NETWORK
  // =========================================================

  if (!network.dataset.originalHtml) {
    network.dataset.originalHtml =
      network.innerHTML;
  }


  // =========================================================
  // STEP 23 LAYOUT
  // =========================================================

  network.classList.add(
    "complete-summary"
  );


  network.innerHTML = `

    <!-- =====================================================
         FORWARD PASS
    ====================================================== -->

    <div class="complete-pass-section complete-forward-pass">

      <div class="complete-pass-label forward-label">
        Forward<br>Pass
      </div>

      <div class="complete-network-row">

        <div class="complete-value-node complete-forward-node">
          <div class="node-name">\\(X_1\\)</div>
          <div class="shape">d × b</div>
        </div>

        <div class="complete-arrow complete-forward-arrow"><svg viewBox="0 0 36 16" width="36" height="16" aria-hidden="true"><path d="M1 8 H26" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><path d="M26 3 L36 8 L26 13 Z" fill="currentColor"/></svg></div>


        <div class="complete-layer">

          <div class="complete-weight-node complete-forward-node">
            <div>\\(W_1\\)</div>
            <div class="shape">d × d</div>
          </div>

          <div class="complete-weight-arrow"><svg viewBox="0 0 16 26" width="16" height="26" aria-hidden="true"><path d="M8 1 V16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><path d="M3 16 L8 26 L13 16 Z" fill="currentColor"/></svg></div>

          <div class="complete-operation-node complete-forward-operation">
            MM
          </div>

        </div>


        <div class="complete-arrow complete-forward-arrow"><svg viewBox="0 0 36 16" width="36" height="16" aria-hidden="true"><path d="M1 8 H26" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><path d="M26 3 L36 8 L26 13 Z" fill="currentColor"/></svg></div>


        <div class="complete-value-node complete-forward-node">
          <div class="node-name">\\(Z_1\\)</div>
          <div class="shape">d × b</div>
        </div>


        <div class="complete-arrow complete-forward-arrow"><svg viewBox="0 0 36 16" width="36" height="16" aria-hidden="true"><path d="M1 8 H26" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><path d="M26 3 L36 8 L26 13 Z" fill="currentColor"/></svg></div>


        <div class="complete-operation-node complete-forward-operation">
          σ
        </div>


        <div class="complete-arrow complete-forward-arrow"><svg viewBox="0 0 36 16" width="36" height="16" aria-hidden="true"><path d="M1 8 H26" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><path d="M26 3 L36 8 L26 13 Z" fill="currentColor"/></svg></div>


        <div class="complete-value-node complete-forward-node">
          <div class="node-name">\\(X_2\\)</div>
          <div class="shape">d × b</div>
        </div>


        <div class="complete-arrow complete-forward-arrow"><svg viewBox="0 0 36 16" width="36" height="16" aria-hidden="true"><path d="M1 8 H26" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><path d="M26 3 L36 8 L26 13 Z" fill="currentColor"/></svg></div>


        <div class="complete-forward-ellipsis">
          <span>•</span>
          <span>•</span>
          <span>•</span>
        </div>


        <div class="complete-arrow complete-forward-arrow"><svg viewBox="0 0 36 16" width="36" height="16" aria-hidden="true"><path d="M1 8 H26" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><path d="M26 3 L36 8 L26 13 Z" fill="currentColor"/></svg></div>


        <div class="complete-value-node complete-forward-node">
          <div class="node-name">\\(X_n\\)</div>
          <div class="shape">d × b</div>
        </div>


        <div class="complete-arrow complete-forward-arrow"><svg viewBox="0 0 36 16" width="36" height="16" aria-hidden="true"><path d="M1 8 H26" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><path d="M26 3 L36 8 L26 13 Z" fill="currentColor"/></svg></div>


        <div class="complete-layer">

          <div class="complete-weight-node complete-forward-node">
            <div>\\(W_n\\)</div>
            <div class="shape">d × d</div>
          </div>

          <div class="complete-weight-arrow"><svg viewBox="0 0 16 26" width="16" height="26" aria-hidden="true"><path d="M8 1 V16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><path d="M3 16 L8 26 L13 16 Z" fill="currentColor"/></svg></div>

          <div class="complete-operation-node complete-forward-operation">
            MM
          </div>

        </div>


        <div class="complete-arrow complete-forward-arrow"><svg viewBox="0 0 36 16" width="36" height="16" aria-hidden="true"><path d="M1 8 H26" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><path d="M26 3 L36 8 L26 13 Z" fill="currentColor"/></svg></div>


        <div class="complete-value-node complete-forward-node">
          <div class="node-name">\\(Z_n\\)</div>
          <div class="shape">d × b</div>
        </div>


        <div class="complete-arrow complete-forward-arrow"><svg viewBox="0 0 36 16" width="36" height="16" aria-hidden="true"><path d="M1 8 H26" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><path d="M26 3 L36 8 L26 13 Z" fill="currentColor"/></svg></div>


        <div class="complete-operation-node complete-forward-operation">
          f
        </div>


        <div class="complete-arrow complete-forward-arrow"><svg viewBox="0 0 36 16" width="36" height="16" aria-hidden="true"><path d="M1 8 H26" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><path d="M26 3 L36 8 L26 13 Z" fill="currentColor"/></svg></div>


        <div class="complete-value-node complete-loss-node">
          <div class="node-name">L</div>
        </div>

      </div>

    </div>


    <!-- =====================================================
         BACKWARD PASS
    ====================================================== -->

    <div class="complete-pass-section complete-backward-pass">

      <div class="complete-pass-label backward-label">
        Backward<br>Pass
      </div>

      <div class="step23-backward-viewport">

        <div
          id="step23-backward-copy"
          class="step23-backward-copy"
          style="
            width: ${step22Snapshot.width}px;
            height: ${step22Snapshot.height}px;
          "
        >

          <svg
            class="step23-backward-svg"
            viewBox="0 0 ${step22Snapshot.width} ${step22Snapshot.height}"
            width="${step22Snapshot.width}"
            height="${step22Snapshot.height}"
          >

            <defs>

              <marker
                id="step23-backward-arrowhead"
                markerWidth="5"
                markerHeight="5"
                refX="4.5"
                refY="2.5"
                orient="auto"
                markerUnits="strokeWidth"
              >

                <path
                  d="M 0 0 L 5 2.5 L 0 5 z"
                  fill="#d84b4b"
                />

              </marker>

            </defs>

          </svg>

        </div>

      </div>

    </div>
  `;


  // =========================================================
  // ADD THE EXACT STEP-22 NODES
  // =========================================================

  const copy =
    document.getElementById(
      "step23-backward-copy"
    );


  // Give the frozen summary its own layout. Never reposition the live Step-22 nodes.
  // Match the forward row's node-to-node rhythm (arrow width plus its two gaps).
  const forwardRow = network.querySelector('.complete-network-row');
  const gap = network.querySelector('.complete-arrow').offsetWidth +
    2 * parseFloat(getComputedStyle(forwardRow).columnGap);
  const columns = [
    ['grad-w1-active', 'grad-x1-active'],
    ['grad-z1-active'],
    ['backward-repeat'],
    ['grad-zn2-upstream'],
    ['grad-zn2-active'],
    ['grad-wn1-active', 'grad-xn1-active'],
    ['grad-zn-prev-upstream'],
    ['grad-zn-prev-active'],
    ['branch-grad-wn', 'branch-grad-xn'],
    ['zn'],
    ['loss-function'],
    ['loss']
  ];
  const copiedNodes = new Map();
  step22Snapshot.nodes.forEach(savedNode => {
    const clone = savedNode.cloneNode(true);
    copy.appendChild(clone);
    copiedNodes.set(clone.dataset.sourceId, clone);
  });
  const weightIds = new Set(['grad-w1-active', 'grad-wn1-active', 'branch-grad-wn']);
  const lowerIds = new Set(['grad-x1-active', 'grad-xn1-active', 'branch-grad-xn',
    'grad-zn2-active', 'grad-zn-prev-active']);
  const box = node => ({x: parseFloat(node.style.left), y: parseFloat(node.style.top),
    width: parseFloat(node.style.width), height: parseFloat(node.style.height)});
  const upperHeight = Math.max(0, ...[...weightIds].map(id => copiedNodes.get(id)).filter(Boolean).map(node => box(node).height));
  const lowerHeight = Math.max(0, ...[...lowerIds].map(id => copiedNodes.get(id)).filter(Boolean).map(node => box(node).height));
  const upperCenter = upperHeight / 2;
  const lowerCenter = upperHeight + gap + lowerHeight / 2;
  const spineCenter = (upperCenter + lowerCenter) / 2;
  let left = 0;
  columns.forEach(ids => {
    const nodes = ids.map(id => copiedNodes.get(id)).filter(Boolean);
    if (!nodes.length) return;
    const width = Math.max(...nodes.map(node => box(node).width));
    nodes.forEach(node => {
      const rect = box(node);
      const id = node.dataset.sourceId;
      const center = weightIds.has(id) ? upperCenter : lowerIds.has(id) ? lowerCenter : spineCenter;
      node.style.left = `${left + (width - rect.width) / 2}px`;
      node.style.top = `${center - rect.height / 2}px`;
    });
    left += width + gap;
  });
  const width = left - gap;
  const height = lowerCenter + lowerHeight / 2;
  copy.style.width = `${width}px`;
  copy.style.height = `${height}px`;
  const svg = copy.querySelector('.step23-backward-svg');
  svg.setAttribute('viewBox', `0 0 ${width} ${height}`);
  svg.setAttribute('width', width);
  svg.setAttribute('height', height);

  // Recover each captured arrow's nodes from its original endpoints, then anchor
  // it to the edges of the repositioned boxes. Keep the existing arrow styling.
  const endpointNode = (x, y) => step22Snapshot.nodes.reduce((nearest, node) => {
    const rect = box(node);
    const dx = Math.max(rect.x - x, 0, x - rect.x - rect.width);
    const dy = Math.max(rect.y - y, 0, y - rect.y - rect.height);
    const distance = dx * dx + dy * dy;
    return !nearest || distance < nearest.distance ? {node, distance} : nearest;
  }, null).node.dataset.sourceId;
  step22Snapshot.arrows.forEach(arrow => {
    const from = box(copiedNodes.get(endpointNode(arrow.x1, arrow.y1)));
    const to = box(copiedNodes.get(endpointNode(arrow.x2, arrow.y2)));
    const dx = to.x + to.width / 2 - from.x - from.width / 2;
    const dy = to.y + to.height / 2 - from.y - from.height / 2;
    const clip = rect => Math.min(rect.width / 2 / Math.abs(dx), rect.height / 2 / Math.abs(dy));
    const start = clip(from), end = clip(to);
    const line = document.createElementNS('http://www.w3.org/2000/svg', 'line');
    for (const [name, value] of Object.entries({
      x1: from.x + from.width / 2 + dx * start,
      y1: from.y + from.height / 2 + dy * start,
      x2: to.x + to.width / 2 - dx * end,
      y2: to.y + to.height / 2 - dy * end,
      class: 'backward-arrow', 'marker-end': 'url(#step23-backward-arrowhead)'
    })) line.setAttribute(name, value);
    svg.appendChild(line);
  });


  // =========================================================
  // MATHJAX
  // =========================================================

  if (
    window.MathJax &&
    typeof MathJax.typesetPromise === "function"
  ) {

    MathJax.typesetPromise([
      network
    ]);

  }
}

function restoreNormalNetwork() {
  const network =
    document.querySelector(".network");

  if (
    !network ||
    !network.dataset.originalHtml
  ) {
    return;
  }

  network.innerHTML =
    network.dataset.originalHtml;

  network.classList.remove(
    "complete-summary"
  );

  drawNetworkArrows();

  if (window.MathJax?.typesetPromise) {
    MathJax.typesetPromise([network]);
  }
}
function highlightElements(step) {

  // =======================================================
  // STEP 23
  //
  // We are entering Step 23 FROM the completed Step 22.
  //
  // Capture Step 22 BEFORE clearHighlights() deletes its
  // gradient nodes and BEFORE clearBackwardArrows() deletes
  // its red SVG arrows.
  // =======================================================

  if (currentStep === 23) {

    // A resize redraws the summary too; retain the original Step-22 snapshot.
    if (!document.getElementById('network').classList.contains('complete-summary')) {
      const previousSnapshot = step22Snapshot;
      captureStep22Snapshot();
      // Returning from the summary can leave Step 22's async branches pending.
      // Keep the complete summary snapshot until a complete replacement exists.
      if (previousSnapshot && previousSnapshot.nodes.some(saved =>
        !step22Snapshot.nodes.some(node => node.dataset.sourceId === saved.dataset.sourceId))) {
        step22Snapshot = previousSnapshot;
      }
    }

    clearHighlights();
    clearBackwardArrows();

    renderCompletePassSummary();

    return;
  }


  // -------------------------------------------------------
  // NORMAL RESET FOR EVERY OTHER STEP
  // -------------------------------------------------------

  clearHighlights();
  clearBackwardArrows();


  // Only restore the full gray forward-arrow chain
  // before the late backward-pass layout takes over.

  if (currentStep < 20) {
    showAllForwardArrows();
  }


  // -------------------------------------------------------
  // FORWARD ACTIVE VALUES
  // -------------------------------------------------------
  if (step.active) {
    step.active.forEach(id => {
      const element =
        document.getElementById(id);
      if (!element) return;
      if (step.phase === "forward") {
        element.classList.add("forward-active");
      }
    });
  }
  // -------------------------------------------------------
  // BACKWARD ACTIVE VALUES
  // -------------------------------------------------------
  if (step.activeBackward) {
    step.activeBackward.forEach(id => {
      const element =
        document.getElementById(id);
      if (!element) return;
      element.classList.add("backward-active");
    });
  }
  // -------------------------------------------------------
  // OPERATION PULSE
  // -------------------------------------------------------
  if (step.operation) {
    step.operation.forEach(id => {
      const element =
        document.getElementById(id);
      if (!element) return;
      element.classList.add("operation-active");
    });
  }
  // -------------------------------------------------------
  // FORWARD ELLIPSIS
  // -------------------------------------------------------
  if (step.wiggle) {
    step.wiggle.forEach(id => {
      const element =
        document.getElementById(id);
      if (!element) return;
      element.classList.add("ellipsis-wiggle");
    });
  }
  // =======================================================
  // CUMULATIVE BACKWARD PATH
  // =======================================================
    if (currentStep >= 13) {

    hideForwardArrow(
        "loss-function",
        "loss"
    );

    const loss =
        document.getElementById("loss");

    const lossFunction =
        document.getElementById("loss-function");

    // L remains red once backprop begins.
    if (loss) {
        loss.classList.add("backward-active");
    }

    // f remains red while it is part of the
    // established backward path.
    if (lossFunction) {
        lossFunction.classList.add("backward-active");
    }

    drawBackwardArrow(
        "loss",
        "loss-function",
        "back-l-f"
    );
    }
  if (currentStep >= 14) {
    hideForwardArrow(
      "zn",
      "loss-function"
    );
    drawBackwardArrow(
      "loss-function",
      "zn",
      "back-f-zn"
    );
    // dL/dZn stays red for EVERY later step.
    const zn =
      document.getElementById("zn");
    if (zn) {
      zn.classList.add("backward-active");
    }
  }
    // =======================================================
    // STEP 15+
    // Layer n branch
    // =======================================================
    if (currentStep >= 15) {
        // The final layer is now represented by the RED
        // backward computation. None of its old gray
        // forward arrows should remain.
        hideForwardArrow(
            "ellipsis",
            "xn"
        );
        hideForwardArrow(
            "xn",
            "mmn"
        );
        hideForwardArrow(
            "mmn",
            "zn"
        );
        hideForwardArrow(
            "zn",
            "loss-function"
        );
        hideForwardArrow(
            "loss-function",
            "loss"
        );
        requestAnimationFrame(() => {
            drawZnGradientBranches();
        });
    }
    // =======================================================
    // STEP 16
    // dL/dXn -> dL/dZ(n-1)
    // =======================================================
    if (currentStep === 16) {
        // The forward chain ends at the ellipsis now.
        // Xn has been replaced by the backward gradient structure,
        // so hide the old gray ellipsis -> Xn arrow.
        hideForwardArrow(
            "ellipsis",
            "xn"
        );
        requestAnimationFrame(() => {
            drawPreviousLayerGradient(false);
        });
    }
  // =======================================================
  // STEP 17+
  // Put dL/dZ(n-1) into the horizontal chain.
  // =======================================================
  if (currentStep >= 17) {
    requestAnimationFrame(() => {
      drawPreviousLayerGradient(true);
    });
  }
  // =======================================================
  // STEP 18+
  // Branch at layer n-1
  // =======================================================
  if (currentStep >= 18) {
    requestAnimationFrame(() => {
      drawNMinusOneBranches();
    });
  }
  // =======================================================
  // STEP 19+
  // Continue to dL/dZ(n-2)
  // =======================================================
  if (currentStep === 19) {
    requestAnimationFrame(() => {
      drawNMinusTwoGradient(false);
    });
  }
// =======================================================
// STEP 20+
// Repeating middle layers
// =======================================================
if (currentStep >= 20) {

  // Hide the remaining gray forward network.
  [
    "x1",
    "w1",
    "mm1",
    "z1",
    "sigmoid1",
    "x2",
    "ellipsis"
  ].forEach(id => {

    const node =
      document.getElementById(id);

    if (node) {
      node.style.visibility = "hidden";
    }

  });


  // Hide W1 -> MM1.
  const layer1WeightArrow =
    document.querySelector(
      '.layer[data-layer="1"] .weight-arrow'
    );

  if (layer1WeightArrow) {
    layer1WeightArrow.style.visibility =
      "hidden";
  }


  // Hide gray horizontal arrows.
  [
    ["x1", "mm1"],
    ["mm1", "z1"],
    ["z1", "sigmoid1"],
    ["sigmoid1", "x2"],
    ["x2", "ellipsis"]
  ].forEach(([from, to]) => {

    hideForwardArrow(from, to);

  });


  // Build the COMPLETE Step-20 structure.
  requestAnimationFrame(() => {

    drawNMinusTwoGradient(true);

  });
}
  // =======================================================
  // STEP 21+
  // Reach dL/dZ1
  // =======================================================
  if (currentStep >= 21) {
    requestAnimationFrame(() => {
      drawZ1Gradient();
    });
  }
    // =======================================================
    // STEP 22
    // Final W1 / X1 branch
    // =======================================================
    if (currentStep >= 22) {
        requestAnimationFrame(() => {
            drawFirstLayerBranches();
        });
    }

}
/* =========================================================
   NETWORK ARROWS
========================================================= */
const networkPanel = document.querySelector(".network-panel");
const arrowSvg = document.getElementById("network-arrows");
const forwardConnections = [
  ["x1", "mm1"],
  ["mm1", "z1"],
  ["z1", "sigmoid1"],
  ["sigmoid1", "x2"],
  // Show that computation continues through omitted layers.
  ["x2", "ellipsis"],
  ["ellipsis", "xn"],
  ["xn", "mmn"],
  ["mmn", "zn"],
  ["zn", "loss-function"],
  ["loss-function", "loss"]
];
function drawNetworkArrows() {
  const panelRect = networkPanel.getBoundingClientRect();
  arrowSvg.innerHTML = `
    <defs>
      <!-- Gray forward arrowhead -->
      <marker
        id="arrowhead"
        markerWidth="5"
        markerHeight="5"
        refX="4.5"
        refY="2.5"
        orient="auto"
        markerUnits="strokeWidth"
      >
        <path
          d="M 0 0 L 5 2.5 L 0 5 z"
          fill="#9aa4b2"
        />
      </marker>
      <!-- Red backward arrowhead -->
      <marker
        id="backward-arrowhead"
        markerWidth="5"
        markerHeight="5"
        refX="4.5"
        refY="2.5"
        orient="auto"
        markerUnits="strokeWidth"
      >
        <path
          d="M 0 0 L 5 2.5 L 0 5 z"
          fill="#d84b4b"
        />
      </marker>
    </defs>
  `;
  forwardConnections.forEach(([fromId, toId]) => {
    const from = document.getElementById(fromId);
    const to = document.getElementById(toId);
    if (!from || !to) return;
    const fromRect = from.getBoundingClientRect();
    const toRect = to.getBoundingClientRect();
    const x1 =
      fromRect.right - panelRect.left;
    const y1 =
      fromRect.top +
      fromRect.height / 2 -
      panelRect.top;
    const x2 =
      toRect.left -
      panelRect.left -
      7;
    const y2 =
      toRect.top +
      toRect.height / 2 -
      panelRect.top;
    const line =
      document.createElementNS(
        "http://www.w3.org/2000/svg",
        "line"
      );
    // IMPORTANT:
    // Give every forward arrow its own ID.
    //
    // Example:
    // loss-function -> loss
    //
    // becomes:
    // forward-loss-function-loss
    line.setAttribute(
      "id",
      `forward-${fromId}-${toId}`
    );
    line.setAttribute("x1", x1);
    line.setAttribute("y1", y1);
    line.setAttribute("x2", x2);
    line.setAttribute("y2", y2);
    line.setAttribute(
      "class",
      "network-arrow"
    );
    line.setAttribute(
      "marker-end",
      "url(#arrowhead)"
    );
    arrowSvg.appendChild(line);
  });
}
/*
  Hide one of the permanent gray forward arrows.
  Example:
      hideForwardArrow("loss-function", "loss");
  hides:
      f  →  L
*/
function hideForwardArrow(fromId, toId) {
  const arrow =
    document.getElementById(
      `forward-${fromId}-${toId}`
    );
  if (arrow) {
    arrow.style.display = "none";
  }
}
/*
  Restore every gray forward arrow before rendering
  the next step.
*/
function showAllForwardArrows() {
  document
    .querySelectorAll(".network-arrow")
    .forEach(arrow => {
      arrow.style.display = "";
    });
}
/* =========================================================
   BACKWARD ARROWS
   Unlike the permanent gray forward arrows, these red arrows
   are created only when a backward step needs them.
========================================================= */
/* =========================================================
   BACKWARD ARROWS
========================================================= */
function clearBackwardArrows() {
  document
    .querySelectorAll(".backward-arrow")
    .forEach(arrow => arrow.remove());
}
function redrawCurrentBackwardArrows() {
  // -------------------------------------------------------
  // START CLEAN
  // -------------------------------------------------------
  clearBackwardArrows();
  // -------------------------------------------------------
  // STEP 13+
  //
  // f ← L
  // -------------------------------------------------------
  if (currentStep >= 13) {
    hideForwardArrow(
      "loss-function",
      "loss"
    );
    drawBackwardArrow(
      "loss",
      "loss-function",
      "back-l-f"
    );
  }
  // -------------------------------------------------------
  // STEP 14+
  //
  // dL/dZ_n ← f ← L
  // -------------------------------------------------------
  if (currentStep >= 14) {
    hideForwardArrow(
      "zn",
      "loss-function"
    );
    const zn =
      document.getElementById("zn");
    if (zn) {
      zn.classList.add("backward-active");
    }
    drawBackwardArrow(
      "loss-function",
      "zn",
      "back-f-zn"
    );
  }
  // -------------------------------------------------------
  // STEP 15+
  //
  // dL/dZ_n branches into:
  //
  //      dL/dW_n
  //         ↖
  //          dL/dZ_n
  //         ↙
  //      dL/dX_n
  // -------------------------------------------------------
  if (currentStep >= 15) {
    const gradWn =
      document.getElementById(
        "branch-grad-wn"
      );
    const gradXn =
      document.getElementById(
        "branch-grad-xn"
      );
    if (gradWn) {
      drawBranchArrow(
        "zn",
        "branch-grad-wn"
      );
    }
    if (gradXn) {
      drawBranchArrow(
        "zn",
        "branch-grad-xn"
      );
    }
  }
  // -------------------------------------------------------
  // STEP 16+
  //
  // dL/dZ_(n-1) ← dL/dX_n
  // -------------------------------------------------------
  if (currentStep >= 16) {
    const previousGradient =
      document.getElementById(
        "grad-zn-prev-active"
      );
    if (previousGradient) {
      drawBackwardArrow(
        "branch-grad-xn",
        "grad-zn-prev-active",
        "back-xn-zn-prev"
      );
    }
  }
    // -------------------------------------------------------
    // STEP 17+
    // Previous-layer upstream gradient
    // -------------------------------------------------------
    if (currentStep >= 17) {
        const oldPreviousGradient =
            document.getElementById(
                "grad-zn-prev-active"
            );
        const upstreamGradient =
            document.getElementById(
                "grad-zn-prev-upstream"
            );
        if (
            oldPreviousGradient &&
            upstreamGradient
        ) {
            drawBackwardArrow(
                "grad-zn-prev-active",
                "grad-zn-prev-upstream",
                "back-zn-prev-upstream"
            );
        }
    }

    // -------------------------------------------------------
    // STEP 18+
    //
    // dL/dZ_(n-1) branches into:
    //
    //      dL/dW_(n-1)
    //           ↖
    //        dL/dZ_(n-1)
    //           ↙
    //      dL/dX_(n-1)
    // -------------------------------------------------------
    if (currentStep >= 18) {

        const source =
            document.getElementById(
                "grad-zn-prev-upstream"
            );

        const gradW =
            document.getElementById(
                "grad-wn1-active"
            );

        const gradX =
            document.getElementById(
                "grad-xn1-active"
            );

        if (source && gradW) {
            drawBranchArrow(
                "grad-zn-prev-upstream",
                "grad-wn1-active"
            );
        }

        if (source && gradX) {
            drawBranchArrow(
                "grad-zn-prev-upstream",
                "grad-xn1-active"
            );
        }
    }

// =======================================================
// STEP 19+
// Continue to dL/dZ(n-2)
// =======================================================

if (currentStep === 19) {

  requestAnimationFrame(() => {

    drawNMinusTwoGradient(false);

  });
}


// =======================================================
// STEP 20+
// Repeating middle layers
// =======================================================

if (currentStep >= 20) {

  // -----------------------------------------------------
  // HIDE THE REMAINING GRAY FORWARD NETWORK
  // -----------------------------------------------------

  [
    "x1",
    "w1",
    "mm1",
    "z1",
    "sigmoid1",
    "x2",
    "ellipsis"
  ].forEach(id => {

    const node =
      document.getElementById(id);

    if (node) {
      node.style.visibility =
        "hidden";
    }

  });


  // Hide W1 -> MM1.
  const layer1WeightArrow =
    document.querySelector(
      '.layer[data-layer="1"] .weight-arrow'
    );

  if (layer1WeightArrow) {

    layer1WeightArrow.style.visibility =
      "hidden";

  }


  // Hide remaining gray horizontal arrows.
  [
    ["x1", "mm1"],
    ["mm1", "z1"],
    ["z1", "sigmoid1"],
    ["sigmoid1", "x2"],
    ["x2", "ellipsis"]
  ].forEach(([from, to]) => {

    hideForwardArrow(
      from,
      to
    );

  });


  // -----------------------------------------------------
  // CREATE THE COMPLETE STEP-20 STRUCTURE
  //
  // This creates:
  //
  // second dL/dZ_(n-2)
  //
  // AFTER it exists, create the red ellipsis.
  // -----------------------------------------------------

  requestAnimationFrame(() => {

    drawNMinusTwoGradient(true);


    const waitForSecondZn2 = () => {

      const secondZn2 =
        document.getElementById(
          "grad-zn2-upstream"
        );


      if (!secondZn2) {

        requestAnimationFrame(
          waitForSecondZn2
        );

        return;
      }


      // The second node now exists.
      // Give its positioning one frame to commit.

      requestAnimationFrame(() => {

        drawBackwardRepeat();

      });

    };


    waitForSecondZn2();

  });
}

// -------------------------------------------------------
// STEP 21+
//
// repeating ellipsis -> dL/dZ1
// -------------------------------------------------------

if (currentStep >= 21) {

  if (
    document.getElementById("backward-repeat") &&
    document.getElementById("grad-z1-active")
  ) {

    drawBackwardArrow(
      "backward-repeat",
      "grad-z1-active",
      "back-repeat-z1"
    );
  }
}


// -------------------------------------------------------
// STEP 22
//
// dL/dZ1 branches to W1 and X1
// -------------------------------------------------------

if (currentStep >= 22) {

  if (
    document.getElementById("grad-z1-active") &&
    document.getElementById("grad-w1-active")
  ) {

    drawBranchArrow(
      "grad-z1-active",
      "grad-w1-active"
    );
  }


  if (
    document.getElementById("grad-z1-active") &&
    document.getElementById("grad-x1-active")
  ) {

    drawBranchArrow(
      "grad-z1-active",
      "grad-x1-active"
    );
  }
}
}
/*
  Draw a red arrow from the object on the RIGHT
  toward the object on the LEFT.
      LEFT  <----------  RIGHT
*/
function drawBackwardArrow(
  fromId,
  toId,
  arrowId
) {
  const from =
    document.getElementById(fromId);
  const to =
    document.getElementById(toId);
  if (!from || !to) return;
  const panelRect =
    networkPanel.getBoundingClientRect();
  const fromRect =
    from.getBoundingClientRect();
  const toRect =
    to.getBoundingClientRect();
  // -------------------------------------------------------
  // CENTERS OF THE TWO OBJECTS
  // -------------------------------------------------------
  const fromCenterX =
    fromRect.left +
    fromRect.width / 2;
  const fromCenterY =
    fromRect.top +
    fromRect.height / 2;
  const toCenterX =
    toRect.left +
    toRect.width / 2;
  const toCenterY =
    toRect.top +
    toRect.height / 2;
  // Direction from source -> destination.
  const dx =
    toCenterX - fromCenterX;
  const dy =
    toCenterY - fromCenterY;
  // -------------------------------------------------------
  // FIND WHERE THE LINE SHOULD EXIT THE SOURCE BOX
  // -------------------------------------------------------
  const sourceScale =
    1 /
    Math.max(
      Math.abs(dx) / (fromRect.width / 2),
      Math.abs(dy) / (fromRect.height / 2)
    );
  const x1 =
    fromCenterX +
    dx * sourceScale -
    panelRect.left;
  const y1 =
    fromCenterY +
    dy * sourceScale -
    panelRect.top;
  // -------------------------------------------------------
  // FIND WHERE THE LINE SHOULD ENTER THE DESTINATION BOX
  // -------------------------------------------------------
  const destinationScale =
    1 /
    Math.max(
      Math.abs(dx) / (toRect.width / 2),
      Math.abs(dy) / (toRect.height / 2)
    );
  const x2 =
    toCenterX -
    dx * destinationScale -
    panelRect.left;
  const y2 =
    toCenterY -
    dy * destinationScale -
    panelRect.top;
  // -------------------------------------------------------
  // CREATE ARROW
  // -------------------------------------------------------
  const line =
    document.createElementNS(
      "http://www.w3.org/2000/svg",
      "line"
    );
  line.setAttribute(
    "id",
    arrowId
  );
  line.setAttribute(
    "x1",
    x1
  );
  line.setAttribute(
    "y1",
    y1
  );
  line.setAttribute(
    "x2",
    x2
  );
  line.setAttribute(
    "y2",
    y2
  );
  line.setAttribute(
    "class",
    "backward-arrow"
  );
  line.setAttribute(
    "marker-end",
    "url(#backward-arrowhead)"
  );
  arrowSvg.appendChild(line);
}
/*
  At dL/dZ_n, the gradient splits.
               dL/dW_n
                  ↖
  dL/dX_n   ←   dL/dZ_n
*/
function drawZnGradientBranches() {
  const zn =
    document.getElementById("zn");
  const mmn =
    document.getElementById("mmn");
  const originalWn =
    document.getElementById("wn");
  const originalXn =
    document.getElementById("xn");
  const finalLayer =
    document.querySelector(
      '.layer[data-layer="n"]'
    );
  const originalWeightArrow =
    finalLayer?.querySelector(".weight-arrow");
  if (!zn) return;
  // Hide the forward objects they replace.
  if (mmn) {
    mmn.classList.add("backward-hidden");
  }
  if (originalWn) {
    originalWn.classList.add(
      "backward-source-hidden"
    );
  }
  if (originalWeightArrow) {
    originalWeightArrow.classList.add(
      "backward-source-hidden"
    );
  }
  if (originalXn) {
    originalXn.classList.add(
      "backward-source-hidden"
    );
  }
  const panelRect =
    networkPanel.getBoundingClientRect();
  const znRect =
    zn.getBoundingClientRect();
  // -------------------------------------------------------
  // dL/dWn
  // -------------------------------------------------------
  const gradW =
    document.createElement("div");
  gradW.id =
    "branch-grad-wn";
  gradW.className =
    "temporary-gradient-node branch-gradient backward-active";
  gradW.innerHTML = `
    <div class="gradient-math">
      \\(\\frac{\\partial L}{\\partial W_n}\\)
    </div>
    <div class="shape">
      d × d
    </div>
    <div class="gradient-stop">
      stops here
    </div>
  `;
  // -------------------------------------------------------
  // dL/dXn
  // -------------------------------------------------------
  const gradX =
    document.createElement("div");
  gradX.id =
    "branch-grad-xn";
  gradX.className =
    "temporary-gradient-node branch-gradient backward-active";
  gradX.innerHTML = `
    <div class="gradient-math">
      \\(\\frac{\\partial L}{\\partial X_n}\\)
    </div>
    <div class="shape">
      d × b
    </div>
  `;
  networkPanel.appendChild(gradW);
  networkPanel.appendChild(gradX);
  // -------------------------------------------------------
  // POSITION
  //
  // Same x-coordinate.
  // Equal distance above/below dL/dZn.
  // -------------------------------------------------------
  const znLeft =
    znRect.left -
    panelRect.left;
  const znCenterY =
    znRect.top +
    znRect.height / 2 -
    panelRect.top;
  // -------------------------------------------------------
  // POSITION FINAL-LAYER BRANCH
  //
  // Keep both branch gradients LEFT of dL/dZ_n,
  // with enough horizontal room for clean diagonal arrows.
  //
  //          dL/dW_n
  //              ↖
  //               dL/dZ_n
  //              ↙
  //          dL/dX_n
  // -------------------------------------------------------
  const branchLeft =
    znLeft - 145;
  // Both branch boxes are vertically aligned.
  gradW.style.left =
    `${branchLeft}px`;
  gradX.style.left =
    `${branchLeft}px`;
  // Keep them close together vertically and symmetric
  // around dL/dZ_n.
  gradW.style.top =
    `${znCenterY - 112}px`;
  gradX.style.top =
    `${znCenterY + 18}px`;
  const finish = () => {
    redrawCurrentBackwardArrows();
  };
  if (
    window.MathJax &&
    typeof MathJax.typesetPromise === "function"
  ) {
    MathJax
      .typesetPromise([gradW, gradX])
      .then(finish);
  } else {
    finish();
  }
}
function drawBranchArrow(
  fromId,
  toId
) {
  const arrowId =
    `branch-${fromId}-${toId}`;
  drawBackwardArrow(
    fromId,
    toId,
    arrowId
  );
}
function drawPreviousLayerGradient(moveIntoNetwork = false) {

  const gradXn =
    document.getElementById("branch-grad-xn");

  const ellipsis =
    document.getElementById("ellipsis");

  if (!gradXn || !ellipsis) return;


  const panelRect =
    networkPanel.getBoundingClientRect();


  // =======================================================
  // CREATE / FIND THE STEP-16 dL/dZ_(n-1)
  // =======================================================

  let gradPrev =
    document.getElementById(
      "grad-zn-prev-active"
    );


  if (!gradPrev) {

    gradPrev =
      document.createElement("div");

    gradPrev.id =
      "grad-zn-prev-active";

    gradPrev.className =
      "temporary-gradient-node branch-gradient backward-active";

    gradPrev.innerHTML = `
      <div class="gradient-math">
        \\(\\frac{\\partial L}{\\partial Z_{n-1}}\\)
      </div>

      <div class="shape">
        d × b
      </div>
    `;

    networkPanel.appendChild(
      gradPrev
    );


    if (
      window.MathJax &&
      typeof MathJax.typesetPromise === "function"
    ) {

      MathJax.typesetPromise([
        gradPrev
      ]);

    }
  }


  // =======================================================
  // STEP 16
  // =======================================================

  if (!moveIntoNetwork) {

    const gradXnRect =
      gradXn.getBoundingClientRect();

    const GAP = 24;


    gradPrev.style.position =
      "absolute";

    gradPrev.style.transform =
      "";


    gradPrev.style.left =
      `${
        gradXnRect.left -
        panelRect.left -
        gradPrev.offsetWidth -
        GAP
      }px`;


    gradPrev.style.top =
      `${
        gradXnRect.top -
        panelRect.top
      }px`;


    separateBackwardChains(
      "ellipsis",
      "grad-zn-prev-active",
      90
    );


    hideForwardArrow(
      "ellipsis",
      "xn"
    );


    setTimeout(() => {

      redrawCurrentBackwardArrows();

    }, 400);


    return;
  }


    // =======================================================
    // STEP 17
    // =======================================================



    // -------------------------------------------------------
    // Create/find the SECOND dL/dZ_(n-1).
    // -------------------------------------------------------

    let upstreamGrad =
    document.getElementById(
        "grad-zn-prev-upstream"
    );

    if (!upstreamGrad) {

    upstreamGrad =
        document.createElement("div");

    upstreamGrad.id =
        "grad-zn-prev-upstream";

    upstreamGrad.className =
        "temporary-gradient-node branch-gradient backward-active";

    upstreamGrad.innerHTML = `
        <div class="gradient-math">
        \\(\\frac{\\partial L}{\\partial Z_{n-1}}\\)
        </div>

        <div class="shape">
        d × b
        </div>
    `;

    networkPanel.appendChild(
        upstreamGrad
    );
    }


    // -------------------------------------------------------
    // Position the SECOND node relative to the OLD one.
    // -------------------------------------------------------

    const positionSecondNode = () => {

  const HORIZONTAL_GAP = 28;

  const zn =
    document.getElementById("zn");

  const gradXn =
    document.getElementById("branch-grad-xn");

  if (!zn || !gradXn) return;

  const znRect =
    zn.getBoundingClientRect();

  const gradXnRect =
    gradXn.getBoundingClientRect();


  // =======================================================
  // OLD dL/dZ_(n-1)
  //
  // Keep it directly LEFT of dL/dX_n.
  // =======================================================

  gradPrev.style.position = "absolute";
  gradPrev.style.transform = "";

  gradPrev.style.left =
    `${
      gradXnRect.left -
      panelRect.left -
      gradPrev.offsetWidth -
      HORIZONTAL_GAP
    }px`;

  gradPrev.style.top =
    `${
      gradXnRect.top -
      panelRect.top
    }px`;


    // =======================================================
    // NEW dL/dZ_(n-1)
    //
    // SAME horizontal position as OLD,
    // but vertically aligned with dL/dZ_n.
    //
    // This creates the short diagonal OLD -> NEW arrow.
    // =======================================================

    const oldRect =
        gradPrev.getBoundingClientRect();

    upstreamGrad.style.position = "absolute";
    upstreamGrad.style.transform = "";

    const UPSTREAM_LEFT_OFFSET = 150;

    upstreamGrad.style.left =
        `${
        oldRect.left -
        panelRect.left -
        UPSTREAM_LEFT_OFFSET
        }px`;

    upstreamGrad.style.top =
        `${
        znRect.top -
        panelRect.top
        }px`;


    // =======================================================
    // MOVE THE GRAY FORWARD NETWORK OUT OF THE WAY
    //
    // Red nodes stay where we just positioned them.
    // =======================================================

    separateBackwardChains(
        "ellipsis",
        "grad-zn-prev-upstream",
        35
    );


    // =======================================================
    // KEEP OBSOLETE FORWARD ARROWS HIDDEN
    // =======================================================

    hideForwardArrow("ellipsis", "xn");
    hideForwardArrow("xn", "mmn");
    hideForwardArrow("mmn", "zn");
    hideForwardArrow("zn", "loss-function");
    hideForwardArrow("loss-function", "loss");


    // =======================================================
    // REDRAW FROM FINAL NODE POSITIONS
    // =======================================================
    requestAnimationFrame(() => {
      requestAnimationFrame(() => {
        redrawCurrentBackwardArrows();
      });
    });
    };



    if (
    window.MathJax &&
    typeof MathJax.typesetPromise === "function"
    ) {

    MathJax
        .typesetPromise([
        upstreamGrad
        ])
        .then(positionSecondNode);

    } else {

    positionSecondNode();

    }
}
function createGradientNode(
  id,
  latex,
  shape,
  left,
  top,
  stop = false
) {
  const node =
    document.createElement("div");
  node.id = id;
  node.className =
    "temporary-gradient-node branch-gradient backward-active";
  node.innerHTML = `
    <div class="gradient-math">
      \\(${latex}\\)
    </div>
    <div class="shape">
      ${shape}
    </div>
    ${
      stop
        ? `<div class="gradient-stop">stops here</div>`
        : ""
    }
  `;
  node.style.left =
    `${left}px`;
  node.style.top =
    `${top}px`;
  networkPanel.appendChild(node);
  return node;
}

/* =========================================================
   LAYER n-1 BRANCH
========================================================= */
function drawNMinusOneBranches() {

  const source =
    document.getElementById(
      "grad-zn-prev-upstream"
    );

  if (!source) return;


  const panelRect =
    networkPanel.getBoundingClientRect();

  const sourceRect =
    source.getBoundingClientRect();


  // =======================================================
  // CREATE dL/dW_(n-1)
  // =======================================================

  let gradW =
    document.getElementById(
      "grad-wn1-active"
    );

  if (!gradW) {

    gradW =
      createGradientNode(
        "grad-wn1-active",
        "\\frac{\\partial L}{\\partial W_{n-1}}",
        "d × d",
        0,
        0,
        true
      );
  }


  // =======================================================
  // CREATE dL/dX_(n-1)
  // =======================================================

  let gradX =
    document.getElementById(
      "grad-xn1-active"
    );

  if (!gradX) {

    gradX =
      createGradientNode(
        "grad-xn1-active",
        "\\frac{\\partial L}{\\partial X_{n-1}}",
        "d × b",
        0,
        0
      );
  }


  // =======================================================
  // POSITION THE TWO BRANCH NODES
  //
  //                dL/dW_(n-1)
  //                     ↖
  //              dL/dZ_(n-1)
  //                     ↙
  //                dL/dX_(n-1)
  //
  // Same pattern as the layer-n branch.
  // =======================================================

  const positionBranches = () => {

    const updatedSourceRect =
      source.getBoundingClientRect();

    const sourceLeft =
      updatedSourceRect.left -
      panelRect.left;

    const sourceCenterY =
      updatedSourceRect.top +
      updatedSourceRect.height / 2 -
      panelRect.top;


    // Put both branch nodes to the LEFT
    // of dL/dZ_(n-1).
    const branchLeft =
      sourceLeft - 145;


    gradW.style.position =
      "absolute";

    gradX.style.position =
      "absolute";


    gradW.style.transition =
      "none";

    gradX.style.transition =
      "none";


    gradW.style.transform =
      "";

    gradX.style.transform =
      "";


    // Same x-coordinate for both branches.
    gradW.style.left =
      `${branchLeft}px`;

    gradX.style.left =
      `${branchLeft}px`;


    // Symmetric vertical branch.
    gradW.style.top =
      `${sourceCenterY - 112}px`;

    gradX.style.top =
      `${sourceCenterY + 18}px`;


    // Commit the new geometry before compacting.
    void networkPanel.offsetWidth;


    // =====================================================
    // COMPACT THE RED CHAIN
    //
    // Smaller nodes, but preserve proportionally larger
    // spacing between them.
    //
    // This is the layout from the working Step 18.
    // =====================================================

    compactBackwardChain(
      0.72,
      0.82,
      150
    );


    // =====================================================
    // KEEP OLD FORWARD ARROWS HIDDEN
    // =====================================================

    hideForwardArrow(
      "ellipsis",
      "xn"
    );

    hideForwardArrow(
      "xn",
      "mmn"
    );

    hideForwardArrow(
      "mmn",
      "zn"
    );

    hideForwardArrow(
      "zn",
      "loss-function"
    );

    hideForwardArrow(
      "loss-function",
      "loss"
    );


    // =====================================================
    // REDRAW ALL RED ARROWS FROM THE FINAL POSITIONS
    // =====================================================

    requestAnimationFrame(() => {

      requestAnimationFrame(() => {

        redrawCurrentBackwardArrows();

      });

    });
  };


  // =======================================================
  // WAIT FOR MATHJAX BEFORE MEASURING THE NEW NODES
  // =======================================================

  if (
    window.MathJax &&
    typeof MathJax.typesetPromise === "function"
  ) {

    MathJax
      .typesetPromise([
        gradW,
        gradX
      ])
      .then(positionBranches);

  } else {

    positionBranches();

  }
}
/* =========================================================
   LAYER n-1 BRANCH
========================================================= */
function drawNMinusTwoGradient(moveIntoNetwork = false) {

  const gradX =
    document.getElementById(
      "grad-xn1-active"
    );

  if (!gradX) return;

  const panelRect =
    networkPanel.getBoundingClientRect();


  // =======================================================
  // CREATE / FIND FIRST dL/dZ_(n-2)
  // =======================================================

  let gradZ =
    document.getElementById(
      "grad-zn2-active"
    );

  if (!gradZ) {

    gradZ =
      createGradientNode(
        "grad-zn2-active",
        "\\frac{\\partial L}{\\partial Z_{n-2}}",
        "d × b",
        0,
        0
      );
  }


  const positionNodes = () => {

    const gradXRect =
      gradX.getBoundingClientRect();


    // =====================================================
    // COMMON COMPACT RED-NODE GEOMETRY
    // =====================================================

    const NODE_SCALE = 0.72;
    const GAP = 34;


    // =====================================================
    // FIRST dL/dZ_(n-2)
    //
    // Keep exactly what was working in Step 19:
    //
    // dL/dZ_(n-2)  <--  dL/dX_(n-1)
    // =====================================================

    gradZ.style.position =
      "absolute";

    gradZ.style.transition =
      "none";

    gradZ.style.transformOrigin =
      "center center";

    gradZ.style.transform =
      `scale(${NODE_SCALE})`;


    void gradZ.offsetWidth;


    const scaledGradZRect =
      gradZ.getBoundingClientRect();


    // -----------------------------------------------------
    // Horizontal position
    // -----------------------------------------------------

    const desiredVisualLeft =
      gradXRect.left -
      GAP -
      scaledGradZRect.width;

    const scaleLeftInset =
      (
        gradZ.offsetWidth -
        scaledGradZRect.width
      ) / 2;

    gradZ.style.left =
      `${
        desiredVisualLeft -
        panelRect.left -
        scaleLeftInset
      }px`;


    // -----------------------------------------------------
    // Vertical position
    // -----------------------------------------------------

    const desiredCenterY =
      gradXRect.top +
      gradXRect.height / 2;

    const desiredVisualTop =
      desiredCenterY -
      scaledGradZRect.height / 2;

    const scaleTopInset =
      (
        gradZ.offsetHeight -
        scaledGradZRect.height
      ) / 2;

    gradZ.style.top =
      `${
        desiredVisualTop -
        panelRect.top -
        scaleTopInset
      }px`;


    void networkPanel.offsetWidth;


    // =====================================================
    // STEP 19
    //
    // Stop after first node.
    // =====================================================

    if (!moveIntoNetwork) {

      requestAnimationFrame(() => {

        requestAnimationFrame(() => {

          const oldArrow =
            document.getElementById(
              "back-xn1-zn2"
            );

          if (oldArrow) {
            oldArrow.remove();
          }


          drawBackwardArrow(
            "grad-xn1-active",
            "grad-zn2-active",
            "back-xn1-zn2"
          );

        });

      });

      return;
    }


    // =====================================================
    // STEP 20
    //
    // Create SECOND dL/dZ_(n-2)
    //
    // This mirrors what Step 17 did:
    //
    // SECOND Z(n-2) <-- FIRST Z(n-2) <-- X(n-1)
    //
    // The second copy sits in the main horizontal chain.
    // =====================================================

    let upstreamGrad =
      document.getElementById(
        "grad-zn2-upstream"
      );

    if (!upstreamGrad) {

      upstreamGrad =
        createGradientNode(
          "grad-zn2-upstream",
          "\\frac{\\partial L}{\\partial Z_{n-2}}",
          "d × b",
          0,
          0
        );
    }


    const positionUpstream = () => {

      // ===================================================
      // SCALE SECOND NODE EXACTLY LIKE FIRST NODE
      // ===================================================

      upstreamGrad.style.position =
        "absolute";

      upstreamGrad.style.transition =
        "none";

      upstreamGrad.style.transformOrigin =
        "center center";

      upstreamGrad.style.transform =
        `scale(${NODE_SCALE})`;


      void upstreamGrad.offsetWidth;


      const firstRect =
        gradZ.getBoundingClientRect();

      const upstreamRect =
        upstreamGrad.getBoundingClientRect();


      // ===================================================
      // HORIZONTAL POSITION
      //
      // Put second node GAP pixels left of first node.
      // This gives us the same proportional spacing.
      // ===================================================

      const desiredUpstreamVisualLeft =
        firstRect.left -
        GAP -
        upstreamRect.width;

      const upstreamScaleLeftInset =
        (
          upstreamGrad.offsetWidth -
          upstreamRect.width
        ) / 2;

      upstreamGrad.style.left =
        `${
          desiredUpstreamVisualLeft -
          panelRect.left -
          upstreamScaleLeftInset
        }px`;


      // ===================================================
      // VERTICAL POSITION
      //
      // Align with the MAIN horizontal red chain.
      //
      // grad-zn-prev-upstream is already sitting exactly
      // on that chain, so use its visual center.
      // ===================================================

      const reference =
        document.getElementById(
          "grad-zn-prev-upstream"
        );

      if (!reference) return;


      const referenceRect =
        reference.getBoundingClientRect();


      const chainCenterY =
        referenceRect.top +
        referenceRect.height / 2;


      const desiredUpstreamVisualTop =
        chainCenterY -
        upstreamRect.height / 2;


      const upstreamScaleTopInset =
        (
          upstreamGrad.offsetHeight -
          upstreamRect.height
        ) / 2;


      upstreamGrad.style.top =
        `${
          desiredUpstreamVisualTop -
          panelRect.top -
          upstreamScaleTopInset
        }px`;


      // Commit FINAL geometry.
void networkPanel.offsetWidth;


// ===================================================
// NOW THE SECOND NODE IS ACTUALLY POSITIONED.
//
// Draw the complete Step-20 structure:
//
// X(n-1) -> first Z(n-2) -> second Z(n-2) -> ...
// ===================================================

requestAnimationFrame(() => {

  requestAnimationFrame(() => {

    // Remove stale versions of these arrows.
    [
      "back-xn1-zn2",
      "back-zn2-active-upstream",
      "back-zn2-repeat"
    ].forEach(id => {

      const arrow =
        document.getElementById(id);

      if (arrow) {
        arrow.remove();
      }

    });


    // X(n-1) -> first Z(n-2)
    drawBackwardArrow(
      "grad-xn1-active",
      "grad-zn2-active",
      "back-xn1-zn2"
    );


    // first Z(n-2) -> second Z(n-2)
    drawBackwardArrow(
      "grad-zn2-active",
      "grad-zn2-upstream",
      "back-zn2-active-upstream"
    );


    // IMPORTANT:
    // Only NOW create the ellipsis.
    //
    // At this point grad-zn2-upstream has finished
    // MathJax AND has its final position.
    drawBackwardRepeat();

  });

});
    };


    // =====================================================
    // WAIT FOR MATHJAX BEFORE POSITIONING SECOND NODE
    // =====================================================

    if (
      window.MathJax &&
      typeof MathJax.typesetPromise === "function"
    ) {

      MathJax
        .typesetPromise([
          upstreamGrad
        ])
        .then(positionUpstream);

    } else {

      positionUpstream();

    }

  };


  // =======================================================
  // WAIT FOR FIRST NODE'S MATH BEFORE POSITIONING
  // =======================================================

  if (
    window.MathJax &&
    typeof MathJax.typesetPromise === "function"
  ) {

    MathJax
      .typesetPromise([
        gradZ
      ])
      .then(positionNodes);

  } else {

    positionNodes();

  }
}

/* =========================================================
   STEP 20 — REPEATING BACKWARD ELLIPSIS

   dL/dZ_(n-2)  ->  ...
========================================================= */

function drawBackwardRepeat() {

  const source =
    document.getElementById(
      "grad-zn2-upstream"
    );

  if (!source) return;


  const panelRect =
    networkPanel.getBoundingClientRect();

  const sourceRect =
    source.getBoundingClientRect();


  // =======================================================
  // CREATE / FIND RED BACKWARD ELLIPSIS
  // =======================================================

  let repeat =
    document.getElementById(
      "backward-repeat"
    );

  if (!repeat) {

    repeat =
      document.createElement("div");

    repeat.id =
      "backward-repeat";

    repeat.className =
      "backward-repeat backward-repeat-wiggle";

    repeat.innerHTML = `
      <span class="backward-repeat-dot">·</span>
      <span class="backward-repeat-dot">·</span>
      <span class="backward-repeat-dot">·</span>
    `;

    networkPanel.appendChild(repeat);
  }


  // =======================================================
  // POSITION IT DIRECTLY LEFT OF dL/dZ_(n-2)
  // =======================================================

  const GAP = 40;

  repeat.style.position =
    "absolute";

  repeat.style.left =
    `${
      sourceRect.left -
      panelRect.left -
      repeat.offsetWidth -
      GAP
    }px`;

  repeat.style.top =
    `${
      sourceRect.top +
      sourceRect.height / 2 -
      panelRect.top -
      repeat.offsetHeight / 2
    }px`;


  // =======================================================
  // WIGGLE
  // =======================================================

  repeat.classList.add(
    "backward-repeat-wiggle"
  );


  void networkPanel.offsetWidth;


  // =======================================================
  // DRAW:
  //
  //     ...  <--  dL/dZ_(n-2)
  // =======================================================

  requestAnimationFrame(() => {

    drawBackwardArrow(
      "grad-zn2-upstream",
      "backward-repeat",
      "back-zn2-repeat"
    );

  });
}
/* =========================================================
   dL/dX_(n-1) -> dL/dZ_(n-2)
========================================================= */
/* =========================================================
   REPEATING BACKWARD ELLIPSIS
========================================================= */
function drawBackwardArrow(
  fromId,
  toId,
  arrowId
) {
  const from =
    document.getElementById(fromId);

  const to =
    document.getElementById(toId);

  if (!from || !to) return;


  const panelRect =
    networkPanel.getBoundingClientRect();

  const fromRect =
    from.getBoundingClientRect();

  const toRect =
    to.getBoundingClientRect();


  // =======================================================
  // CENTERS
  // =======================================================

  const fromCX =
    fromRect.left +
    fromRect.width / 2;

  const fromCY =
    fromRect.top +
    fromRect.height / 2;

  const toCX =
    toRect.left +
    toRect.width / 2;

  const toCY =
    toRect.top +
    toRect.height / 2;


  const dx =
    toCX - fromCX;

  const dy =
    toCY - fromCY;


  // =======================================================
  // INTERSECT CENTER-TO-CENTER LINE WITH SOURCE RECTANGLE
  // =======================================================

  const fromHalfW =
    fromRect.width / 2;

  const fromHalfH =
    fromRect.height / 2;

  const fromFactor =
    1 / Math.max(
      Math.abs(dx) / fromHalfW,
      Math.abs(dy) / fromHalfH
    );


  const startX =
    fromCX +
    dx * fromFactor;

  const startY =
    fromCY +
    dy * fromFactor;


  // =======================================================
  // INTERSECT WITH DESTINATION RECTANGLE
  // =======================================================

  const toHalfW =
    toRect.width / 2;

  const toHalfH =
    toRect.height / 2;

  const toFactor =
    1 / Math.max(
      Math.abs(dx) / toHalfW,
      Math.abs(dy) / toHalfH
    );


  const endX =
    toCX -
    dx * toFactor;

  const endY =
    toCY -
    dy * toFactor;


  // =======================================================
  // CREATE LINE
  // =======================================================

  const line =
    document.createElementNS(
      "http://www.w3.org/2000/svg",
      "line"
    );

  line.setAttribute(
    "id",
    arrowId
  );

  line.setAttribute(
    "x1",
    startX - panelRect.left
  );

  line.setAttribute(
    "y1",
    startY - panelRect.top
  );

  line.setAttribute(
    "x2",
    endX - panelRect.left
  );

  line.setAttribute(
    "y2",
    endY - panelRect.top
  );

  line.setAttribute(
    "class",
    "backward-arrow"
  );

  line.setAttribute(
    "marker-end",
    "url(#backward-arrowhead)"
  );


  // IMPORTANT:
  // Explicitly set the line appearance.
  // This prevents the transformed/redrawn arrows
  // from inheriting a bad stroke state.

  line.setAttribute(
    "stroke",
    "#d84b4b"
  );

  line.setAttribute(
    "stroke-width",
    currentStep >= 18 ? `${2 * 0.82}` : "2"
  );

  line.setAttribute(
    "fill",
    "none"
  );


  arrowSvg.appendChild(line);
}
/* =========================================================
   REACH dL/dZ1
========================================================= */
/* =========================================================
   STEP 21 — REACH dL/dZ1

   dL/dZ1  <--  ...  <--  dL/dZ_(n-2)
========================================================= */

function hideLateForwardChain() {
  const ids = [
    "x1",
    "w1",
    "mm1",
    "z1",
    "sigmoid1",
    "x2",
    "ellipsis"
  ];

  ids.forEach((id) => {
    const node = document.getElementById(id);

    if (node) {
      node.style.visibility = "hidden";
    }
  });

  const layer1WeightArrow = document.querySelector(
    '.layer[data-layer="1"] .weight-arrow'
  );

  if (layer1WeightArrow) {
    layer1WeightArrow.style.visibility = "hidden";
  }

  // Hide the gray forward arrows immediately too.
  document
    .querySelectorAll(".network-arrow")
    .forEach((arrow) => {
      arrow.style.opacity = "0";
    });
}
function drawZ1Gradient() {

  const repeat =
    document.getElementById(
      "backward-repeat"
    );

  if (!repeat) return;


  const panelRect =
    networkPanel.getBoundingClientRect();

  const repeatRect =
    repeat.getBoundingClientRect();


  // =======================================================
  // CREATE / FIND dL/dZ1
  // =======================================================

  let gradZ1 =
    document.getElementById(
      "grad-z1-active"
    );

  if (!gradZ1) {

    gradZ1 =
      createGradientNode(
        "grad-z1-active",
        "\\frac{\\partial L}{\\partial Z_1}",
        "d × b",
        0,
        0
      );
  }


  const positionNode = () => {

    const updatedRepeatRect =
      repeat.getBoundingClientRect();


    // Match compact red-node size.
    gradZ1.style.position =
      "absolute";

    gradZ1.style.transition =
      "none";

    gradZ1.style.transformOrigin =
      "center center";

    gradZ1.style.transform =
      "scale(0.72)";


    void gradZ1.offsetWidth;


    const gradRect =
      gradZ1.getBoundingClientRect();

    const GAP = 40;


    // =====================================================
    // PUT dL/dZ1 LEFT OF ELLIPSIS
    // =====================================================

    const desiredVisualLeft =
      updatedRepeatRect.left -
      GAP -
      gradRect.width;

    const leftInset =
      (
        gradZ1.offsetWidth -
        gradRect.width
      ) / 2;


    gradZ1.style.left =
      `${
        desiredVisualLeft -
        panelRect.left -
        leftInset
      }px`;


    // Vertically center it with the ellipsis.
    const centerY =
      updatedRepeatRect.top +
      updatedRepeatRect.height / 2;

    const desiredVisualTop =
      centerY -
      gradRect.height / 2;

    const topInset =
      (
        gradZ1.offsetHeight -
        gradRect.height
      ) / 2;


    gradZ1.style.top =
      `${
        desiredVisualTop -
        panelRect.top -
        topInset
      }px`;


    void networkPanel.offsetWidth;


    // =====================================================
    // DRAW:
    //
    // dL/dZ1  <--  ...
    // =====================================================

    requestAnimationFrame(() => {

      drawBackwardArrow(
        "backward-repeat",
        "grad-z1-active",
        "back-repeat-z1"
      );

    });
  };


  if (
    window.MathJax &&
    typeof MathJax.typesetPromise === "function"
  ) {

    MathJax
      .typesetPromise([gradZ1])
      .then(positionNode);

  } else {

    positionNode();

  }
}
/* =========================================================
   FINAL LAYER-1 BRANCH
========================================================= */
/* =========================================================
   STEP 22 — FIRST-LAYER BRANCH

             dL/dW1
                ↖
              dL/dZ1
                ↙
             dL/dX1
========================================================= */

function drawFirstLayerBranches() {

  const source =
    document.getElementById(
      "grad-z1-active"
    );

  if (!source) return;


  const panelRect =
    networkPanel.getBoundingClientRect();

  const sourceRect =
    source.getBoundingClientRect();


  // =======================================================
  // CREATE / FIND dL/dW1
  // =======================================================

  let gradW1 =
    document.getElementById(
      "grad-w1-active"
    );

  if (!gradW1) {

    gradW1 =
      createGradientNode(
        "grad-w1-active",
        "\\frac{\\partial L}{\\partial W_1}",
        "d × d",
        0,
        0,
        true
      );
  }


  // =======================================================
  // CREATE / FIND dL/dX1
  // =======================================================

  let gradX1 =
    document.getElementById(
      "grad-x1-active"
    );

  if (!gradX1) {

    gradX1 =
      createGradientNode(
        "grad-x1-active",
        "\\frac{\\partial L}{\\partial X_1}",
        "d × b",
        0,
        0,
        true
      );
  }


  const positionBranches = () => {

    const updatedSourceRect =
      source.getBoundingClientRect();


    const sourceLeft =
      updatedSourceRect.left -
      panelRect.left;

    const sourceCenterY =
      updatedSourceRect.top +
      updatedSourceRect.height / 2 -
      panelRect.top;


    // Same branch geometry as the previous layers.
    const branchLeft =
      sourceLeft - 145;


    [gradW1, gradX1].forEach(node => {

      node.style.position =
        "absolute";

      node.style.transition =
        "none";

      node.style.transformOrigin =
        "center center";

      node.style.transform =
        "scale(0.72)";
    });


    gradW1.style.left =
      `${branchLeft}px`;

    gradX1.style.left =
      `${branchLeft}px`;


    gradW1.style.top =
      `${sourceCenterY - 112}px`;

    gradX1.style.top =
      `${sourceCenterY + 18}px`;


    void networkPanel.offsetWidth;


    // =====================================================
    // DRAW THE TWO FINAL BRANCH ARROWS
    // =====================================================

    requestAnimationFrame(() => {

      drawBranchArrow(
        "grad-z1-active",
        "grad-w1-active"
      );

      drawBranchArrow(
        "grad-z1-active",
        "grad-x1-active"
      );

    });
  };


  if (
    window.MathJax &&
    typeof MathJax.typesetPromise === "function"
  ) {

    MathJax
      .typesetPromise([
        gradW1,
        gradX1
      ])
      .then(positionBranches);

  } else {

    positionBranches();

  }
}
window.addEventListener(
  "load",
  drawNetworkArrows
);
window.addEventListener("resize", () => {
  drawNetworkArrows();
  highlightElements(steps[currentStep]);
});
function renderStep() {
  const step = steps[currentStep];
  // -------------------------------------------------------
  // RESET / UPDATE NODE LABELS
  // -------------------------------------------------------
  setBackwardLabels(step);
  // -------------------------------------------------------
  // UPDATE TEXT
  // -------------------------------------------------------
  networkStatus.innerHTML =
    step.networkStatus || "";
  titleElement.textContent =
    step.title;
  descriptionElement.textContent =
    step.description;
  equationElement.innerHTML =
    step.equation;
  stepNumber.textContent =
    currentStep;
  stepLabel.textContent =
    `Step ${currentStep} of ${steps.length - 1}`;
  // -------------------------------------------------------
  // PHASE LABEL
  // -------------------------------------------------------
  if (step.phase === "forward") {
    phaseLabel.textContent = "Forward Pass";
  }
  else if (step.phase === "backward") {
    phaseLabel.textContent = "Backward Pass";
  }
  else if (step.phase === "complete") {
    phaseLabel.textContent = "Complete";
  }
  else {
    phaseLabel.textContent = "Ready";
  }
  // -------------------------------------------------------
  // VISUAL STATE
  // -------------------------------------------------------
  highlightElements(step);
  // -------------------------------------------------------
  // BUTTONS
  // -------------------------------------------------------
  backButton.disabled =
    currentStep === 0;
  if (currentStep === steps.length - 1) {
    nextButton.disabled = true;
    nextButton.textContent = "Complete";
  }
  else {
    nextButton.disabled = false;
    if (currentStep === 0) {
      nextButton.textContent =
        "Start Forward Pass →";
    }
    else if (currentStep === 11) {
      nextButton.textContent =
        "Start Backward Pass ←";
    }
    else {
      nextButton.textContent =
        "Next →";
    }
  }
  // -------------------------------------------------------
  // TYPESET ALL DYNAMIC MATH
  // -------------------------------------------------------
  if (
    window.MathJax &&
    typeof MathJax.typesetPromise === "function"
  ) {
    MathJax.typesetPromise([
      networkStatus,
      equationElement,
      document.getElementById("network")
    ]);
  }
}
nextButton.addEventListener("click", () => {
  if (currentStep < steps.length - 1) {

    // Prevent the gray forward chain from flashing
    // during the transition from Step 19 -> Step 20.
    if (currentStep === 19) {
      hideLateForwardChain();
    }

    currentStep++;
    renderStep();
  }
});
backButton.addEventListener("click", () => {
  if (currentStep > 0) {
    // If we're leaving the special Step 23 summary,
    // restore the normal network first.
    if (currentStep === 23) {
      restoreNormalNetwork();
    }

    currentStep--;
    renderStep();
  }
});
resetButton.addEventListener("click", () => {
  currentStep = 0;
  renderStep();
});
renderStep();
/* Complexity explorer: owns only .complexity-panel; never calls animation helpers. */
(() => {
  const root = document.querySelector('.complexity-panel');
  if (!root) return;
  const find = selector => root.querySelector(selector);
  const math = tex => `\\(${tex}\\)`;
  const grad = name => `\\frac{\\partial L}{\\partial ${name}}`;
  const layers = ['1', 'i', 'n'];
  let mode = 'time';
  let selectedCase = 1;
  let position = 0;
  let revision = 0;
  let mathQueue = Promise.resolve();
  const titles = ['Inference Only', 'Forward Pass — Save for Backpropagation',
    'Full Backward Pass', 'Gradient for W₁ Only'];
  const spaceResults = ['bd', 'nbd', 'nbd+nd^2', 'nbd+d^2'];
  const assumptions = `Here, ${math('n')} is the number of layers, ${math('b')} the batch size,
    and ${math('d')} the layer width. We count ordinary dense matrix multiplication and
    constant work per activation entry. The final function ${math('f')} is assumed not to
    dominate these costs. Ellipses stand for repeated layers; the middle layer ${math('i')}
    is representative, not an extra layer.`;

  let connections = [];
  const key = (phase, name, layer) => `${phase}-${name}-${layer}`;
  function computation(phase, layer, operation) {
    const f = name => key('f', name, layer);
    const b = name => key('b', name, layer);
    if (operation === 'loss') return {id: 'b-f', inputs: ['b-loss'], output: key('b', 'z', 'n')};
    if (phase === 'forward') return operation === 'mm'
      ? {id: f('mm'), inputs: [f('x'), f('w')], output: f('z')}
      : {id: f('activation'), inputs: [f('z')], output: f('out')};
    if (operation === 'weight') return {id: b('weight'), inputs: [b('z'), b('xt')], output: b('w')};
    if (operation === 'input') return {id: b('input'), inputs: [b('z'), b('wt')], output: b('x')};
    return {id: b('activation'), inputs: [b('x'), b('prime')], output: b('previous')};
  }
  function timeline() {
    const events = [{text: selectedCase >= 3
      ? 'The forward pass is already complete. Begin at L on the right and trace backpropagation leftward. The forward chain and saved values remain visible as context.'
      : 'Overview: follow the forward chain. Next highlights operands and their operation, then its result.'}];
    const add = (phase, layer, operation, text) => {
      const flow = computation(phase, layer, operation);
      events.push({phase, layer, operation, ...flow, stage: 'consume', text});
      const outputName = operation === 'loss' ? '∂L/∂Zₙ' : phase === 'forward'
        ? operation === 'mm' ? `Z${layer}` : layer === 'n' ? 'L' : layer === '1' ? 'X₂' : 'Xᵢ₊₁'
        : operation === 'weight' ? `∂L/∂W${layer}` : operation === 'input' ? `∂L/∂X${layer}` : layer === 'n' ? '∂L/∂Zₙ₋₁' : '∂L/∂Zᵢ₋₁';
      events.push({phase, layer, operation, ...flow, stage: 'result', text: `Result: ${outputName} is now active. The green operation produced this tensor. Next continues along the chain.`});
    };
    if (selectedCase <= 2) for (const layer of layers) {
      add('forward', layer, 'mm', `Layer ${layer}: W and X pulse gray while the green MM computes Z. There are db output entries, each a length-d dot product: O(bd²).`);
      add('forward', layer, 'activation', layer === 'n'
        ? 'The final function f consumes Zₙ and produces the scalar loss L.'
        : `Layer ${layer}: the green activation consumes Z and produces the next X. Constant work on db entries costs O(bd).`);
    }
    if (selectedCase >= 3) add('backward', 'n', 'loss',
      'Start at L on the right. Backpropagate through the final function f to produce the upstream gradient ∂L/∂Zₙ.');
    if (selectedCase >= 3) for (const layer of [...layers].reverse()) {
      if (selectedCase === 3 || layer === '1') add('backward', layer, 'weight',
        `Layer ${layer}: the upstream Z-gradient and Xᵀ pulse gray. Green MM computes the weight gradient: d² length-b dot products, O(bd²). This branch stops here.`);
      if (selectedCase === 3 || layer !== '1') add('backward', layer, 'input',
        `Layer ${layer}: Wᵀ and the upstream Z-gradient pulse gray. Green MM computes the input gradient: db length-d dot products, O(bd²).`);
      if (layer !== '1') add('backward', layer, 'activation',
        `Continue from layer ${layer}: the input gradient and σ′(Z) pulse gray. The green elementwise operation produces the previous Z-gradient in O(bd).`);
    }
    return events;
  }
  function stateClass(id, event, isOperation = false) {
    if (!position) return '';
    if (isOperation && id === event.id) return 'complexity-operation-active complexity-current';
    if (event.stage === 'consume' && event.inputs.includes(id)) return 'complexity-operand-active';
    if (event.stage === 'result' && id === event.output) return 'complexity-result-active complexity-current';
    return '';
  }
  function tensor(id, label, shape, note, event, skipped = false) {
    return `<div class="complexity-tensor-slot ${skipped ? 'complexity-skipped' : ''}">
      <div class="complexity-node ${stateClass(id, event)} ${note.startsWith('Released') ? 'complexity-released' : ''}" data-complexity-node="${id}">
        <div>${math(label)}</div><small>${math(shape)}</small>
      </div>${note ? `<span class="complexity-storage">${note}</span>` : ''}</div>`;
  }
  function operation(id, symbol, equation, dimensions, cost, event, attachment = '', skipped = false) {
    return `<div class="complexity-operation-slot ${skipped ? 'complexity-skipped' : ''}">
      ${attachment}<div class="complexity-operation ${stateClass(id, event, true)}" data-complexity-node="${id}" title="${id}">${symbol}</div>
      <div class="complexity-operation-note">${math(equation)}<small>${math(dimensions)}</small>
      ${mode === 'time' ? `<strong>${math(cost)}</strong>` : ''}</div></div>`;
  }
  function connect(from, to, skipped = false) { connections.push({from, to, skipped}); }
  function storage(layer, event) {
    if (mode !== 'space') return '';
    if (!position) return selectedCase === 1 ? 'Reusable: O(bd)' : 'Saved cache: O(nbd) total';
    if (selectedCase === 1) {
      const relative = layers.indexOf(layer) - layers.indexOf(event.layer);
      return relative < 0 ? 'Released / reused' : relative === 0 ? 'Working: O(bd)' : 'Not yet computed';
    }
    if (event.phase === 'backward') return 'Saved for backward';
    return layers.indexOf(layer) <= layers.indexOf(event.layer) ? 'Saved for backward' : 'Not yet computed';
  }
  function workingGradient(layer, event, kind = 'z') {
    if (mode !== 'space') return '';
    if (!position) return 'Not yet computed';
    const relative = layers.indexOf(layer) - layers.indexOf(event.layer);
    if (relative > 0) return 'Released / reused';
    if (relative < 0) return 'Not yet computed';
    if (event.operation === 'loss') return kind === 'z' && event.stage === 'result' ? 'Working: O(bd)' : 'Not yet computed';
    if (kind === 'previous') return event.operation === 'activation' && event.stage === 'result' ? 'Reuses Z buffer: O(bd)' : 'Not yet computed';
    if (event.operation === 'activation' && event.stage === 'result') return 'Released / reused';
    if (kind === 'x' && (event.operation === 'weight' || (event.operation === 'input' && event.stage === 'consume'))) return 'Not yet computed';
    return 'Working: O(bd)';
  }
  function weightStorage(layer, event) {
    if (mode !== 'space') return 'Stops here';
    const finished = position && (layers.indexOf(layer) > layers.indexOf(event.layer) ||
      (layer === event.layer && (event.operation === 'input' || event.operation === 'activation' ||
        (event.operation === 'weight' && event.stage === 'result'))));
    return finished ? 'Retained: d² entries' : 'Not yet computed';
  }
  function storageDescription(event) {
    if (!position) return selectedCase >= 3 ? ' The O(nbd) forward cache is already saved. Working gradients and requested weight gradients will be created during backpropagation.' : '';
    if (selectedCase <= 2) return selectedCase === 1 ? ' Reuse storage after its current value is consumed.' : ' Retain forward values for backpropagation.';
    const cache = 'The saved forward cache remains available. ';
    const result = event.stage === 'result';
    if (event.operation === 'loss') return cache + (result ? 'The first O(bd) Z-gradient buffer is now live.' : 'Begin with the scalar loss; the first working gradient has not yet been produced.');
    if (event.operation === 'weight') return cache + (result ? 'Retain this d²-entry weight gradient; its branch ends here.' : 'Consume the working Z-gradient and saved input. The weight-gradient result has not yet been allocated.');
    if (event.operation === 'input') return cache + (result ? 'The O(bd) input-gradient buffer is live and continues toward the preceding activation.' : 'Consume the working Z-gradient and model weights to form the input gradient.') +
      (selectedCase === 4 ? ' This layer’s weight-gradient branch is skipped, so it allocates no d²-entry result.' : ' Previously computed weight gradients remain retained.');
    return cache + (result ? 'Reuse the working Z-gradient buffer for the preceding layer. The consumed input gradient can be released/reused.' : 'Consume the working input gradient and activation derivative; retained weight gradients stay stored.');
  }
  function ellipsis(id) {
    return `<span class="complexity-ellipsis" data-complexity-node="${id}" aria-label="Repeat through intermediate layers">⋯</span>`;
  }
  function forwardChain(event) {
    const parts = [];
    layers.forEach((layer, index) => {
      const f = name => key('f', name, layer);
      const next = layer === '1' ? '2' : 'i+1';
      if (index) {
        const repeat = `f-repeat-${layer}`;
        parts.push(ellipsis(repeat));
        connect(key('f', 'out', layers[index - 1]), repeat); connect(repeat, f('x'));
      }
      const status = storage(layer, event);
      parts.push(tensor(f('x'), `X_{${layer}}`, 'd\\times b', status, event));
      const weight = `<div class="complexity-vertical-operand">${tensor(f('w'), `W_{${layer}}`, 'd\\times d', mode === 'space' ? 'Model weights excluded' : '', event)}</div>`;
      parts.push(operation(f('mm'), 'MM', `Z_{${layer}}=W_{${layer}}X_{${layer}}`, '(d\\times d)(d\\times b)', 'O(bd^2)', event, weight));
      parts.push(tensor(f('z'), `Z_{${layer}}`, 'd\\times b', status, event));
      parts.push(operation(f('activation'), layer === 'n' ? 'f' : 'σ', layer === 'n' ? 'L=f(Z_n)' : `X_{${next}}=\\sigma(Z_{${layer}})`, layer === 'n' ? 'd\\times b\\to\\text{scalar}' : 'd\\times b\\to d\\times b', layer === 'n' ? '\\text{non-dominating}' : 'O(bd)', event));
      parts.push(tensor(f('out'), layer === 'n' ? 'L' : `X_{${next}}`, layer === 'n' ? '\\text{scalar}' : 'd\\times b', layer === 'n' ? '' : status, event));
      connect(f('x'), f('mm')); connect(f('w'), f('mm')); connect(f('mm'), f('z'));
      connect(f('z'), f('activation')); connect(f('activation'), f('out'));
    });
    return parts.join('');
  }
  function backwardChain(event) {
    const parts = [tensor('b-loss', 'L', '\\text{scalar}', '', event), operation('b-f', 'f′', grad('Z_n'), '\\text{scalar}\\to d\\times b', '\\text{non-dominating}', event)];
    connect('b-loss', 'b-f'); connect('b-f', key('b', 'z', 'n'));
    [...layers].reverse().forEach((layer, index) => {
      const b = name => key('b', name, layer);
      const previous = layer === 'n' ? 'n-1' : 'i-1';
      const skipW = selectedCase === 4 && layer !== '1';
      const skipX = selectedCase === 4 && layer === '1';
      const status = workingGradient(layer, event);
      const z = grad(`Z_{${layer}}`), x = grad(`X_{${layer}}`), w = grad(`W_{${layer}}`);
      if (index) {
        const last = [...layers].reverse()[index - 1];
        const repeat = `b-repeat-${layer}`;
        parts.push(ellipsis(repeat)); connect(key('b', 'previous', last), repeat); connect(repeat, b('z'));
      }
      parts.push(tensor(b('z'), z, 'd\\times b', status, event));
      const savedX = `<div class="complexity-vertical-operand">${tensor(b('xt'), `X_{${layer}}^T`, 'b\\times d', 'Saved forward input', event, skipW)}</div>`;
      const weightBranch = `<div class="complexity-weight-branch">
        ${operation(b('weight'), 'MM', `${w}=${z}X_{${layer}}^T`, '(d\\times b)(b\\times d)', 'O(bd^2)', event, savedX, skipW)}
        ${tensor(b('w'), w, 'd\\times d', skipW ? 'Not computed' : weightStorage(layer, event), event, skipW)}</div>`;
      const savedW = `<div class="complexity-vertical-operand">${tensor(b('wt'), `W_{${layer}}^T`, 'd\\times d', 'Model weights', event, skipX)}</div>`;
      // This wrapper only anchors the offshoot; it has no box, background, or layer label.
      parts.push(`<div class="complexity-branch-anchor">${weightBranch}${operation(b('input'), 'MM', `${x}=W_{${layer}}^T${z}`, '(d\\times d)(d\\times b)', 'O(bd^2)', event, savedW, skipX)}</div>`);
      parts.push(tensor(b('x'), x, 'd\\times b', skipX ? 'Not needed' : workingGradient(layer, event, 'x'), event, skipX));
      connect(b('z'), b('weight'), skipW); connect(b('xt'), b('weight'), skipW); connect(b('weight'), b('w'), skipW);
      connect(b('z'), b('input'), skipX); connect(b('wt'), b('input'), skipX); connect(b('input'), b('x'), skipX);
      if (layer !== '1') {
        const savedPrime = `<div class="complexity-vertical-operand">${tensor(b('prime'), `\\sigma'(Z_{${previous}})`, 'd\\times b', 'Activation derivative', event)}</div>`;
        parts.push(operation(b('activation'), '⊙', `${grad(`Z_{${previous}}`)}=${x}\\odot\\sigma'(Z_{${previous}})`, '(d\\times b)\\odot(d\\times b)', 'O(bd)', event, savedPrime));
        parts.push(tensor(b('previous'), grad(`Z_{${previous}}`), 'd\\times b', workingGradient(layer, event, 'previous'), event));
        connect(b('x'), b('activation')); connect(b('prime'), b('activation')); connect(b('activation'), b('previous'));
      }
    });
    return parts.join('');
  }
  function drawConnections() {
    root.querySelectorAll('.complexity-chain').forEach(row => {
      const svg = row.querySelector('.complexity-network-edges');
      const bounds = row.getBoundingClientRect();
      const marker = row.classList.contains('complexity-forward-chain') ? 'complexity-forward-tip' : 'complexity-backward-tip';
      svg.setAttribute('viewBox', `0 0 ${bounds.width} ${bounds.height}`);
      svg.innerHTML = `<defs><marker id="${marker}" markerWidth="5" markerHeight="5" refX="4.5" refY="2.5" orient="auto" markerUnits="strokeWidth"><path d="M0 0 L5 2.5 L0 5 Z" fill="currentColor"/></marker></defs>`;
      for (const edge of connections) {
        const from = row.querySelector(`[data-complexity-node="${edge.from}"]`);
        const to = row.querySelector(`[data-complexity-node="${edge.to}"]`);
        if (!from || !to) continue;
        const a = from.getBoundingClientRect(), b = to.getBoundingClientRect();
        const dx = b.left + b.width / 2 - a.left - a.width / 2;
        const dy = b.top + b.height / 2 - a.top - a.height / 2;
        const clip = rect => Math.min((rect.width / 2 + 4) / Math.abs(dx), (rect.height / 2 + 4) / Math.abs(dy));
        const start = clip(a), end = clip(b);
        const offshoot = edge.to.startsWith('b-weight-');
        const line = document.createElementNS('http://www.w3.org/2000/svg', offshoot ? 'path' : 'line');
        if (offshoot) {
          const sx = a.left + a.width / 2 - bounds.left;
          const sy = a.top - bounds.top - 4;
          const tx = b.right - bounds.left + 4;
          const ty = b.top + b.height / 2 - bounds.top;
          line.setAttribute('d', `M${sx} ${sy} V${ty + 12} Q${sx} ${ty} ${sx - 12} ${ty} H${tx}`);
          line.setAttribute('fill', 'none');
        }
        for (const [attribute, value] of Object.entries({
          x1: a.left + a.width / 2 - bounds.left + dx * start,
          y1: a.top + a.height / 2 - bounds.top + dy * start,
          x2: b.left + b.width / 2 - bounds.left - dx * end,
          y2: b.top + b.height / 2 - bounds.top - dy * end,
          stroke: 'currentColor', 'stroke-width': 2, 'marker-end': `url(#${marker})`, opacity: edge.skipped ? 0.25 : 1
        })) line.setAttribute(attribute, value);
        svg.appendChild(line);
      }
    });
  }
  function derivation() {
    const row = (heading, text) => {
      const boldHeading = heading.replace(/\\\((.*?)\\\)/g,
        (_, tex) => math(`\\boldsymbol{${tex}}`));
      return `<li><strong>${boldHeading}:</strong> ${text}</li>`;
    };
    const forward = row(math('Z_i'), `${math('Z_i=W_iX_i')} produces ${math('db')} output entries, each a length-${math('d')} dot product. Thus ${math('T_{\\mathrm{MM}}=O(db\\cdot d)=O(bd^2)')}.`) +
      row(math('X_{i+1}'), `${math('X_{i+1}=\\sigma(Z_i)')} performs constant work for each of ${math('db')} entries, so ${math('T_\\sigma=O(bd)')}.`);
    const backward = row(math(grad('W_i')), `${math(`${grad('W_i')}=${grad('Z_i')}X_i^T`)} produces ${math('d^2')} output entries, each a length-${math('b')} dot product: ${math('O(bd^2)')}.`) +
      row(math(grad('X_i')), `${math(`${grad('X_i')}=W_i^T${grad('Z_i')}`)} produces ${math('db')} output entries, each a length-${math('d')} dot product: ${math('O(bd^2)')}.`) +
      row('Activation backward', `${math(`${grad('Z_{i-1}')}=${grad('X_i')}\\odot\\sigma'(Z_{i-1})`)} performs constant work for each of ${math('db')} entries: ${math('O(bd)')}.`);
    let body;
    if (mode === 'time') {
      body = forward;
      if (selectedCase <= 2) {
        body += row(`Across ${math('n')} layers`, `${math('n[O(bd^2)+O(bd)]=O(nbd^2+nbd)=O(nbd^2)')}.`);
        body += row(selectedCase === 1 ? 'Inference' : 'Saving intermediate values', selectedCase === 1
          ? 'Only the forward pass is computed; no gradients or weight updates.'
          : 'Saving values for later backpropagation leaves the leading arithmetic cost unchanged.');
      } else {
        body += backward;
        if (selectedCase === 3) {
          body += row('Backward work per layer', `${math('O(bd^2)+O(bd^2)+O(bd)=O(2bd^2+bd)')}.`);
          body += row(`Across ${math('n')} layers`, `The total backward cost is ${math('O(nbd^2)')}.`);
        } else {
          body += row('Required backward path', `Skip weight gradients at layers ${math('n,\\ldots,2')}, but continue through their input gradients and activations. At layer 1, compute only ${math(grad('W_1'))}.`);
          body += row(`Across ${math('n')} layers`, `${math('(n-1)[O(bd^2)+O(bd)]+O(bd^2)=O(nbd^2)')}. Fewer matrix multiplications reduce work, but traversing the network still contributes the factor ${math('n')}.`);
        }
        body += row('Forward context', 'The result badge counts the backward pass. The prerequisite forward pass is shown with its own costs; including it leaves the same asymptotic order.');
      }
    } else {
      if (selectedCase === 1) {
        body = row('Working tensors', `Each working ${math('X_i')} or ${math('Z_i')} holds ${math('db')} entries. A constant number of buffers costs ${math('O(db+db)=O(db)')}.`) +
          row('Storage reuse', 'After computing the next tensor, old storage is reused rather than accumulated.') +
          row('Peak storage', `Across ${math('n')} layers the live working memory remains ${math('O(bd)')}.`);
      } else if (selectedCase === 2) {
        body = row('Forward cache', `Keep the forward intermediate values needed by backpropagation. Each layer contributes ${math('O(bd)')} storage.`) +
          row('Saved values', 'Unlike inference, earlier values remain saved for the backward pass.') +
          row('Peak storage', `Across ${math('n')} layers: ${math('n\\cdot O(bd)=O(nbd)')}.`);
      } else {
        body = row('Forward cache', `Keep the saved forward values: ${math('O(nbd)')}.`) +
          row('Working gradients', `Two reusable working gradient buffers require ${math('O(bd)+O(bd)')}. Reuse the input and Z-gradient buffers after the preceding layer consumes them.`) +
          row('Weight gradients', selectedCase === 3
            ? `Retain all ${math('n')} weight-gradient matrices of ${math('d^2')} entries each: ${math('nO(d^2)')}. Their branches terminate in stored results.`
            : `Store only the first-layer weight gradient, with ${math('d^2')} entries. Skipping the other weight-gradient branches removes their storage; the continuing backward path and saved forward values are still required.`) +
          row('Peak storage', selectedCase === 3
            ? `${math('O(nbd)+O(bd)+O(bd)+nO(d^2)=O(nbd+2bd+nd^2)=O(nbd+nd^2)')}.`
            : `${math('O(nbd)+O(bd)+O(bd)+O(d^2)=O(nbd+2bd+d^2)=O(nbd+d^2)')}.`);
      }
      body += row('Excluded model weights', `All four space results exclude ${math('M_{\\mathrm{net}}=O(nd^2)')}, the model weights.`) +
        row('Storage assumptions', 'These are peak storage bounds under the notes’ ordinary saved-forward-cache approach, without checkpointing or recomputation. Working buffers are reused; they are not accumulated across layers.');
    }
    return `<ul class="complexity-derivation-components">${body}</ul><p class="complexity-assumptions"><strong>Network assumptions:</strong> ${assumptions}</p>`;
  }
  function render() {
    const events = timeline();
    position = Math.min(position, events.length - 1);
    const event = events[position];
    const version = ++revision;
    root.querySelectorAll('.complexity-mode-btn').forEach(button => {
      const chosen = button.id === `complexity-${mode}-btn`;
      button.classList.toggle('active', chosen);
      button.setAttribute('aria-pressed', String(chosen));
    });
    root.querySelectorAll('.complexity-case-btn').forEach(button => {
      const chosen = Number(button.dataset.complexityCase) === selectedCase;
      button.classList.toggle('active', chosen);
      button.setAttribute('aria-pressed', String(chosen));
    });
    find('#complexity-category-label').textContent = `${mode.toUpperCase()} COMPLEXITY`;
    find('#complexity-title').textContent = `${selectedCase}. ${mode === 'space' && selectedCase >= 3 ? 'Forward + ' : ''}${titles[selectedCase - 1]}`;
    const result = mode === 'time' ? 'nbd^2' : spaceResults[selectedCase - 1];
    const visual = find('#complexity-visual');
    // Clear only this controller's MathJax content before replacing its DOM.
    const mathTargets = [visual, find('#complexity-result'), find('#complexity-derivation')];
    if (window.MathJax?.typesetClear) window.MathJax.typesetClear(mathTargets);
    find('#complexity-result').innerHTML = math(`O(${result})`);
    connections = [];
    visual.innerHTML = `<div class="complexity-diagram">
      <p class="complexity-reading-guide">Blue: forward → · Red: backward ← · Green: operation cost · Gray pulse: operands · Filled blue/red: result.
        ${mode === 'space' ? 'Storage is counted in scalar entries; model weights are excluded. Repeated labels refer to the same tensor, not additional storage.' : 'Costs label operations on the chain.'}</p>
      <div class="complexity-chain-scroll" tabindex="0" role="region" aria-label="Annotated computation chains; scroll horizontally">
      <div class="complexity-chain-canvas">
      <h3 class="complexity-forward-heading">Forward pass → ${selectedCase === 2 ? '· save intermediate values' : ''}</h3>
      <div class="complexity-chain complexity-forward-chain"><svg class="complexity-network-edges" aria-hidden="true"></svg>${forwardChain(event)}</div>
      ${selectedCase >= 3 ? `<h3 class="complexity-backward-heading">Backward pass ←</h3>
        <div class="complexity-chain complexity-backward-chain"><svg class="complexity-network-edges" aria-hidden="true"></svg>${backwardChain(event)}</div>` : ''}
      </div></div>
      ${mode === 'space' ? `<div class="complexity-memory-summary"><strong>Storage bound:</strong> ${math(`O(${result})`)} ·
        ${['reusable forward buffers', 'saved forward cache across n layers', 'saved forward cache + working gradients + n retained weight gradients', 'saved forward cache + working gradients + one retained weight gradient'][selectedCase - 1]}
        <br>Excluded model weights: ${math('O(nd^2)')}. Grey released tensors remain drawn only to explain the computation.</div>` : ''}
      </div>`;
    find('#complexity-derivation').innerHTML = derivation();
    find('#complexity-progress').textContent = `Step ${position} of ${events.length - 1}`;
    find('#complexity-step-description').innerHTML = `<span class="complexity-description-row"><strong>${position ? 'Computation' : 'Overview'}:</strong> ${event.text}</span>` +
      (mode === 'space' ? `<span class="complexity-description-row"><strong>Storage:</strong> ${storageDescription(event) || 'Advance to inspect the working tensors and saved values.'}</span>` : '');
    find('#complexity-previous').disabled = position === 0;
    find('#complexity-next').disabled = position === events.length - 1;
    // Serialize our own typesetting and ignore superseded render requests.
    mathQueue = mathQueue.then(async () => {
      if (window.MathJax?.startup?.promise) await window.MathJax.startup.promise;
      if (version !== revision) return;
      if (window.MathJax?.typesetPromise) await window.MathJax.typesetPromise(mathTargets);
      if (version !== revision) return;
      drawConnections();
      const current = visual.querySelector('.complexity-current');
      const scroller = visual.querySelector('.complexity-chain-scroll');
      if (!position && selectedCase >= 3 && scroller) scroller.scrollLeft = scroller.scrollWidth;
      if (current && scroller) scroller.scrollLeft += current.getBoundingClientRect().left - scroller.getBoundingClientRect().left - scroller.clientWidth / 2 + current.getBoundingClientRect().width / 2;
    }).catch(error => console.warn('Complexity math rendering:', error));
  }
  new ResizeObserver(drawConnections).observe(root);
  find('#complexity-time-btn').addEventListener('click', () => { mode = 'time'; position = 0; render(); });
  find('#complexity-space-btn').addEventListener('click', () => { mode = 'space'; position = 0; render(); });
  root.querySelectorAll('.complexity-case-btn').forEach(button => button.addEventListener('click', () => {
    selectedCase = Number(button.dataset.complexityCase); position = 0; render();
  }));
  find('#complexity-previous').addEventListener('click', () => { position = Math.max(0, position - 1); render(); });
  find('#complexity-next').addEventListener('click', () => { position = Math.min(timeline().length - 1, position + 1); render(); });
  find('#complexity-reset').addEventListener('click', () => { position = 0; render(); });
  render();
})();
