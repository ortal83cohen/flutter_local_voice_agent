# Technology alignment research

The comparison uses the published package version 0.1.7 and the October 2, 2026 main revision afa97e3. The previous work item completed the example conversation indicators. Native deployment and engine qualification gaps remain recorded in work item 0002. [Published versions](https://pub.dev/packages/flutter_local_voice_agent/versions) · [Last example work](../0011-example-conversation-activity/STATE.yaml) · [Native qualification state](../0002-native-offline-pipeline/STATE.yaml)

| Question | Finding and decision |
| --- | --- |
| Which SDK and Android changes are required? | Exact Flutter 3.47.0 completed all seven package stages. Exact Flutter 3.50.2 reported two Material import deprecations under fatal analysis and separately rejected AGP 9.1.0. The official standalone Material package at 1.11.1 passed analysis and 49 example tests on both SDKs in a disposable copy. Update both AGP pins and the example Kotlin pin, migrate the example imports, and exercise both SDKs in checks. [Toolchain research](research/flutter-toolchain.md) |
| What can a clean Apple consumer prepare today? | The verified 0.1.7 archive contains source and Apple manifests but excludes the native binaries and provisioner. The official pinned archives were verified independently. Direct iOS provisioning failed on the second run at unchanged framework symlinks. Both published SwiftPM manifests reject their external source target path. A disposable in-root layout resolved both manifests in SwiftPM, and a native macOS executable required the provisioned dylibs inside its bundle to launch. Provide a repeatable, app-owned preparation path using existing CocoaPods paths. Independent Flutter/Xcode integration of any SwiftPM change remains open. [Apple distribution research](research/apple-distribution.md) |
| Can the speech runtime and model pins move together? | The official 2.0.4 macOS binaries use bundled ONNX Runtime 1.28.2 and require the matching changed Sherpa C structs. A temporary candidate build and the stock engine each completed the same compact-pack host smoke and 24 further real-engine checks. With Silero 6.3, both completed the one-WAV smoke. Implement an isolated qualification entry point using the existing harness and preserve released runtime and model selection until there is platform and corpus evidence. [Speech runtime research](research/speech-runtime.md) |

## Baseline excerpts

Flutter 3.47.0 with Dart 3.13.0 ran the repository check entry point.

```text
Stage 1 passed: wiki lint
Stage 2 passed: dependencies
Stage 3 passed: format
Stage 4 passed: analysis
00:04 +99: All tests passed!
00:01 +49: All tests passed!
Stage 5 passed: tests
Package has 0 warnings.
Stage 6 passed: package dry run
Stage 7 passed: release helper tests
```

Flutter 3.50.2 with Dart 3.14.2 reached strict analysis and separately attempted the arm64 example APK.

```text
info - example/lib/main.dart:3:1 - 'package:flutter/material.dart' is deprecated and shouldn't be used.
info - example/test/voice_screen_test.dart:1:1 - 'package:flutter/material.dart' is deprecated and shouldn't be used.
2 issues found.
Error: Your project's Android Gradle Plugin version (Android Gradle Plugin version 9.1.0) is lower than Flutter's minimum supported version of Android Gradle Plugin version 9.1.1.
Gradle task assembleDebug failed with exit code 1
```

## Unresolved

- [UNRESOLVED: Post-change Android builds and clean hosted check execution on the two SDKs; consumer use with alternate Gradle and built-in Kotlin configurations.]
- [UNRESOLVED: Fresh Flutter iOS and macOS compile and launch in Xcode, both package managers, macOS embedding in the actual Runner, and physical audio.]
- [UNRESOLVED: Sherpa candidate builds and real audio on remaining native platforms and Web, standard/VCTK pack parity, comparative Silero latency and false positives, and any distribution approval.]
