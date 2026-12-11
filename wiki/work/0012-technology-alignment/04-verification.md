# Technology alignment verification

## Flutter and Android

The exact SDKs were Flutter 3.47.0 with Dart 3.13.0 and Flutter 3.50.2 with Dart 3.14.2. The prior 3.50.2 checkout rejected the two old Material imports during strict analysis and AGP 9.1.0 during the Android build. The new GitHub package matrix preserves the displayed minimum-SDK name. The host Android tests used JDK 21. The workflow defines JDK 17 for its hosted Android jobs.

```text
$ flutter pub get --offline
+ material_ui 1.11.1
$ flutter analyze --no-pub --fatal-infos --fatal-warnings
No issues found!
$ flutter test --no-pub --reporter expanded
00:01 +49: All tests passed!
```

All three outputs were reproduced on each exact SDK. For each of the isolated examples, the APK command and exact packaging step produced the following output.

```text
$ flutter build apk --debug --target-platform android-arm64 --no-pub
✓ Built build/app/outputs/flutter-apk/app-debug.apk
lib/arm64-v8a/libflva.so: 189032 bytes
lib/arm64-v8a/libsherpa-onnx-c-api.so: 4714352 bytes
lib/arm64-v8a/libonnxruntime.so: 15988224 bytes
```

Both APKs returned exit 0 from Android Build Tools 36.0.0 `zipalign -c -P 16 4`. Applying the exact CI ZIP inspection to a fixture without the ONNX Runtime entry failed with `KeyError: "There is no item named 'lib/arm64-v8a/libonnxruntime.so' in the archive"`.

A fresh Flutter 3.47.0 Android template using the provisioned local package and the documented app minimum API 26 also built.

```text
$ flutter build apk --debug --target-platform android-arm64
Running Gradle task 'assembleDebug'...                             60.9s
✓ Built build/app/outputs/flutter-apk/app-debug.apk
lib/arm64-v8a/libflva.so
lib/arm64-v8a/libonnxruntime.so
lib/arm64-v8a/libsherpa-onnx-c-api.so
```

A fresh API 35 arm64 emulator with the Android 16 KiB page-size system image installed and launched the Flutter 3.50.2 example. The plugin loads its native bridge during registration.

```text
$ adb -s emulator-5566 shell getconf PAGE_SIZE
16384
$ adb -s emulator-5566 install <Flutter 3.50.2 debug APK>
Performing Streamed Install
Success
$ adb -s emulator-5566 shell am start -W -n dev.localvoice.flutter_local_voice_agent_example/.MainActivity
Status: ok
LaunchState: COLD
Activity: dev.localvoice.flutter_local_voice_agent_example/.MainActivity
Complete
UI hierchary dumped to: /sdcard/flva-probe.xml
Local voice
Choose a voice for this device
Download and prepare
```

Running the updated example on headless Chrome with Flutter 3.50.2 and issuing the interactive hot reload returned `Reloaded application in 194ms.` A separate hot restart reported `Trying to render a disposed EngineFlutterView.` and completed. The unchanged main revision on the identical SDK reproduced the assertion and completed restart. These runs verified example startup and hot reload. Browser microphone, native audio inference on the emulator, and physical-device behavior remain open.

## Apple package preparation

The published 0.1.7 source and official pinned runtime archives were prepared together using Python 3.12.2. The operator recipe contains the explicit archive arguments and source hash. The destination was a fresh temporary app-owned directory. A dedicated empty pub cache remained empty.

```text
ios: verified SHA-256 ce886f4d143f66e29606ee28604851247c3333fb0a94209ca248bc235751701f
macos: verified SHA-256 7e0f7bec6b7a428e7594385f62ebb5c3fc9fadc863a12005302bfd67a45ee413
Prepared Apple dependency at /private/tmp/flva-apple-official.6QL5WH/plugin
Reused Apple dependency at /private/tmp/flva-apple-official.6QL5WH/plugin
prepare_apple_consumer.py: Package archive SHA-256 mismatch
Wrong package SHA-256 exit=1
prepare_apple_consumer.py: ios runtime archive SHA-256 mismatch
Truncated runtime exit=1
Reused Apple dependency at /private/tmp/flva-apple-official.6QL5WH/plugin
PUB_CACHE remains empty.
```

