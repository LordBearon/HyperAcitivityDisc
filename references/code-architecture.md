# Code architecture and consolidation

Version: 2.0 • Date: 2026-11-25
Status: Reference proposal for code structure and consolidation. The project's approved contracts apply; this implies no automatic migration.

For delivery sizing, gates, verification mandates, and task contracts, see HyperActivityDisc's [method specification v0.6.3](../docs/AI-driven_krav-_och_leveransstyrning_v0.6.3.md) and `tools/work.py`.

## Basic rule

Organize by feature, separate by responsibility, and add layers when they solve a concrete problem. Apply the same principles in small and large projects; adapt the number of files, abstractions, and scope of verification to the need and risk.

## Fixed principles

- The UI displays state and conveys actions. Business rules have a clear owner and can be tested without the UI.
- Distinguish stored source data from calculated results. New calculation rules must not silently change historical facts.
- Persistent storage has controlled schema evolution and relevant upgrade tests.
- Reuse shared UI components and design values where a shared contract exists. Establish that contract gradually where it is missing.
- Each rule, requirement, and status item has an authoritative owner. Link to it.
- The same contract applies to a human developer, local model, or cloud model.
- Select technology and dependencies for an identified need. A reference structure does not mandate particular libraries.

## Adapt the depth of the structure

| Level | Known needs | Sufficient structure |
| --- | --- | --- |
| Simple | Few flows, simple rules, and limited storage | Feature directory with view, state, and storage as needed |
| Growing | Multiple flows, reused rules, and related writes | Services, separate rules, and repositories where the responsibility requires them |
| Complex | Shared domain models, historical contracts, or actual platform variation | Named domain modules and clear contracts or adapter boundaries; packages when isolation or reuse justifies them |

The levels are guidance, not mandatory phases or a scoring model. Assess each subsystem individually. A small app with important history may require advanced data protection but simple navigation.

## Possible starting structure

```text
src/
  app/                        startup, navigation, and composition
  features/
    workout/
      screens/
      components/
      workout.state.ts
      workout.service.ts
      workout.rules.ts
      workout.repo.ts
  shared/
    ui/                       shared components and tokens
  infrastructure/
    database/                 connection, migrations, and adapters
```

Create only the parts that are used. Two files may be sufficient for a simple feature. Adapt directory names to the framework's rules; in Expo Router, the app directory contains routes and layouts, while other startup code resides elsewhere.

Colocating code with a feature does not remove responsibility boundaries. A view does not read the database directly, and pure rules do not import UI, storage, or platform APIs. A service orchestrates a user flow; a repository manages storage. Make the clock and any randomness explicit when reproducible behavior is required.

Give shared business rules a named owner when multiple features need the same semantics. An existing project with working layers may retain them. Do not move files solely to match the example.

## When to extend or simplify the structure

| Observed signal | Suitable action |
| --- | --- |
| The same rule is implemented more than once | Give the rule a shared owner |
| A screen mixes rendering, saving, and business decisions | Separate orchestration and pure rules |
| Multiple writes must succeed together | Define a transaction boundary |
| Platform code prevents independent testing of rules | Isolate the actual dependency with a small adapter |
| A change requires reading many unrelated files | Review grouping and contracts |
| A file has multiple responsibilities that change independently | Split by responsibility |
| A layer only forwards calls without its own purpose | Consider removing the layer |
| A code path has been superseded | Check consumers and compatibility; remove it when it has no remaining purpose |

File size is a review signal, not an automatic defect or line limit. Do not create speculative interfaces, empty services, or separate packages to satisfy a template.

## Consolidation after small deliveries

Close each slice with a brief review of affected code: duplicated rules or state, superseded code paths, misplaced responsibilities, and opportunities for simplification. For a small change, the review may be one sentence in the existing delivery record.

Make nearby low-risk simplifications within the task's mandate. Record larger findings in the existing backlog with the problem, consequence, and proposed scope. Do not expand a slice into an unrelated comprehensive refactoring.

At major milestones, review the complete flow and its dependencies. Distinguish:
- necessary history: migrations, versioned contracts, and snapshots;
- suspected accumulated legacy layers: duplicated rules, abandoned code paths, and obsolete intermediate layers.

Do not remove old migrations or compatibility rules solely because they are old. Prove what still needs to be supported.

## Preserve capabilities when rebuilding

Compare relevant existing behavior and earlier prototypes against the approved goal before defining the scope of a rebuild. Briefly record with the existing requirements or plan owner which capabilities are to be retained, refined, replaced, or deferred, and link to the source. Reorganizing code does not constitute a decision to reduce functionality. Report missing scope decisions according to existing mandate rules.

Ensure the main functional check covers the capabilities that must carry forward. A preserved reference file or unchanged fixture does not prove that the corresponding user task works in the new product. Keep product stories and flows distinct from development stories and tasks when the same words are used.

During consolidation, the task states which behaviors and contracts must remain intact. A successful build is insufficient evidence for safe resumption after process termination, for example.

Adopt this structure in existing projects through targeted changes with clear benefits. Retain working technology choices. Architecture, work instructions, and project status have separate owners even if a small project collects them in a few documents.

## Evidence behind the lessons

ForgeLift's reviewed main: `1ad8936b140953ab2f56c82705c37b94e576c47c`. The [architecture baseline](https://github.com/LordBearon/ForgeLift/blob/1ad8936b140953ab2f56c82705c37b94e576c47c/docs/ARCHITECTURE.md) and targeted code reading show the value of separate workout rules, application services, and storage contracts. Large screen, service, and storage files justify targeted review; accumulated legacy layers throughout the implementation have not been proven by file size.

The feature-oriented proposal adds proximity and overview. The combination is an architectural recommendation, not a measured productivity gain or completed method validation.

[On-premises governance and monitoring](https://github.com/LordBearon/LordBearon-DevToolbox/blob/436ebc0943b5323a883b3f3c2ff89063a0193f8c/references/onprem-governance-architecture.md) is an upstream specialization of these principles (not vendored here).
