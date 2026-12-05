---
name: accessibility-review
description: Evaluate an interface or user journey against applicable WCAG 2.2 criteria with browser, keyboard, touch and assistive-technology evidence.
---

# Review accessibility

Choose the requested journey, conformance target and supported contexts. Trace roles, accessible names, states and relationships from native semantics and the accessibility tree. Try the complete task by keyboard. Inspect focus order, visible focus, modal entry and return, and whether sticky content obscures the active control. Exercise touch targets and alternatives to gestures or dragging where the task uses them.

Test relevant states for text and non-text contrast against the actual background. Inspect reflow under zoom, status announcements, error correction, motion preferences and non-color cues. For assistive technology, record the device, browser, tool and action actually used. A tree inspection can support a semantics finding but cannot establish the experience of a screen-reader user.

For each demonstrated failure identify the task, reproduction, applicable criterion and resulting barrier. State the remedy and the smallest retest. Mark unavailable checks explicitly. A clean automated scan establishes only its tested rules and scope. Consult the [WCAG 2.2 Recommendation](https://www.w3.org/TR/WCAG22/) for thresholds, exceptions and level before assigning a failure. Use [evidence notes](../_shared/references/evidence.md) when reporting a pilot.
