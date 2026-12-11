# Research review — round 01

- Work item: 0012-technology-alignment
- Reviewed artifacts: `00-research.md` and the three reports in `research/`, against `02-criteria.md`
- Reviewer: independent research validator
- Date: 2026-12-11

## Verdict

**PASS**

The reported baseline incompatibilities, missing Apple distribution inputs and staged speech-engine evidence support the selected work. The research identifies the device, browser and Xcode checks that remain open. One version-selection detail lacks context.

## Verification performed

I checked the repository tag, both Swift target paths and the production version guard.

```text
$ git show -s --format='%H %cs %D' afa97e3
afa97e33c426bdc0c9b78f17e9e54cc6414e8df4 2026-10-02 HEAD -> main, tag: v0.1.7, origin/main, origin/HEAD
$ rg -n 'path: "../Classes"|1.12.14' ios/flutter_local_voice_agent/Package.swift macos/flutter_local_voice_agent/Package.swift native/src/flva.cpp
ios/flutter_local_voice_agent/Package.swift:63:            path: "../Classes",
macos/flutter_local_voice_agent/Package.swift:52:            path: "../Classes",
native/src/flva.cpp:84:    if (std::string(SherpaOnnxGetVersionStr()) != "1.12.14") { *error = "unsupportedProfile"; return false; }
```

I independently hashed the retained source and runtime archives and counted relevant entries in the pub archive.

```text
$ cd /private/tmp/flva-apple-research.WHeV3n3N
$ shasum -a 256 pub.tar.gz ios.tar.bz2 macos.tar.bz2
028d06328c8e34dbbe54b3d0ab6e15c9dc3f468a011c6ce1b5b4173aa7c22bf2  pub.tar.gz
ce886f4d143f66e29606ee28604851247c3333fb0a94209ca248bc235751701f  ios.tar.bz2
7e0f7bec6b7a428e7594385f62ebb5c3fc9fadc863a12005302bfd67a45ee413  macos.tar.bz2
$ python3 -c 'import tarfile; a=tarfile.open("pub.tar.gz"); names=[n.removeprefix("./") for n in a.getnames()]; print("Swift manifests:", sum(n.endswith("Package.swift") for n in names)); print("Native Apple libraries or tool entries:", sum(n.startswith(("ios/Frameworks/", "tool/")) or n.endswith(".dylib") for n in names))'
Swift manifests: 2
Native Apple libraries or tool entries: 0
$ shasum -a 256 /private/tmp/flva-sherpa-v204-osx.tar.bz2
b1bc569a86bedb086561a3545eade4516387938b76c5ad28bbff092e61812e2a  /private/tmp/flva-sherpa-v204-osx.tar.bz2
```

I checked the baseline and candidate logs and fixture digests. These commands inspect the earlier runs.

```text
$ cd /private/tmp/flva-speech-0012
$ rg 'PASSED 24 checks' baseline-real_engine_failures.log candidate-real_engine_failures.log
baseline-real_engine_failures.log:PASSED 24 checks
candidate-real_engine_failures.log:PASSED 24 checks
$ shasum -a 256 silero-v6.3.onnx pcm16k.wav
f6f4407b41e05e277e7f5cfd9b9ae957b1dfe763c6076a934734c0b448e09b31  silero-v6.3.onnx
6bc58a4efdf20daac252b6b1502632601a71efe0308f6757dc1eda34891a7e4f  pcm16k.wav
```

The release-specific Flutter Android guide confirms the AGP and Gradle minimums. The Sherpa release page identifies the candidate tag and its changes, including the Supertonic cancellation fix. Neither source establishes app-level device behavior. [Flutter Android build minimums](https://docs.flutter.dev/release/breaking-changes/android-build-tool-minimum-versions) · [Sherpa 2.0.4 release](https://github.com/k2-fsa/sherpa-onnx/releases/tag/v2.0.4)

## Findings

### F-001 — The selected Material version lacks release context

- Severity: NIT
- Location: `wiki/work/0012-technology-alignment/research/flutter-toolchain.md:44`
- Criterion affected: none
- Observation: The selected 1.11.1 has recorded exact-SDK test evidence. The report omits the current 1.13.0 alternative. Its tagged manifest declares the same SDK floors and its changelog includes fixes for dropdowns used by the example. Compatibility of 1.13.0 with this example is [UNVERIFIED]. [Published versions](https://pub.dev/packages/material_ui/versions) · [Tagged 1.13.0 manifest](https://raw.githubusercontent.com/flutter/packages/material_ui-v1.13.0/packages/material_ui/pubspec.yaml) · [Flutter Material changelog](https://pub.dev/packages/material_ui/changelog#1130)
- Why it matters: A reader can confirm the tested pin but cannot tell from the report why the newer release was deferred.

## Recurrence check

- Previous round: none — first round
- Recurring findings: none
- Oscillating: no

## Routing

| Finding | Belongs to phase |
|---|---|
| F-001 | Research |
