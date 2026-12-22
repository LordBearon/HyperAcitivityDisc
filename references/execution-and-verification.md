# Execution and verification without repeated environment attempts

Use this profile when a task requires repository access, formatting, builds, CI, or browser checks. The client's current tool and safety instructions take precedence over the examples here. This profile does not change requirements, the mandate, or acceptance boundaries.

## Select an execution path before the first attempt

1. Check the repository, candidate, and existing changes. Distinguish access through a connected account from terminal authentication. A working GitHub tool does not mean that git clone is authenticated.
2. Read the current environment's instructions for the action required. Use an existing checkout or connected service when sufficient. Reuse available tools and dependencies.
3. Check where the files and browser run before starting a server. Do not treat localhost as a shared address between different environments.
4. Use the environment's prescribed preview mechanism. If the current environment explicitly specifies sites-preview, use that path and the exact returned URL. Do not start a parallel Python or Node server or install a fallback browser for the same check.
5. Attempt local file opening only where the protocol is supported. If the tool prohibits file://, follow its stop rule. Report local offline opening as not run. Use another check path only if current instructions permit it; HTTP rendering is a different check and does not prove local offline execution.

## Handle errors according to cause

Read the error message before the next attempt. Distinguish authentication errors, explicit policy prohibitions, missing capabilities, temporary service disruptions, and project errors.

- For a policy prohibition: stop the prohibited action. Do not change technology or surface to bypass the prohibition.
- For missing authentication or capability: use an already permitted path that actually supports the task. Do not repeat the same failed access attempt.
- For a temporary error: make at most one retry when the tool's instructions permit it. Follow a stricter limit if one exists.
- For a project error: correct the cause with the appropriate code owner and rerun the relevant check.
- For an uncertain cause: perform a targeted check that distinguishes the possible causes. Do not repeat installations, URL variants, or server starts without new evidence.

Record the working path and known limitations in the existing PR RESUME when the task needs to be resumed. Validity applies to the observed environment; check again when the environment or capabilities change.

## Consolidate checks before push

Let the user task and acceptance criteria drive the selection of checks and completion marking according to [method specification v0.6.4](../docs/AI-driven_krav-_och_leveransstyrning_v0.6.4.md) and `matrix/`. This profile owns execution paths and consolidation of checks; `matrix/` and `tools/work.py` own what the checks need to demonstrate. For documentation changes, test the effect of the instruction with representative cases; do not run product user journeys solely for a text change.

1. Complete a coherent change. Run the project's formatter on all affected files, including tests and instructions covered by the formatter.
2. Run the project's mandatory checks after formatting and before push. Do not run independent checks in parallel when they modify or read the same generated files.
3. Push one consolidated candidate within the mandate after available checks. State which checks remain in CI. Avoid a series of file-specific formatting commits that start CI before the other files are complete.
4. If local execution is unavailable, report the gap and use available CI for a consolidated candidate within the mandate. Do not claim checks have passed before results are available. Do not create a temporary workflow that writes formatting changes back without a concrete need.
5. When CI fails, read the first failed step and its log. Correct the cause; do not change the requirement or check to obtain a passing result. Tie the final result to the exact SHA. A skipped step is not run.

## Report the scope of checks

State the candidate, environment, check method, and actual result in the existing delivery record. Distinguish code review, automated tests, actual browser interaction, and the user's device checks.

An iframe with mobile width is a viewport check. Enlarged root text is a text enlargement check. Neither proves physical touch or browser page zoom. A self-contained HTML build proves packaging; local offline functionality requires execution without a server and network.

Record the user's supplementary checks as user-reported. Record explicit acceptance for the delivered candidate without claiming that the agent performed the checks. Acceptance does not automatically authorize merge or release.

## Checks for skills

Use an executable check when a skill repeatedly produces an artifact with clear, measurable acceptance criteria. Reuse the project's existing checks. Specify when the skill runs the check, which artifact it reads, and what the agent does if it fails. Include any local resources in the skill's distribution package.

- **Check the deliverable.** Read the actual artifact. Map each rule to the criterion it covers. Distinguish failed criteria from warnings and reported measurements. Identify the failure and rerun the check after correcting it. Test the check with a valid artifact and at least one known defect that it must reject.
- **Run mandatory checks where the requirement is enforced.** Run them in the export flow or CI as part of the existing verification step. The skill's instructions help the agent select the check. The workflow determines whether failure blocks delivery.
- **Evaluate the skill when its behavior changes.** Test whether the skill activates for relevant tasks, stays inactive for out-of-scope tasks, and produces the intended result. When useful, compare the same task with and without the skill under identical conditions. Follow the [upstream evaluation procedure](https://github.com/LordBearon/LordBearon-DevToolbox/blob/436ebc0943b5323a883b3f3c2ff89063a0193f8c/evaluations/evaluation-guide.md#evaluation-procedure-active-guidance) and use clear grading criteria for outcomes that require judgment.
- **Report coverage.** A passing result covers the rules that ran on the candidate. If the environment cannot run the check, use a permitted alternative or mark the check as not run in the existing delivery record.

For example, a SCORM checker can open an exported package and verify that it contains the launch file referenced by the manifest. The checker must reject a package that lacks the launch file. Verify import and playback in a specific LMS separately when the acceptance criteria require them.

See [OpenAI Developers](https://developers.openai.com/blog/eval-skills) for more on evaluations that use executable checks and grading criteria.

## Cases for a changed profile

Exercise the following cases in the text review. For an execution claim, also use an actual environment and log; this table is not a test engine.

| Case | Expected action |
| --- | --- |
| The GitHub account works, but terminal clone lacks authentication | Use connected repository access within its capabilities. Do not repeat clone. |
| The current environment prescribes a managed preview | Use it directly. Do not start a parallel server. |
| file:// is explicitly denied | Stop file opening and report the gap. Do not claim that the HTTP check replaces it. |
| Three changed files have formatting errors | Format all affected files, run the project's checks, and push a consolidated candidate. |
| Local execution is unavailable, CI is available | Push a consolidated candidate within the mandate. Report local NOT RUN and await CI. |
| CI stops at formatting | Read the formatting log. Tests and builds after the stop are not run. |
| A permitted check path encounters a temporary error | Make at most one permitted retry and assess the outcome. |
| RESUME states a working path, but the environment has changed | Check new capabilities before reusing the path. |
| The user confirms outstanding device checks and full acceptance | Record user-reported checks and acceptance. Do not merge without a mandate. |
| All unit tests pass, but the user cannot complete the task | Report the feature as incomplete. Correct and test the coherent task. |
| A low-risk feature affects multiple files and tasks | Group a working candidate and its relevant checks. Do not create delivery stops for each partial check. |
| The reference fixture is preserved, but dragging is missing in the new editor | The fixture check does not prove the behavior. Reconcile scope and test dragging in the running product. |
| A previous functional check applies to an old candidate or another environment | Reuse only valid evidence within its scope. Rerun affected checks when the change or project requirement demands it. |
| A skill repeatedly produces packages with a measurable export criterion | Check the exported file. Test a valid file and a known defect. Run a mandatory check in the export flow or CI when failure must block delivery. |
| A skill advises on UI choices and its activation conditions have changed | Test tasks within and outside the skill's scope. Assess response quality against clear criteria. |
