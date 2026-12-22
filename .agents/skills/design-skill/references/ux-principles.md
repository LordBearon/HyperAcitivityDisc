# UX principles: first review pack

This reference supports the existing [design skill](../SKILL.md). Use it only when a task concerns user-facing layout, navigation, controls, relationships, defaults, or the experience of completing work. It is guidance for design decisions and evidence-based review, not a fixed style guide or a new approval gate.

## Scope and selection

The user selected nine high-priority principles and added Law of Prägnanz and Peak-end rule for the first pack. The numbers are *implementation priorities for this library*, not evidence-strength scores. Apply only principles relevant to the affected task. A principle may compete with another principle or with an approved user need. Record the trade-off instead of enforcing all eleven.

| ID | Principle | Priority | What to inspect in a real task | Possible failure and a useful response |
| --- | --- | --- | --- | --- |
| UX-01 | Law of proximity | 5/5 | Are labels, actions, and data visually near the objects they describe or affect? | Users act on the wrong object. Re-group controls or adjust spacing. |
| UX-02 | Tesler's law | 5/5 | Does the system handle complexity that users should not need to manage? | A routine action requires manual reconciliation. Derive or prefill information when reliable, but keep consequential choices visible. |
| UX-03 | Progressive disclosure | 5/5 | Are necessary controls visible in the current task and less common options discoverable when needed? | Users face a crowded view, or must open several panels for a frequent task. Adapt the disclosure to task frequency and experience. |
| UX-04 | Law of similarity | 5/5 | Do controls with the same role look and behave consistently? Are different roles distinguishable? | Similar-looking actions have conflicting effects. Align semantic component variants and behavior. |
| UX-05 | Recognition over recall | 5/5 | Can users identify available actions, current state, and context without memorizing commands or prior screens? | Users rely on memory across panels. Expose relevant labels, history, state, or context. |
| UX-06 | Uniform connectedness | 5/5 | Are meaningful dependencies and relationships visibly connected where the task requires them? | Users cannot follow node, parent-child, or workflow links. Make connections legible and navigable; use additional nonvisual cues. |
| UX-07 | Paradox of the active user | 5/5 | Can users start the core task without reading a manual, discover help in context, recover from mistakes, and undo safe actions? | Users need training before the first action or cannot recover. Improve affordances, feedback, and recovery. |
| UX-08 | Cognitive load | 5/5 | Does the view minimize unnecessary mental comparison, memory, and competing choices? | Users lose their place or confuse stages. Simplify the task structure without hiding information essential to experts. |
| UX-09 | Default effect | 5/5 | Are preselected values safe, transparent, suitable for the context, and easy to change? | Users accept an unsuitable or harmful default. Select safer defaults or require an explicit decision where appropriate. |
| UX-10 | Law of Prägnanz | 4/5 | Is the visual structure easy to perceive as a coherent whole, even when the design language is distinctive? | Grouping, hierarchy, or shapes are misread. Clarify the structure without prescribing minimalism or a single aesthetic. |
| UX-11 | Peak-end rule | 3/5 | At difficult or decisive moments and at task completion, does the system give clear feedback and preserve the user's work? | A failure or unclear ending dominates the remembered experience. Check error recovery, saved state, next action, and an understandable completion state. |

## Use in a design or review task

1. Identify the user's primary task and the current view, flow, and relevant state. Respect the product's approved visual direction and existing tokens.
2. Select the smallest relevant subset of the eleven principles. Do not score every principle on every screen.
3. Observe real interaction in the target environment when possible. Otherwise qualify findings from screenshots, code, prototypes, or reported behavior. A static image cannot establish interaction success.
4. For each material concern, record: location and state; observable evidence; affected user action; relevant principle ID; expected user consequence; proposed correction; and a task-specific verification check.
5. Prioritize by user impact, frequency, severity, and requirement risk. A 5/5 library priority does not automatically make an individual defect critical.
6. Verify the correction in the same flow and affected states. If target-platform interaction was not tested, say so.

## Focused checks

**Relationship canvas:** Select a node with multiple parents or children. Can the user identify and follow the relevant relationships without losing selection or navigating away? Inspect UX-01, UX-04, UX-05, UX-06, and UX-08 as applicable. Do not require visible connectors when the project uses a different established relationship representation.

**Routine working view:** Complete the primary task without a tutorial. Can the user find the next action, understand current state, change defaults, and undo a recoverable mistake? Inspect UX-02, UX-03, UX-07, UX-08, and UX-09.

**End-to-end experience:** Complete the normal task. Where relevant, interrupt the task and exercise a recoverable failure. Resume the same task after each. At each transition, check whether the interface tells the user what happened, which work was saved or kept, and how to continue. Inspect UX-11 alongside the existing feedback and recovery checks. Do not use celebratory animation or emotional manipulation as a substitute for clear outcomes.

## Boundaries and exceptions

- Principles are prompts to inspect a task. They are not automatic pass/fail rules, design tokens, universal layout instructions, or a mandate to redesign a product.
- Distinctive aesthetics are allowed. Do not enforce a generic card-based layout, minimalism, or a specific theme under Law of Prägnanz or Cognitive load.
- Frequent expert workflows may need many controls visible simultaneously. Progressive disclosure can increase friction when it hides needed actions.
- Visual connections and color cues must not be the only source of meaning. Follow the project's accessibility and platform requirements.
- Standard selections must not preselect consequential consent or make critical choices hard to reverse.
- Peak-end rule is an experience-review hypothesis. Confirm actual success, recovery, and user feedback rather than treating a pleasant final screen as proof of usability.
- For small approved changes with no relevant design concern, do not load or apply this reference.

## Review output example

- **Context:** Relationship canvas, desktop, node selected, three outgoing relationships.
- **Observation:** Connection labels disappear while the properties panel is open.
- **Potential impact:** Users must remember which relationship belongs to each target.
- **Relevant principles:** UX-05 and UX-06.
- **Recommendation:** Keep relationship identifiers available in the selected-node context.
- **Verification:** Open the properties panel and identify all three target nodes without closing it.
- **Evidence state:** Proposed finding until checked in the running product.
