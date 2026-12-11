# Plan review — round 01

- Work item: 0012-technology-alignment
- Reviewed artifacts: `01-plan.md`, `02-criteria.md` and `03-tasks.md` in this work item
- Reviewer: Independent plan validator
- Date: 2026-12-11

## Verdict

**FAIL**

AC-005 requires the candidate C header and runtime to match. The plan checks the runtime's version but provides no independent evidence that the supplied header belongs to that release.

## Verification performed

I checked criterion coverage in the task list.

```text
$ rg -o 'AC-[0-9]{3}' wiki/work/0012-technology-alignment/03-tasks.md | sort -u
AC-001
AC-002
AC-003
AC-004
AC-005
AC-006
```

I inspected the version interface and a configuration structure exposed to native callers.

```text
$ rg -n 'SherpaOnnxGetVersionStr|#define .*VERSION|struct SherpaOnnxOfflineRecognizerConfig' native/include/c-api.h native/src/flva.cpp
native/src/flva.cpp:84:    if (std::string(SherpaOnnxGetVersionStr()) != "1.12.14") { *error = "unsupportedProfile"; return false; }
native/include/c-api.h:56:SHERPA_ONNX_API const char *SherpaOnnxGetVersionStr();
native/include/c-api.h:511:SHERPA_ONNX_API typedef struct SherpaOnnxOfflineRecognizerConfig {
```

## Criterion coverage

| Criteria | Plan evidence | Assessment |
|---|---|---|
| AC-001, AC-002 | `01-plan.md:21`, `01-plan.md:28`, `03-tasks.md:3` | Both Flutter versions have package and Android artifact checks. Rollback groups the Android pins and the Material imports with their dependency. |
| AC-003, AC-004 | `01-plan.md:11`, `01-plan.md:22`, `01-plan.md:30`, `03-tasks.md:4` | The preparation uses verified inputs, complete staging and an existing destination conflict check. Official archives and repeat provisioning are in scope. Xcode integration, SwiftPM embedding and signing require separate evidence. |
| AC-005 | `01-plan.md:13`, `01-plan.md:23`, `01-plan.md:32`, `03-tasks.md:5` | Finding F-001. The genuine host comparisons, isolated output and preservation of the production guard are otherwise covered. |
| AC-006 | `02-criteria.md:8`, `01-plan.md:24`, `01-plan.md:32`, `01-plan.md:36`, `03-tasks.md:6` | The integration task owns contract checks and the evidence record. Host smoke evidence is bounded to the chosen fixture. The criterion calls for disclosure of the remaining physical, browser and Apple checks. |

## Findings

### F-001 — The runtime version guard cannot identify the compile-time header

- Severity: BLOCKER
- Location: `wiki/work/0012-technology-alignment/01-plan.md:13`
- Criterion affected: AC-005 at `wiki/work/0012-technology-alignment/02-criteria.md:7`
- Observation: The plan requires the operator to provide a matching header and expected release. Its negative cases cover missing inputs and an incorrect runtime version. A header from another release can declare the same version function, while the correctly selected runtime returns the requested version. The plan provides no check of header identity or negative case for that combination.
- Consequence: The qualification can reach calls that pass a struct compiled from the wrong header to the runtime. In the existing code this occurs when `native/src/flva.cpp:94` constructs a VAD configuration and `native/src/flva.cpp:100` passes it across the C interface. A host smoke result cannot establish release identity.

## Recurrence check

- Previous round: none — first round
- Recurring findings: none
- Oscillating: no

## Routing

| Finding | Belongs to phase |
|---|---|
| F-001 | Plan |
