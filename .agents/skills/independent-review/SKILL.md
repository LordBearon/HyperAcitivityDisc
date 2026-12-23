---
name: independent-review
description: >-
  Conduct an objective plan feasibility review, requirement-baseline audit, or
  pull-request candidate review to detect weakened assertions, scope drift,
  unjustified stops, and unverified PASS claims. Use when reviewing a completed
  plan or delivery candidate before implementation or integration. Do not use
  for routine coding, direct trivial edits, or authoring the artifact under
  review.
---

# Independent plan and candidate review

Assess a plan, pull request, or delivery candidate objectively against the project's approved requirements, mandate, and actual evidence. Review-only by default: do not edit product code, merge PRs, or create parallel gates or registers.

## Inputs

Collect only current, concrete sources before judging:
- The actual artifact under review (plan/brief, diff, candidate SHA, or files).
- Canonical requirement IDs, approved acceptance criteria (AC) baseline or decision reference, and mandate boundaries.
- Actual verification outputs (commands, test results, CI status, environment limits).

Do not rely on an author's summary alone when the underlying artifact or log is readable. If required inputs (such as an approved baseline or live test output) are missing, record them as explicit verification gaps rather than inventing a new form or approval gate.

## Review procedure

1. **Establish review independence and live identity.** Confirm the reviewed commit/PR/revision against live repository state when accessible. If you also authored the artifact, label the result explicitly as an **author review** and state the limitation; never call it independent. Do not limit the review to the implementer's initial file list or reasoning; discover wider impact when the diff, dependencies, or risk justify it.
2. **Check plan feasibility (for plans and briefs).** Verify that the delivery produces a coherent user outcome (including error/recovery paths), that work size and dependencies are reasonable, that each stop or check matches a real risk or binding requirement (flagging unnecessary per-task stops), and that reported blockers genuinely block independent work.
3. **Audit requirement baseline and preservation (for candidates and PRs).** Compare delivered behavior and modified tests against the **approved** criteria baseline. Flag silently edited criteria without owner approval, weakened test assertions, dropped capabilities during refactors/rebuilds, or out-of-scope changes.
4. **Audit verification claims.** Read relevant changes once. Reuse passing CI logs after matching the candidate, base, command and coverage. Supplement gaps or concrete risks only. Negative probes and mutations are risk-based. Use one representative flow per Story and reserve combined regression for the delivery gate. Separate code review, unit tests, integration/browser checks, and user/device validation. Reject `PASS` claims backed only by code reading, an older SHA, skipped CI steps, or non-equivalent checks (such as HTTP checks claimed as offline `file://` proof). Mark unexecuted checks explicitly as `NOT RUN` or `BLOCKED`.
5. **Classify findings by consequence.** Distinguish documented blockers and broken contracts from assumptions, style preferences, or low-risk follow-ups. Cite exact file paths, lines, requirement IDs, or commands for every material finding.

## Report concisely

Record the review in the existing plan, brief, or PR:
- **Material reviewed:** exact candidate/SHA or document revision and reviewer independence status.
- **Verdict:**
  - Plan review: **feasible**, **needs adjustment**, or **requires an owner decision**.
  - Candidate/PR review: **ready**, **needs adjustment**, or **blocked**.
- **Material findings:** location, evidence, affected requirement/risk, and concrete required fix.
- **Verification gaps:** explicit `NOT RUN` / `BLOCKED` checks and what remains unverified.
- **Next action:** one concrete step and who owns it (coordinator within mandate vs. product owner decision).
