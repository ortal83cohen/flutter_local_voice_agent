# Apple consumer distribution

## Baseline

- Pub.dev serves 0.1.7 with archive SHA-256 `028d06328c8e34dbbe54b3d0ab6e15c9dc3f468a011c6ce1b5b4173aa7c22bf2`. Hashing and listing the downloaded archive confirmed both Apple manifests, both podspecs, the platform bridge sources and the common C header are present. All four descriptors were byte-identical to checkout HEAD `afa97e33c426bdc0c9b78f17e9e54cc6414e8df4` (tag `v0.1.7`). The archive has no `ios/Frameworks` entries, no macOS dylibs, and no `tool/` entries. The checkout has only `macos/libs/.gitkeep` tracked under the binary destinations. See `.pubignore:1-3,60-63`, `.gitignore:37-40`, `macos/.gitignore:1-2` and `README.md:148-167`. [Pub metadata](https://pub.dev/api/packages/flutter_local_voice_agent), [published archive](https://pub.dev/api/archives/flutter_local_voice_agent-0.1.7.tar.gz).
- iOS links the two local Sherpa and ONNX Runtime XCFrameworks in both managers. The optional LLM XCFramework is a local, opt-in build input. macOS CocoaPods explicitly checks for and vendors the two real dylibs. macOS SwiftPM links those dylibs through absolute `-L` and rpath flags with no declared binary target or copy/sign phase in the descriptor. There is no library-copy step for them in the tracked macOS example project beyond generic CocoaPods integration. See `ios/flutter_local_voice_agent/Package.swift:8,21-45,50-66`, `ios/flutter_local_voice_agent.podspec:9-26`, `macos/flutter_local_voice_agent/Package.swift:8-13,30-69`, `macos/flutter_local_voice_agent.podspec:13-44` and `example/macos/Runner.xcodeproj/project.pbxproj:241-252,422-438`.
- Both SwiftPM manifests use the explicit target path `../Classes` and outside-tree header search paths. Each also declares the standard Flutter `../FlutterFramework` package dependency. The installed Flutter source at `ab2912035e1` places plugin package symlinks and the generated `FlutterFramework` package next to each other in the app's `Flutter/ephemeral/Packages/.packages`. It generates this package by default when the app uses SwiftPM. The plugin's downloaded physical directory gains no sibling dependency from that step. Keep the documented dependency name and relative path and exercise it through Flutter's app integration. See `packages/flutter_tools/lib/src/macos/darwin_dependency_management.dart:56-68`, `packages/flutter_tools/lib/src/xcode_project.dart:172-187` and `packages/flutter_tools/lib/src/macos/swift_package_manager.dart:59-64,110-122,188-220,428-475` in the [Flutter SDK](https://github.com/flutter/flutter/tree/ab2912035e1/packages/flutter_tools/lib/src). [Flutter's plugin author guide](https://docs.flutter.dev/packages-and-plugins/swift-package-manager/for-plugin-authors).
- Existing declarations are iOS 13.0 and macOS 12.0. The sample iOS Runner and its Podfile target iOS 15.0. Keep the plugin declarations and Flutter/Dart constraint (`>=3.47.0` / `^3.13.0`) as written. Object load commands from the pinned iOS device archives report 13.0 for both libraries. Simulator archives contain objects with 13.0 and 14.0 minima. The pinned macOS dylibs contain both arm64 and x86_64, with recorded slice minima of 10.14 or 11.0 for Sherpa and 11.0 for ONNX Runtime. See `ios/flutter_local_voice_agent/Package.swift:50-52`, `ios/flutter_local_voice_agent.podspec:13`, `macos/flutter_local_voice_agent/Package.swift:30-34`, `macos/flutter_local_voice_agent.podspec:13-14`, `example/ios/Podfile:2` and `pubspec.yaml:22-24`.

## Verified upstream changes

- The existing [v1.12.14 release assets](https://github.com/k2-fsa/sherpa-onnx/releases/expanded_assets/v1.12.14) still host the pinned full iOS archive and macOS universal2 shared archive. GitHub lists the same hashes as `tool/provision_runtime.py:13-16`. The shipped iOS input is a tarball containing two static XCFrameworks under separate subpaths, with arm64 device and arm64/x86_64 simulator slices. The ONNX bundle also contains a macOS slice. The macOS input supplies the universal dylibs and an unversioned ONNX symlink. An older separate macOS static XCFramework is listed upstream and is explicitly excluded by the current local integration (`tool/provision_runtime.py:21-32`, `macos/flutter_local_voice_agent.podspec:21-31`).
- Upstream [v2.0.4](https://github.com/k2-fsa/sherpa-onnx/releases/tag/v2.0.4) has an official [Swift package manifest](https://github.com/k2-fsa/sherpa-onnx/blob/v2.0.4/Package.swift) with static and shared targets, declared iOS 15 / macOS 10.15, and ONNX Runtime package 1.28.2. The separate [XCFramework release inventory](https://github.com/k2-fsa/sherpa-onnx/releases/expanded_assets/xcframework) includes v2.0.4 iOS/macOS ZIPs with published SHA-256 values, including shared variants with ONNX statically linked. This is a credible upgrade experiment. Adopting the package as written changes the iOS package minimum and its native dependency set. Direct use of individual ZIPs would still require slice minimum, symbols, dependency and notice qualification. The inventory inspected contains no v1.12.14 XCFramework ZIP assets.
- SwiftPM's URL binary targets require an archive/checksum and Apple specifies an XCFramework at the ZIP root. A runtime tarball with nested inputs or raw dylibs is unsuitable as a direct URL target. Apple supports macOS dynamic libraries inside XCFrameworks and puts embedded macOS libraries under `Contents/Frameworks`. [Apple SwiftPM distribution](https://developer.apple.com/documentation/xcode/distributing-binary-frameworks-as-swift-packages), [XCFramework creation](https://developer.apple.com/documentation/Xcode/creating-a-multi-platform-binary-framework-bundle?language=objc), [bundle placement](https://developer.apple.com/documentation/bundleresources/placing-content-in-a-bundle).
- Flutter 3.44+ defaults to SwiftPM and recommends dual manager support. Flutter's CocoaPods helper adds the dependency as a local `:path` pod, and CocoaPods explicitly skips `prepare_command` for local path installs. CocoaPods registry maintenance/read-only also makes a new public companion pod a poor dependency for this work. See SDK source `packages/flutter_tools/bin/podhelper.rb:312-336` at `ab2912035e1`. [Flutter author guide](https://docs.flutter.dev/packages-and-plugins/swift-package-manager/for-plugin-authors), [CocoaPods podspec reference](https://guides.cocoapods.org/syntax/podspec.html#prepare_command).

## Options

| Option | Assessment |
|---|---|
| Consumer-owned staging with explicit upstream downloads | Uses the same verified release archives and public package source. Works independently of pub-cache writes and of repository checkout. It requires a local path dependency or override and a version-aware recipe external to the pub archive. Provisioning can be verified before an Apple build. CocoaPods uses the legacy paths. SwiftPM still needs its source/header/artifact layout repaired and macOS needs embedding. |
| Direct upstream SwiftPM ZIPs and a CocoaPods equivalent | Useful after qualifying a matching native release. v1.12.14 inputs are not usable as direct SwiftPM remote binary targets. Upstream newer ZIPs simplify delivery but add a separate ABI, minimum and notice migration. CocoaPods still needs a local build-time setup or authorized, compatible pod distribution. |
| Bake runtime binaries into pub, mirror repackaged ZIPs, or publish a companion pod | Requires a binary inventory, notice and redistribution approval, a publishing/hosting decision and clean-consumer build evidence. Pub currently excludes these inputs. Upstream availability does not establish approval for publishing a copy. |
| Fetch in podspec, Xcode build script, or at app runtime | A pod prepare hook cannot cover Flutter's path case, and an Xcode compile-time hook is too late for SwiftPM binary/package resolution. Runtime download cannot satisfy native linkage. Keep provisioning an explicit build input step before resolution. |

## Recommended implementation

1. Deliver a documented, pinned, explicit Apple consumer setup outside the pub tarball. For the 0.1.7 evidence case, obtain `flutter_local_voice_agent-0.1.7.tar.gz` from the exact published URL and verify the checksum above. For future releases, use a per-release source hash obtained from the release inventory. Verify the selected distribution's provisioning helper by commit and checksum, or put the equivalent verified extract operation in the versioned recipe. An exact prototype input is raw commit `afa97e33c426bdc0c9b78f17e9e54cc6414e8df4` at `tool/provision_runtime.py`, SHA-256 `f6d00263f2ced3780f346948900c10b538a1088eb2696167fd51bdeea751365d`. Use both official archive URLs from `tool/provision_runtime.py:13-16,53`, with the existing local `--archive` option for offline preparation. [Pinned helper source](https://github.com/ortal83cohen/flutter_local_voice_agent/blob/afa97e33c426bdc0c9b78f17e9e54cc6414e8df4/tool/provision_runtime.py).
2. Extract into a fresh sibling staging root owned by the app or CI, verify digests before extraction, preserve relative symlinks, validate the expected output and publish the completed versioned directory with a same-filesystem rename. Use a short lock around publish and reuse a checked setup identified by source and selected runtime digests. Preserve a prior valid setup on bad input or interruption. Use the existing provisioner against the fresh staging root with `--root`; its in-place iOS copy fails on retry because the real tarball contains preexisting destination symlinks on the second run. Keep the checkout command and runtime defaults. Leave the pub cache untouched. Configure a local path dependency to the prepared package, with no tracked binaries or model files in the consumer project.
3. Treat CocoaPods and SwiftPM as separate build checks of these same pinned source/runtime inputs. CocoaPods can use the existing podspec paths after staging. For SwiftPM, use the staged layout exercised below. Give each package a real `Sources/Bridge` target directory. Place forwarding Objective-C++ files there that include the original files below platform `Classes` so relative includes in `NativeCore.mm:2` resolve from the canonical file. Expose the public bridge header and relative include-directory links under this target. Expose the iOS XCFrameworks through relative links under package `Artifacts`, and declare those in-root paths in the manifest. Preserve the existing podspec and provisioning destinations. Create the staged links during provisioning so pub does not need to carry them. Keep one canonical tree and validate the resulting target with Flutter/Xcode before claiming SwiftPM support.
4. For macOS, provide a documented Runner embed-and-sign path copying only `libsherpa-onnx-c-api.dylib` and `libonnxruntime.1.17.1.dylib` into `Contents/Frameworks` when SwiftPM links these raw dylibs. A managed local XCFramework design can replace that host step in a separate verified change. Test both manager outputs for exactly one copy, with the expected install names and nested signing. Include optional LLM inputs only when the matching existing flag is set. Keep the published README explicit about which fresh builds/package managers are qualified.

## Verification and rollback

Local command evidence, with `STAGE` denoting the temporary directory used for extraction and compilation.

```text
shasum -a 256 pub.tar.gz ios.tar.bz2 macos.tar.bz2
028d06328c8e34dbbe54b3d0ab6e15c9dc3f468a011c6ce1b5b4173aa7c22bf2  pub.tar.gz
ce886f4d143f66e29606ee28604851247c3333fb0a94209ca248bc235751701f  ios.tar.bz2
7e0f7bec6b7a428e7594385f62ebb5c3fc9fadc863a12005302bfd67a45ee413  macos.tar.bz2
ios/flutter_local_voice_agent/Package.swift cmp=0
macos/flutter_local_voice_agent/Package.swift cmp=0
ios/flutter_local_voice_agent.podspec cmp=0
macos/flutter_local_voice_agent.podspec cmp=0
```

```text
$ python3 tool/provision_runtime.py ios --archive ios.tar.bz2 --root STAGE
ios: verified SHA-256 ce886f4d143f66e29606ee28604851247c3333fb0a94209ca248bc235751701f
Provisioned build inputs. Distribution notice review remains required.
$ python3 tool/provision_runtime.py ios --archive ios.tar.bz2 --root STAGE
shutil.Error: ... [Errno 17] File exists: 'sherpa-onnx.a' ...
$ python3 tool/provision_runtime.py macos --archive macos.tar.bz2 --root STAGE
macos: verified SHA-256 7e0f7bec6b7a428e7594385f62ebb5c3fc9fadc863a12005302bfd67a45ee413
Provisioned build inputs. Distribution notice review remains required.
```

The macOS command emitted the same success output twice. Direct SwiftPM `describe` on each unmodified published manifest used a local stand-in for the sibling Flutter package and already-provisioned binary inputs. This test isolated package validation from the actual Flutter app graph. A separate minimal SwiftPM C executable exercised linked source/header files inside a real in-root target directory.

```text
== ios ==
error: target 'flutter_local_voice_agent' in package 'flutter_local_voice_agent' is outside the package root
== macos ==
error: target 'flutter_local_voice_agent' in package 'flutter_local_voice_agent' is outside the package root
Path: Sources/Probe
Sources:
    main.c
[1/5] Compiling Probe main.c
[3/5] Linking Probe
Build complete! (0.39s)
outside C source/header via in-root symlinks
```

In a disposable copy of the published package, both manifests described real forwarding source paths and original official iOS binaries through in-root links. The inspection used the same stand-in FlutterFramework. CLT `clang++ -fsyntax-only -std=c++17` also parsed both real forwarded native core files using the linked include directories.

```text
== ios ==
    Name: sherpa-onnx
    Path: Artifacts/sherpa-onnx.xcframework
    Name: onnxruntime
    Path: Artifacts/onnxruntime.xcframework
    Path: Sources/Bridge
== macos ==
    Path: Sources/Bridge
ios forwarded NativeCore.mm syntax exit=0
macos forwarded NativeCore.mm syntax exit=0
```

A macOS arm64 C probe linked against the staged published header and provisioned official libraries with the Runner-relative rpath. It called `SherpaOnnxGetVersionStr` (`native/include/c-api.h:56`). The first run omitted both dylibs from the bundle. Copying both into the bundle and locally applying and verifying ad hoc signatures let the probe run. This exercised dyld and the Sherpa runtime version call.

```text
@rpath/libsherpa-onnx-c-api.dylib
@rpath/libonnxruntime.1.17.1.dylib
missing embed exit -6
dyld: Library not loaded: @rpath/libsherpa-onnx-c-api.dylib
libonnxruntime.1.17.1.dylib: valid on disk
libsherpa-onnx-c-api.dylib: valid on disk
1.12.14
```

Implementation acceptance requires a fresh Flutter app and temporary `PUB_CACHE`, consuming source from the release archive and the resulting app-owned staging directory. Run a direct install baseline before preparation to expose missing inputs, then verify the pinned setup twice, offline from valid local archives, and with a truncated or wrong archive that leaves the last good preparation usable. Independently build with default SwiftPM and with the app setting `flutter.config.enable-swift-package-manager: false` for CocoaPods. Exercise iOS simulator, unsigned iOS device build and macOS debug plus release. Capture the effective deployment values, linked slices, app bundle library locations, signatures and one offline VAD/STT/TTS smoke run using separately sourced permitted models. Build evidence must name which manager integrated the plugin and must distinguish package preparation, link, launch, native audio and shipment. [Flutter app configuration](https://docs.flutter.dev/packages-and-plugins/swift-package-manager/for-app-developers).

Rollback is switching the private path override back to the last verified versioned directory or restoring the existing provisioned-checkout dependency, then regenerating Flutter dependencies and rebuilding. A SwiftPM regression can use the independently qualified CocoaPods path while its own gate stays open. Keep runtime source pins and archive hashes in version control.

## Unresolved

- [UNRESOLVED: Fresh Flutter iOS/macOS app builds with SwiftPM and CocoaPods, clean macOS signed app bundle launch, and iOS simulator/device behavior.] The research host's `xcodebuild -version` reported `tool 'xcodebuild' requires Xcode, but active developer directory '/Library/Developer/CommandLineTools' is a command line tools instance`. `pod ipc spec` stopped with `Could not find 'ffi' (>= 1.15.0)`. CLT probes do not qualify Xcode builds or device behavior.
- [UNRESOLVED: Exact future in-root SwiftPM source packaging, embed phase and the optional LLM manager matrix.] SwiftPM source path rejection and the macOS embedding requirement are reproduced. The replacement Flutter/Xcode integration is a later acceptance test.
- [UNRESOLVED: Legal review of exact Sherpa/ONNX Runtime transitive notices, model and data terms, signature/distribution procedures, and store eligibility.] No binary republishing, new hosting, model redistribution or release approval follows from upstream downloads, hashes, local builds or ad hoc signing. See `third_party/README.md:3-15` and `doc/capabilities.md:92-104`.
