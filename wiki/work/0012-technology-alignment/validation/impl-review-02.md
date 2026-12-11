# Implementation review — round 02

- Work item: 0012-technology-alignment
- Reviewed artifact: delta between implementation diffs for rounds 01 and 02. Round 02 SHA-256 is `7747a38f7df43c77cf593414b4c354267f7748aff1658991460845066c5c27d5`.
- Reviewer: independent implementation confirmation validator
- Date: 2026-12-11

## Verdict

**PASS.** Both previously accepted invalid archives now fail before publication. The official 0.1.7 package prepares and reuses the same destination with both pinned Apple runtimes.

## Verification performed

I compared the two implementation diffs using `diff -u`. The delta affects the Apple preparation command and its fixtures. I reran all three Python suites. Selected output follows.

```text
$ python3 -B -m unittest discover -s tool -p 'test_prepare_apple_consumer.py' -v
test_missing_native_headers_and_registration_leave_no_destination (test_prepare_apple_consumer.PrepareAppleConsumerTest.test_missing_native_headers_and_registration_leave_no_destination) ... ok
Ran 10 tests in 2.079s

OK
$ python3 -B -m unittest discover -s tool -p 'test_provision_runtime.py'
Ran 3 tests in 1.360s

OK
$ python3 -B -m unittest discover -s tool -p 'test_native_candidate.py'
Ran 5 tests in 0.577s

OK
```

I independently recomputed the source hashes and executed the CLI with a new destination for each source and an initially empty temporary `PUB_CACHE`. The harness checked the subprocess exit code, destination existence and cache entry count after each call. The final two invocations used the same destination.

```text
$ shasum -a 256 /private/tmp/flva-review-0012.Tdw2OTmV/{incomplete,nonplugin}.tar.gz /private/tmp/flva-apple-research.WHeV3n3N/pub.tar.gz
861bad5f589fca19cb26948f198fdced03dfdefb60ae080a2409ea29d410a23b  /private/tmp/flva-review-0012.Tdw2OTmV/incomplete.tar.gz
dfabe01b8e61f4f2a7ca34df530da9b9f8fcfeb59f64ddcde4196a1df144392f  /private/tmp/flva-review-0012.Tdw2OTmV/nonplugin.tar.gz
028d06328c8e34dbbe54b3d0ab6e15c9dc3f468a011c6ce1b5b4173aa7c22bf2  /private/tmp/flva-apple-research.WHeV3n3N/pub.tar.gz
$ python3 -B tool/prepare_apple_consumer.py --package-archive /private/tmp/flva-review-0012.Tdw2OTmV/incomplete.tar.gz --package-sha256 861bad5f589fca19cb26948f198fdced03dfdefb60ae080a2409ea29d410a23b --destination /private/tmp/flva-0012-confirm.9YXrXDhl/incomplete --macos-archive /private/tmp/flva-apple-research.WHeV3n3N/macos.tar.bz2
prepare_apple_consumer.py: Expected a nonempty file: native/src/resampler.h
exit 1 destination exists False cache entries 0
$ python3 -B tool/prepare_apple_consumer.py --package-archive /private/tmp/flva-review-0012.Tdw2OTmV/nonplugin.tar.gz --package-sha256 dfabe01b8e61f4f2a7ca34df530da9b9f8fcfeb59f64ddcde4196a1df144392f --destination /private/tmp/flva-0012-confirm.9YXrXDhl/nonplugin --macos-archive /private/tmp/flva-apple-research.WHeV3n3N/macos.tar.bz2
prepare_apple_consumer.py: Invalid package pubspec: expected flutter.plugin.platforms mapping
exit 1 destination exists False cache entries 0
$ python3 -B tool/prepare_apple_consumer.py --package-archive /private/tmp/flva-apple-research.WHeV3n3N/pub.tar.gz --package-sha256 028d06328c8e34dbbe54b3d0ab6e15c9dc3f468a011c6ce1b5b4173aa7c22bf2 --destination /private/tmp/flva-0012-confirm.9YXrXDhl/official --macos-archive /private/tmp/flva-apple-research.WHeV3n3N/macos.tar.bz2 --ios-archive /private/tmp/flva-apple-research.WHeV3n3N/ios.tar.bz2
ios: verified SHA-256 ce886f4d143f66e29606ee28604851247c3333fb0a94209ca248bc235751701f
Provisioned build inputs. Distribution notice review remains required.
macos: verified SHA-256 7e0f7bec6b7a428e7594385f62ebb5c3fc9fadc863a12005302bfd67a45ee413
Provisioned build inputs. Distribution notice review remains required.
Prepared Apple dependency at /private/tmp/flva-0012-confirm.9YXrXDhl/official
exit 0 destination exists True cache entries 0
$ python3 -B tool/prepare_apple_consumer.py --package-archive /private/tmp/flva-apple-research.WHeV3n3N/pub.tar.gz --package-sha256 028d06328c8e34dbbe54b3d0ab6e15c9dc3f468a011c6ce1b5b4173aa7c22bf2 --destination /private/tmp/flva-0012-confirm.9YXrXDhl/official --macos-archive /private/tmp/flva-apple-research.WHeV3n3N/macos.tar.bz2 --ios-archive /private/tmp/flva-apple-research.WHeV3n3N/ios.tar.bz2
Reused Apple dependency at /private/tmp/flva-0012-confirm.9YXrXDhl/official
exit 0 destination exists True cache entries 0
```

## Per-criterion results

The [round 01 command transcripts and source locations](impl-review-01.md) apply to the unchanged criteria.

| Criterion | Result | Evidence | Negative case exercised |
|---|---|---|---|
| AC-001 | PASS | Round 01, AC-001. Both exact Flutter versions analyzed and tested the example. | Original imports triggered strict-analysis failures. |
| AC-002 | PASS | Round 01, AC-002. Both arm64 APKs contained all three native ELF libraries. | Original AGP rejection and missing APK entry. |
| AC-003 | PASS | `tool/prepare_apple_consumer.py:27`, `:80`, `:96` and `tool/test_prepare_apple_consumer.py:150`. Both official preparations and all ten fixture tests completed as recorded above. | Both exact round 01 failures now exit 1 without a destination. Fixtures also exercise bad digests, conflicting destinations and per-platform file and registration omissions. |
| AC-004 | PASS | Round 01, AC-004, and three provisioning fixtures above. Official iOS provisioning preserved framework links and optional inputs in round 01. | Incompatible symlink and corrupt archive. Actual Xcode integration and signing remain [UNVERIFIED]. |
| AC-005 | PASS | Round 01, AC-005. Genuine host baseline and 2.0.4 runs used the same compact inputs. Five candidate fixture tests reran above. | Missing inputs, wrong header and mismatched loaded runtime. |
| AC-006 | PASS | Round 01, AC-006. The delta is confined to the Apple preparation tool and its test. Both full SDK check transcripts and the wiki lint result are recorded in round 01. | Round 01 checked exclusion of candidate pins from production. Physical-device speech and browser microphone behavior remain [UNVERIFIED]. |

## Findings

None.

## Recurrence check

Round 01 F-001 and F-002 did not recur with the identical archived inputs.

## Routing

No blockers.
