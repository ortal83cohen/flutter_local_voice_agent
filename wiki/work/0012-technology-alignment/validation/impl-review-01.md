# Implementation review — round 01

- Work item: 0012-technology-alignment
- Reviewed artifact: implementation diff against `afa97e3`, SHA-256 `b803d780c2d87eb233529b234d0c24e40a55a28dc4f817da31db1d00753a00d6`
- Reviewer: independent implementation validator
- Date: 2026-12-11

## Verdict

**FAIL.** The offline preparation command accepted two invalid versions of the published source layout. One fails native compilation and the other has no Flutter plugin registration.

## Verification performed

I tested the changed example in separate, already-resolved snapshots using each exact SDK. I also ran strict analysis on the original example using 3.50.2. Selected output follows.

```text
$ dart analyze --fatal-infos --fatal-warnings .   # changed example, Flutter 3.47.0
No issues found!
$ flutter test --no-pub --reporter expanded
00:02 +49: All tests passed!
$ dart analyze --fatal-infos --fatal-warnings .   # changed example, Flutter 3.50.2
No issues found!
$ flutter test --no-pub --reporter expanded
00:02 +49: All tests passed!
$ dart analyze --fatal-infos --fatal-warnings .   # original example, Flutter 3.50.2
   info - lib/main.dart:3:1 - 'package:flutter/material.dart' is deprecated and shouldn't be used.
   info - test/voice_screen_test.dart:1:1 - 'package:flutter/material.dart' is deprecated and shouldn't be used.
2 issues found.
```

I inspected the actual APK entries, nonzero sizes and ELF machine bytes, and exercised the missing-entry failure in an empty ZIP. Both APKs gave the following output. I inspected the original Android failure in the build log. I did not repeat the Gradle builds or exercise GitHub-hosted CI.

```text
$ python3   # ZipFile.getinfo and read the first 20 bytes, ELF e_machine 183
libflva.so 189032 ELF AArch64
libsherpa-onnx-c-api.so 4714352 ELF AArch64
libonnxruntime.so 15988224 ELF AArch64
"There is no item named 'lib/arm64-v8a/libflva.so' in the archive"
$ rg '9.1.0.*lower than' /private/tmp/flva-0012-baseline-android.log
   > Error: Your project's Android Gradle Plugin version (Android Gradle Plugin version 9.1.0) is lower than Flutter's minimum supported version of Android Gradle Plugin version 9.1.1. Please upgrade your Android Gradle Plugin version.
```

The independent Apple probe used both official runtimes with the published 0.1.7 source digest documented in the operator recipe, an empty dedicated pub cache and a new destination. It also tried the two independently mutated source archives named under Findings. The first mutation physically removed a file. The second removed only the manifest's Flutter plugin section. Each mutation was given its own correct source hash and the official macOS runtime.

```text
$ python3 /private/tmp/flva-review-0012.Tdw2OTmV/apple_review.py
Prepared Apple dependency at /private/tmp/flva-review-0012.Tdw2OTmV/incomplete exit 0
Omitted native/src/resampler.h: prepared True missing header True
Prepared Apple dependency at /private/tmp/flva-review-0012.Tdw2OTmV/good exit 0
prepare_apple_consumer.py: Package archive SHA-256 mismatch exit 1
Reused Apple dependency at /private/tmp/flva-review-0012.Tdw2OTmV/good exit 0
same symlink inode True target sherpa-onnx.a optional retained True pub cache entries 0
$ clang++ -fsyntax-only -std=c++17 -I "$incomplete/native/include" "$incomplete/native/src/flva.cpp"
flva.cpp:4:10: fatal error: 'resampler.h' file not found
$ python3 tool/prepare_apple_consumer.py --package-archive "$review/nonplugin.tar.gz" --package-sha256 dfabe01b8e61f4f2a7ca34df530da9b9f8fcfeb59f64ddcde4196a1df144392f --macos-archive "$archives/macos.tar.bz2" --destination "$review/nonplugin"
Prepared Apple dependency at /private/tmp/flva-review-0012.Tdw2OTmV/nonplugin
exit 0
$ python3 tool/test_provision_runtime.py
Ran 3 tests in 0.450s
OK
$ python3 tool/test_prepare_apple_consumer.py
Ran 9 tests in 0.690s
OK
$ python3 tool/test_native_candidate.py
Ran 5 tests in 0.524s
OK
```

I ran the real engine using the reviewed runner, candidate header, compact models and PCM fixture, including the candidate-header/baseline-runtime negative. The ordinary baseline runner from the separate verification snapshot was byte-identical to the reviewed runner. The same nine input paths went into each invocation. Selected output follows.

```text
$ python3 /private/tmp/flva-review-0012.Tdw2OTmV/native_review.py
candidate exit 0 ['Verified candidate header SHA-256 584fab7e0a2e5efc2655fcf181f5949bf2fb506fbec0994c042cdf57b3ed277b for Sherpa 2.0.4', 'PASS real_engine_smoke', 'PASSED 24 checks', 'PASS real_engine_failures']
wrong-linked exit 1 ['Verified candidate header SHA-256 584fab7e0a2e5efc2655fcf181f5949bf2fb506fbec0994c042cdf57b3ed277b for Sherpa 2.0.4', 'sherpa runtime version mismatch: expected 2.0.4, loaded 1.12.14', 'create: unsupportedProfile']
baseline exit 0 ['PASS real_engine_smoke', 'PASSED 24 checks', 'PASS real_engine_failures']
```

