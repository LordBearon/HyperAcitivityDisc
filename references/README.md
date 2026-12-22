# DevToolbox provenance

Source: [LordBearon-DevToolbox `436ebc0943b5323a883b3f3c2ff89063a0193f8c`](https://github.com/LordBearon/LordBearon-DevToolbox/tree/436ebc0943b5323a883b3f3c2ff89063a0193f8c).

## Adopted components (code development, UI design, verification & review)

- [`references/code-architecture.md`](code-architecture.md) — Modular code structure, pure rules separated from UI, explicit clock/determinism, schema evolution, and post-slice consolidation.
- [`references/execution-and-verification.md`](execution-and-verification.md) — Execution-path selection, error handling by cause, consolidated checks before push, and honest verification scope (including `file://` offline vs HTTP distinction).
- [`.agents/skills/design-skill/`](../.agents/skills/design-skill/SKILL.md) (complete package including `references/ux-principles.md`, `references/design-system-inventory.md`, and `references/react-native-contract.md`) — UI design, semantic tokens (dark/light + palette bank), and UX inspection for annual wheel, Gantt, and direct manipulation.
- [`.agents/skills/independent-review/`](../.agents/skills/independent-review/SKILL.md) — Objective PR/candidate review checklist to pair with `python tools/work.py slice <ID> --profile review`.

## Intentionally omitted (owned by `matrix/` + `tools/work.py` + metod v0.6.4)

The following DevToolbox components were **not** adopted to avoid competing governance or duplicate process:
- `references/delivery-workflow.md` — owned by `docs/AI-driven_krav-_och_leveransstyrning_v0.6.4.md` and `matrix/deliveries/`.
- `references/role-based-agent-delivery.md` and `templates/planned-delivery-task.md` — owned by `tools/work.py` (`next`, `slice`, `check-scope`) and Agentkontrakt §7.
- `templates/continuity-pattern.md` — owned by `tools/work.py status` and Agentkontrakt §5.
- `.agents/skills/context-management/` — owned by `tools/work.py slice --profile <lean|deep|review>`.
- `.agents/skills/feature-intake/` — owned by `matrix/01-behov.yaml`, `matrix/02-krav.yaml`, and `matrix/02b-epics.yaml`.
- `references/documentation-language.md` — `matrix/` and project governance docs intentionally use Swedish.
- `references/onprem-governance-architecture.md` — not applicable to a client-side offline single-file HTML application.

## Adapted links

Only broken cross-links to omitted upstream DevToolbox files were adapted in `references/code-architecture.md` and `references/execution-and-verification.md` (pointing workflow references to `../docs/AI-driven_krav-_och_leveransstyrning_v0.6.4.md` and upstream-only guides to the pinned DevToolbox commit). No normative technical guidance was altered.
