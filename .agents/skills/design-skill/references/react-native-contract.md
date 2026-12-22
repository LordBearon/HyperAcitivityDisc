# React Native/Expo · tokens and components

This is a **proposal for projects without an established design system**, not a replacement standard for existing apps with approved tokens.

## Recommended minimum

| Family | Example | Note |
| --- | --- | --- |
| Spacing | `none`, `xxs`, `xs`, `sm`, `md`, `lg`, `xl`, `xxl` | Initial values 0/2/4/8/16/24/32/48 can be adapted and approved per project |
| Color roles | `bg.canvas`, `bg.surface`, `bg.surfaceElevated`, `bg.subtle` | Define hex values in the palette owner, not repeatedly in screens |
| Text | `text.primary`, `text.secondary`, `text.muted`, `text.inverse` | Verify each pair against its actual background |
| Border/focus | `border.subtle`, `border.strong`, `border.focus` | Do not signal focus by color alone |
| Accent/status | `accent.primary/pressed/subtle`, `status.success/warning/error/info` | States are semantic; color alone does not convey information |
| Typography | `display`, `h1`, `h2`, `body`, `bodyMedium`, `caption`, `label` | Central font and line-height values; support system text scaling |
| Radii | `none`, `sm`, `md`, `lg`, `full` | Geometry tokens; component variations may be needed |
| Motion | `duration.short/medium/long`, `easing.*` | Reduced motion and a static equivalent |
| Touch target | iOS 44 pt, Android 48 dp, or larger project requirements | Measure the actual interactive area, not just the visible content |

Proposed base components may include `AppText`, `AppButton`, `AppTextInput`, `Card`, and `Box`, **but only when they add value**. In existing projects, for example, `Action` and `TactileSurface` may already serve the same purpose. Do not invent an import such as `@my-design-system/core`; always check the actual implementation.

## Screen versus component: mandatory boundary

- **Screen or feature view:** composes layout, data, and the user flow. Use the project's approved typography, button, input, card, and status components first. Do not recreate such patterns with local `Text`, `TextInput`, `Button`, `TouchableOpacity`, or duplicated `StyleSheet` styles.
- **Shared UI component:** owns presentation and state styles, and may use React Native primitives internally. Its API shall cover relevant states, accessibility, and themes. The component shall not own feature or domain logic.
- **Feature-specific component:** may use primitives for unique, non-shared visualization or mechanics, but shall consume shared tokens and UI building blocks where corresponding contracts exist. Local code must not become a shadow design standard.
- **Shared building block is missing:** primitives in a unique or small screen are not automatically technical debt. Reuse existing tokens where available. Establish a shared component only when repeated purpose or behavior justifies its API. When duplication is confirmed, select the smallest shared owner, verify the contract, and migrate affected consumers within the task scope. A small styling change does not require new wrappers or migration of unrelated screens.
- **Exceptions:** purely structural `View`, list containers, platform components without a suitable wrapper, and unique controls may be used with a brief justification. The exception must not bypass design values, states, or accessibility.

## Token and import contract

1. **Inspect the actual source:** find the token owner, exports, types, `tsconfig`, and at least one actual consumer. Never assume that aliases such as `@/design-system`, `@my-design-system/core`, or `AppText` exist.
2. **Existing system:** import through the project's verified path. Type contracts shall be based on actual exports, such as `typeof tokens` or a published type; do not invent token keys or component props.
3. **No system exists:** explicitly label the proposed file location and API as a **proposal, not an existing import**. Create the source module and export its types in the same scoped code change *before* consuming them in screens. Check with type checking.
4. **Consistency:** repeated values shall use semantic roles, not parallel palettes or magic strings. Update the token owner and check all affected consumers; generic example values are not global mandates.
5. **Existing vs. proposed structure:** follow the [design-system inventory checklist](design-system-inventory.md) to keep confirmed repository exports separate from any proposed target structure.

## Acceptable exceptions to tokenization

- Layout mechanics such as `flex: 1`, `position: 'absolute'`, `marginTop: 'auto'`, calculated sizes, percentages, column counts, and user-driven dimensions.
- Safe-area insets from the OS and measured `onLayout` geometry.
- Unique illustration and diagram geometry that does not represent a general style.
- Component-internal precision values where a new token would be more complex than the value.

Exceptions are not an excuse for recurring ad hoc colors or spacing.

## Check before reuse

1. Is the component's **owner** clear?
2. Is there a stable API for size, variant, state, and accessibility?
3. Does it work in the app's actual themes and at different window and text sizes?
4. Do multiple screens actually share the same appearance and behavior?
5. Have changed tokens been reviewed against **all consumers**?

## Rules for code examples

Examples shall be syntactically valid TSX, refer to actual exports, and use only props defined in the component types. Do not add invented `Box` props such as `insets.bottom` or unsupported `Card` props. Create and verify components before using them in app screens.

## Verify on the target platform

- Follow the project's existing safe-area handling. If a new import is needed, check the installed version, provider, and actual exports. Use system insets for the status bar and screen edges.
- Select phone, tablet, rotation, themes, and larger text according to affected use cases. Check touch targets, focus order, icon-button names, roles and states, screen readers, and reduced motion when the change affects them.
- Use the project's verification gates. State whether the evidence comes from a conceptual sketch, rendered RN components, a simulator, or a physical device. Verify native behavior in the target environment.