The same content receipt survived identical reuse and both failed inputs. The original CLI accepted the official iOS archive twice against that prepared tree.

```text
$ python3 tool/provision_runtime.py ios --archive <pinned iOS archive> --root <prepared package>
ios: verified SHA-256 ce886f4d143f66e29606ee28604851247c3333fb0a94209ca248bc235751701f
Provisioned build inputs. Distribution notice review remains required.
Sherpa iOS device symlink inode 448063922 -> 448063922 and link target sherpa-onnx.a
optional input
```

Python 3.12.2 independently ran the provisioning suites with `Ran 3 tests in 0.286s`, `Ran 9 tests in 0.846s` and `OK` for both. They cover invalid inputs and conflicts, unchanged existing output, and concurrent identical publication. Xcode and CocoaPods build verification could not execute on this host. The Xcode response was `tool 'xcodebuild' requires Xcode, but active developer directory '/Library/Developer/CommandLineTools' is a command line tools instance`. CocoaPods reported `Could not find 'ffi' (>= 1.15.0)`. The published SwiftPM manifest and macOS embedding findings remain separate from successful package preparation. [Apple operator recipe](../../../doc/apple-consumer-setup.md) · [Research evidence](research/apple-distribution.md)

A new Flutter 3.50.2 iOS and macOS app resolved the prepared package offline. The separate temporary pub cache was seeded only for dependency resolution after archive preparation had finished. Its generated plugin metadata recorded the prepared package as a native dependency for both platforms.

```text
$ flutter pub get --offline
+ flutter_local_voice_agent 0.1.7 from path .local/dependencies/flutter_local_voice_agent-0.1.7
Changed 12 dependencies!
SwiftPM enabled: {'ios': False, 'macos': False}
```

## Native speech qualification

The baseline used the production Sherpa 1.12.14 macOS libraries and the repository header. The candidate used the official Sherpa 2.0.4 macOS libraries, their bundled ONNX Runtime 1.28.2, and the tagged header. Both used the same verified compact LJS model files and pinned mono WAV. Both host commands requested UBSan and ran the existing smoke and failure executables.

```text
$ python3 tool/test_native.py --ubsan --runtime <1.12.14 lib directory> --assets <same nine files>
PASS real_engine_smoke
PASSED 24 checks
PASS real_engine_failures

$ python3 tool/test_native.py --ubsan --runtime <2.0.4 lib directory> --assets <same nine files> --candidate-version 2.0.4 --candidate-header <tagged c-api.h>
Verified candidate header SHA-256 584fab7e0a2e5efc2655fcf181f5949bf2fb506fbec0994c042cdf57b3ed277b for Sherpa 2.0.4
PASS real_engine_smoke
PASSED 24 checks
PASS real_engine_failures
```

Substituting the production header produced `candidate header SHA-256 mismatch for Sherpa 2.0.4` before compilation. Keeping the correct candidate header and linking the baseline dylib reached the runtime guard and returned `sherpa runtime version mismatch: expected 2.0.4, loaded 1.12.14` and `create: unsupportedProfile`.