I compared the production release URL and archive mapping with Git HEAD, checked protected source paths, ran the wiki linter, and read the complete check summaries in both on-disk SDK logs. The full suites were recorded by the coordinator. This round independently repeated the focused checks above.

```text
$ git diff HEAD -- pubspec.yaml lib native/include assets example/lib/src .github/workflows/release.yml .github/workflows/publish.yml .pubignore | wc -l
       0
$ python3   # compare ASSETS and RELEASE_URL from the two Python ASTs
runtime release and archive pins identical: True
candidate release in production pin mapping: False
$ python3 tool/lint_wiki.py
lint_wiki: clean (0 warning(s)).
$ python3   # extract stage numbers and result lines from both final logs
347 [1, 2, 3, 4, 5, 6, 7] ['00:04 +99: All tests passed!', '00:01 +49: All tests passed!', 'Package has 0 warnings.']
350 [1, 2, 3, 4, 5, 6, 7] ['00:04 +99: All tests passed!', '00:01 +49: All tests passed!', 'Package has 0 warnings.']
```

## Per-criterion results

| Criterion | Result | Evidence | Negative case exercised |
|---|---|---|---|
| AC-001 | PASS | `example/pubspec.yaml:13` and `:20`, `example/lib/main.dart:4`, `example/test/voice_screen_test.dart:6`. Both exact SDKs passed strict example analysis and all 49 example tests. Full-suite records include each package suite. | Original 3.50.2 example failed strict analysis on both old imports. |
| AC-002 | PASS | `android/build.gradle:6`, `example/android/settings.gradle.kts:22`, `example/android/gradle/wrapper/gradle-wrapper.properties:5`, `.github/workflows/checks.yml:16` and `:38`. Both real APKs contain all three arm64 ELF libraries. | Missing native entry raised KeyError. The original AGP rejection is in the recorded build log. |
| AC-003 | FAIL | `tool/prepare_apple_consumer.py:20`, `:38`, `:196`. Original inputs prepared and reused, and a bad source checksum was refused without touching the empty pub cache. | Both missing-source and missing-registration inputs produced a published destination. F-001 and F-002. |
| AC-004 | PASS | `tool/provision_runtime.py:87`, `tool/test_provision_runtime.py:167`, `doc/apple-consumer-setup.md:44`. Two independent official iOS reprovisions preserved the symlink inode and the optional input. | Provisioning suite rejected a conflicting symlink and corrupt archive. CocoaPods, Xcode integration and signing are explicitly outstanding. |
| AC-005 | PASS | `tool/test_native.py:70`, `:86`, `:97`, `native/src/flva.cpp:40` and `:94`. Both releases ran smoke and failure tests with identical host assets. | Missing flags and wrong header were rejected before compilation. The correct header with the wrong runtime separately failed the loaded-version check. Only the compact host pack was exercised. |
| AC-006 | PASS | `tool/provision_runtime.py:13`, `wiki/work/0012-technology-alignment/04-verification.md:87`, `:117`, `:151`, `:182`, `:187`. Existing public code, asset paths, pins and release workflows are preserved in the diff. Both operator documents exist. | The candidate version is absent from production pins. Cross-platform speech, browser microphone and fresh Apple build/signing remain unverified. |

## Findings

### F-001 — Source archive missing a required native header was published

- Severity: BLOCKER
- Criterion: AC-003
- Location: `tool/prepare_apple_consumer.py:20`, `native/src/flva.cpp:4`, `macos/Classes/NativeCore.mm:2`
- The source completeness check validates the translation unit but accepts a package missing its mandatory local header. The emitted tree fails the independent compilation above. Reproduction archive `/private/tmp/flva-review-0012.Tdw2OTmV/incomplete.tar.gz`, SHA-256 `861bad5f589fca19cb26948f198fdced03dfdefb60ae080a2409ea29d410a23b`.

### F-002 — A regular Dart package was accepted as an Apple plugin

- Severity: BLOCKER
- Criterion: AC-003
- Location: `tool/prepare_apple_consumer.py:38`, `tool/prepare_apple_consumer.py:58`
- The package identity check reads the top-level name and version. The platform check reads filenames. A source tree with the entire Flutter plugin registration removed satisfies both checks and is published with a receipt, although its pubspec declares no native plugin. Reproduction archive `/private/tmp/flva-review-0012.Tdw2OTmV/nonplugin.tar.gz`, SHA-256 `dfabe01b8e61f4f2a7ca34df530da9b9f8fcfeb59f64ddcde4196a1df144392f`.

## Recurrence check

First implementation round. Neither finding repeats the earlier plan finding about candidate-header verification. The wrong-header fixture exercises that earlier risk.

## Routing

F-001 and F-002 are implementation defects in the Apple preparation command.
