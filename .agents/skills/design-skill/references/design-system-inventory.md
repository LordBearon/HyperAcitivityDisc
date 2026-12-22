# Existing project design-system inventory checklist

Use this checklist before introducing semantic tokens or shared UI components in an existing repository. Keep confirmed repository state separate from any proposed target structure.

## 1. Confirm existing owners

- Locate existing token files, theme providers, style helpers, shared UI components, and any design documentation (`BRAND`, UI catalog, component docs, or local `AGENTS.md`).
- Inspect actual exports, types, and `tsconfig` path aliases. Never assume aliases such as `@/design-system` or generic wrapper names such as `AppButton` exist.
- Check installed UI and platform packages in `package.json` (for example safe-area libraries) before proposing new imports or dependencies.

## 2. Distinguish existing system vs. greenfield extraction

- **Established design system exists:** Consume existing shared components, tokens, and project-specific accessibility targets (which may exceed platform minimums). Do not introduce a parallel wrapper hierarchy.
- **No shared token/component owner exists:** Inventory recurring hardcoded colors, spacing, typography, and control styles across screens first. Propose a minimal token module (for example `export const tokens = { ... } as const;`) and derive types from actual exports (`typeof tokens`). Label proposed paths explicitly as proposals until created and type-checked.

## 3. Roll out incrementally

- Extract one shared component only when repeated purpose and contract are confirmed across multiple consumers.
- Migrate affected screens within the approved task scope while preserving domain logic, state, and accessibility. Do not perform a mechanical mass refactor of unrelated screens.
- Verify real target-platform rendering, text scaling, and accessibility before broad rollout.
