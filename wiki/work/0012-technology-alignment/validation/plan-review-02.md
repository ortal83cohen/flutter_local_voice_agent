# Plan review — round 02

- Work item: 0012-technology-alignment
- Reviewed artifacts: `01-plan.md`, `02-criteria.md` and `03-tasks.md`
- Reviewer: Independent confirmation validator
- Date: 2026-12-11

## Verdict

**PASS**

The revised plan covers all six criteria. AC-005 now has separate, testable rejection conditions for the two inputs that determine native compatibility.

## Verification performed

I located the source of the expected header identity, both checks and their two independent negative cases.

```text
$ rg -n -o 'committed digest[^.]*|Validate that digest[^.]*|Exercise a wrong header[^.]*|Exercise a matching header[^.]*' wiki/work/0012-technology-alignment/01-plan.md
13:committed digest of the official tagged header keyed by release, initially for Sherpa 2
13:Validate that digest before compilation and independently verify the linked runtime's reported release before model construction
23:Exercise a wrong header with an otherwise valid candidate selection
23:Exercise a matching header paired with the wrong linked runtime before constructing models
```

I inspected the actual runtime query and its position relative to detector construction.

```text
$ rg -n 'SherpaOnnxGetVersionStr|SherpaOnnxCreateVoiceActivityDetector' native/src/flva.cpp
84:    if (std::string(SherpaOnnxGetVersionStr()) != "1.12.14") { *error = "unsupportedProfile"; return false; }
100:    vad_ = SherpaOnnxCreateVoiceActivityDetector(&vad, 21.0f);
```

I checked criterion ownership in the task list.

```text
$ rg -n -o 'AC-[0-9]{3}' wiki/work/0012-technology-alignment/03-tasks.md
3:AC-001
3:AC-002
4:AC-003
4:AC-004
5:AC-005
5:AC-006
6:AC-001
6:AC-006
```

## Criterion coverage

| Criteria | Plan evidence | Assessment |
|---|---|---|
| AC-001, AC-002 | `01-plan.md:21`, `02-criteria.md:3`, `02-criteria.md:4` | Both exact Flutter versions exercise the package and provisioned Android example. Baseline failures and the minimum-SDK job name are specified. |
| AC-003, AC-004 | `01-plan.md:11`, `01-plan.md:22`, `02-criteria.md:5`, `02-criteria.md:6` | Verified inputs, atomic publication, retry and conflict behavior, original symlink preservation and the published-package exercise have explicit outcomes. |
| AC-005 | `01-plan.md:13`, `01-plan.md:23`, `02-criteria.md:7` | SHA-256 binds the supplied header to the registered tagged release. The runtime query checks the loaded library independently. Both mixed pairs are covered, as are the default guard, isolated candidate output and genuine compact-pack comparison. |
| AC-006 | `01-plan.md:24`, `01-plan.md:32`, `01-plan.md:36`, `02-criteria.md:8` | Integration owns distribution and API preservation, operator instructions, full checks and the record of outstanding platform evidence. |

## Findings

None.

## Recurrence check

Round 01 F-001 is resolved in the plan. A wrong header with the correct runtime must fail before compilation. A correct header with the wrong runtime must fail before model construction. Implementation evidence for those cases belongs to the verification phase.

- Previous round: `validation/plan-review-01.md`
- Recurring findings: none
- Oscillating: no
