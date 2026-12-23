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

# Optional review risk checklist

Use the project's normative §7 and review slice, not a second review procedure. Select extra probes only for concrete risks:
- Unapproved criteria changes, weakened assertions, dropped behavior or scope creep.
- Shared modules, error/recovery paths, test environment mismatch (HTTP versus file://), stale or skipped evidence.
- Unsupported PASS, invented owner approval, unjustified per-Task stop or blocker.

Record actual findings, affected IDs, exact revision and evidence in the existing PR/delivery record. Report practical gaps, not a separate gate.