The LJS-only smoke skipped the VCTK nonzero speaker selection. The candidate header also warned that the current TTS callback API is deprecated. The ASR transcript and playback state progression matched for this input. The original inference workflow and model pins remain the production selection. Comparative latency, resource and acoustic testing, other packs and platforms, and real model use in the browser need separate evidence. [Native operator instructions](../../../doc/testing.md#native) · [Candidate asset evidence](research/speech-runtime.md)

## Full package checks

Each command ran from its own source snapshot and exited 0. The output below records every stage and the test suite summaries. Negative archive diagnostics in Stage 5 were deliberate fixture cases.

### Flutter 3.47.0 and Dart 3.13.0

```text
$ sh tool/check.sh
lint_wiki: clean (0 warning(s)).
Stage 1 passed: wiki lint
Stage 2 passed: dependencies
Formatted 57 files (0 changed) in 0.17 seconds.
Stage 3 passed: format
No issues found!
No issues found!
Stage 4 passed: analysis
00:04 +99: All tests passed!
00:01 +49: All tests passed!
Ran 3 tests in 0.308s
OK
Ran 9 tests in 0.500s
OK
Ran 5 tests in 0.386s
OK
PASS ring wrap/overflow/underflow/concurrency
PASS resampler partition DC attenuation upsample reset invalid capacity
PASS UTF-8 exhaustive scalars, malformed sequences, truncation and reply limits
Stage 5 passed: tests
Package has 0 warnings.
Stage 6 passed: package dry run
PASS bump patch positive case
PASS occupied pub.dev versions positive and malformed-response negative cases
Stage 7 passed: release helper tests
```

### Flutter 3.50.2 and Dart 3.14.2

```text
$ sh tool/check.sh
lint_wiki: clean (0 warning(s)).
Stage 1 passed: wiki lint
Stage 2 passed: dependencies
Formatted 57 files (0 changed) in 0.20 seconds.
Stage 3 passed: format
No issues found!
No issues found!
Stage 4 passed: analysis
00:04 +99: All tests passed!
00:01 +49: All tests passed!
Ran 3 tests in 0.356s
OK
Ran 9 tests in 0.467s
OK
Ran 5 tests in 0.437s
OK
PASS ring wrap/overflow/underflow/concurrency
PASS resampler partition DC attenuation upsample reset invalid capacity
PASS UTF-8 exhaustive scalars, malformed sequences, truncation and reply limits
Stage 5 passed: tests
Package has 0 warnings.
Stage 6 passed: package dry run
PASS bump patch positive case
PASS occupied pub.dev versions positive and malformed-response negative cases
Stage 7 passed: release helper tests
```

## Items that still need platform evidence

- GitHub-hosted CI execution, Android built-in Kotlin on a different host configuration, and physical-device audio.
- Fresh iOS and macOS Xcode builds, full CocoaPods integration, SwiftPM source packaging, macOS embedding/signing and physical-device tests.
- Cross-platform Sherpa 2.0.4 promotion, browser microphone and offline audio, Standard and VCTK parity, and a representative latency/quality corpus for Silero 6.3.

## Apple archive correction

The first independent implementation review reproduced two incomplete source archives that had correct supplied digests and incorrectly prepared. One lacked a C++ header included by the core. The other lacked native Flutter plugin registration. The revised command verifies the required core and platform headers plus the declared Apple plugin registration before provisioning or publishing. The synthetic regression suite reported `Ran 10 tests in 1.177s` and `OK` under Python 3.12.2.

The exact malformed archives from review and the genuine 0.1.7 archive were exercised again with their respective digests and the pinned Apple runtime inputs.

```text
prepare_apple_consumer.py: Expected a nonempty file: native/src/resampler.h
incomplete exit=1
incomplete destination absent
prepare_apple_consumer.py: Invalid package pubspec: expected flutter.plugin.platforms mapping
nonplugin exit=1
nonplugin destination absent
Prepared Apple dependency at /private/tmp/flva-0012-apple-confirmed.muKDkI/plugin
official initial exit=0
Reused Apple dependency at /private/tmp/flva-0012-apple-confirmed.muKDkI/plugin
official repeat exit=0
```

Both full package commands completed again after the correction. These are the final stage results.

### Final Flutter 3.47.0

```text
$ sh tool/check.sh
Stage 1 passed: wiki lint
Stage 2 passed: dependencies
Stage 3 passed: format
No issues found!
No issues found!
Stage 4 passed: analysis
00:04 +99: All tests passed!
00:01 +49: All tests passed!
Ran 3 tests in 0.312s
OK
Ran 10 tests in 0.544s
OK
Ran 5 tests in 0.388s
OK
Stage 5 passed: tests
Package has 0 warnings.
Stage 6 passed: package dry run
Stage 7 passed: release helper tests
```

### Final Flutter 3.50.2

```text
$ sh tool/check.sh
Stage 1 passed: wiki lint
Stage 2 passed: dependencies
Stage 3 passed: format
No issues found!
No issues found!
Stage 4 passed: analysis
00:05 +99: All tests passed!
00:01 +49: All tests passed!
Ran 3 tests in 0.318s
OK
Ran 10 tests in 2.509s
OK
Ran 5 tests in 0.446s
OK
Stage 5 passed: tests
Package has 0 warnings.
Stage 6 passed: package dry run
Stage 7 passed: release helper tests
```
