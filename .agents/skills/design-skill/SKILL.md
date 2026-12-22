---
name: design-skill
description: >-
  Design, review, and develop interfaces and design systems for web and
  native apps. Use for new or changed user flows, design critique,
  UI revisions, visual inconsistency, accessibility, or consolidation
  of components and tokens. Do not use for changes without a design question,
  such as an approved text correction or a storage-only defect.
---

# Design work for web and native

Start from the user's task and the project's approved design, requirements, and component contracts. Find inputs in the project's existing sources. The code owns current token values, types, and exports. The approved design describes the intent.

Reuse an already confirmed user journey and brief; do not start a second intake. If sources disagree, report the discrepancy before documenting or changing a rule. Link to the sources instead of copying them.

## Inputs

Reuse the current view or other available material, intended outcome, affected criteria, and approved component contracts. State what the change may affect and which affected behaviors to preserve. Missing rendering limits the conclusion according to the fallback path below; it does not require a new intake.

## Select the approach according to the task

| Task | Approach |
| --- | --- |
| Design a new or changed user journey | Define the audience, primary action, key states, and constraints before coding. Show up to three comparable alternatives in the project's UI catalog or an isolated sketch when a genuine choice exists. Use the same content and behavior when comparing appearance. Establish new design decisions according to the project's mandate. |
| Review the design | Follow the affected flow in a current rendered view when possible. Otherwise use the fallback path below and state whether the finding is preliminary. Assess whether the user can find the next action, understand the information, and receive meaningful feedback. Identify the location, observation, user consequence, and prioritized action. A review-only task ends with findings. |
| Review the implementation | Check relevant states, accessibility, behavior, and use of shared components and tokens. Use the project's existing checks. Mark each relevant check as completed or outstanding and identify the evidence. |
| Document the design system | Describe confirmed visual decisions, semantic roles, when to use variants, and intentional exceptions where the project already maintains its design. Link to code definitions. Verify that observed patterns are intentional before making them rules. |
| Consolidate recurring patterns | Share the component when it has the same purpose and a common UI contract. Keep flow-specific actions and rules with their respective owners. Reuse an existing component or establish the smallest shared API. Migrate affected consumers and check that behavior, states, and accessibility are preserved. |

When the design direction is open, use a few relevant references if needed. Explain which principle is relevant to the user's task, such as information hierarchy or product presentation. Apply the principle in the project's own visual language.

For a design task or UX review where task flow, visual grouping, relationships, defaults, or task completion need systematic inspection, read the [first UX-principles pack](references/ux-principles.md). Select only relevant checks and link findings to observable user consequences. Do not load it for changes without a relevant UX question.

Combine approaches when needed. A small change with an approved direction can proceed directly from relevant inputs to implementation and verification. Follow the project's existing gates and requirements traceability.

## Prototype design tokens

Include a clearly labeled reusable design section in every prototype. For a single-file prototype, keep it in the file. Use the prototype's actual style definitions or a view generated from them. For a static prototype, include the design values in the accompanying deliverable.

- **Color tokens.** Name each token and show its resolved value by theme where relevant. Cover canvas and surface levels, primary, secondary, and accent roles, foreground text and its contrast against the actual backgrounds, borders and dividers, and semantic status colors such as success, warning, and error where used.
- **Typography scale.** Document the font families and fallbacks, and the size, weight, line height, and letter spacing for each used role, including headings, body, labels, and help text. Show inherited or default values when they apply.

Reuse the existing token source when available. Apply the documented values in the prototype and verify them against its actual styles before delivery. Cover the roles and states shown in the prototype. If several roles share a value, show that mapping.

## Implement and verify

1. Find the affected screen, component owner, semantic tokens, and actual contracts. Check existing consumers before a shared change. Make the change with the correct owner. Preserve affected domain logic, data, and navigation.
2. Verify the change in a rendered view and interact on the relevant target platform when possible. Select sizes, themes, and states according to risk, such as focus, selected, disabled, loading, empty, error, and long or enlarged text. Web checks may include breakpoints, keyboard operation, and focus. Native checks may include touch targets, screen readers, system text scaling, and system UI areas. For a visual finding, state the view, platform, screen size, and state. Attach a screenshot when it demonstrates the issue. Verify a correction in the same state.
3. Run relevant repository checks, for example for clipped content, overlap, and touch targets. Assess automated findings against the project's requirements and approved design. Address remaining defects and record any justified exceptions in the project's normal verification.
4. If the target environment is unavailable, use a current screenshot, prototype, code, or user observations as evidence only for what they can support. State which visual or interactive checks remain on the target platform.

## Reference loading

Read a local reference only when its condition matches the task:

| Reference | Read when |
| --- | --- |
| [React Native/Expo contract](references/react-native-contract.md) | The task affects React Native/Expo screen boundaries, tokens, import paths, or native platform checks. |
| [Design-system inventory](references/design-system-inventory.md) | Establishing, auditing, or consolidating tokens and shared components in an existing repository. |

## Report briefly

State the scope and goal, most important finding or change, affected owners and consumers, checks performed with results and evidence, outstanding checks, and next concrete action. Distinguish the achieved result from proposals and blocked verification. Tie verification to the project's existing task and relevant decisions. In reviews, prioritize findings according to consequences for the user or project requirements.

The method draws inspiration from [Impeccable](https://impeccable.style/docs/)
and [Taste Skill](https://www.tasteskill.dev/).
