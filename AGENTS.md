# deep-learning-demos Agent Instructions

This repository contains standalone educational deep learning demos built with plain HTML, CSS, and JavaScript.

## Repository structure

Each demo lives in its own directory and should remain independently usable:

- `perceptron/`
- `backprop/`
- `forward-backward/`

Each demo generally contains:

- `index.html`
- JavaScript implementation
- `style.css`
- `README.md`

Do not introduce a framework, package manager, build system, or backend unless explicitly requested.

## General development rules

- Prefer plain HTML, CSS, and JavaScript.
- Preserve the existing visual style of each demo unless explicitly asked to redesign it.
- Do not modify unrelated demos.
- Do not rename files or reorganize directories unless explicitly requested.
- Preserve MathJax rendering where it is already used.
- Keep mathematical notation consistent with the surrounding demo.
- Prefer targeted fixes over large rewrites.
- Do not remove existing functionality unless explicitly requested.

## Animation and step-navigation rules

Several demos use step-by-step animations and state transitions.

When modifying these:

- Preserve existing Previous, Next, and Reset behavior.
- Check both forward navigation and backward navigation.
- Verify that elements introduced in later steps disappear correctly when navigating back.
- Avoid fixes that rely only on CSS hiding if the underlying JavaScript state should be corrected.
- Avoid duplicating DOM structures unnecessarily when an existing structure can be reused.
- Make sure later steps still render correctly after fixing an earlier step.

## JavaScript changes

Before changing JavaScript:

- Trace the existing control flow and state-management logic.
- Identify the smallest section responsible for the requested behavior.
- Avoid adding duplicate state variables or duplicate rendering logic unless necessary.
- Reuse existing helper functions where practical.

After changing JavaScript:

- Check for syntax errors.
- Check the browser console where possible.
- Verify that the requested behavior works in both directions through the relevant steps.

## CSS changes

- Prefer localized selectors.
- Avoid broad selectors that may affect unrelated steps or demos.
- Do not use `!important` unless there is a clear reason.
- Preserve responsive behavior.
- Avoid hard-coded positioning when the existing layout system can handle the change.

## Git workflow

You may:

- inspect Git status
- inspect diffs
- stage files
- create commits when explicitly requested

Do not:

- push to GitHub without explicit user approval
- force push
- rewrite Git history
- delete branches
- reset or discard unrelated user changes
- modify files outside this repository

Before committing:

- show or summarize the files changed
- summarize the behavioral effect of the change
- verify unrelated files were not modified

## Scope discipline

If the request refers to one specific demo, work only in that demo unless another file must change for a clear technical reason.

If the requested change is ambiguous, inspect the relevant code first before making assumptions.

When a bug is subtle, explain the root cause briefly before or alongside the fix.