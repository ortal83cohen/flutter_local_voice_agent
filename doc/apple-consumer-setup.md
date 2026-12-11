# Prepare a private Apple dependency

Prepare the published plugin source and the pinned speech libraries before Flutter resolves the app's Apple dependencies. Run the helper from a reviewed repository checkout that contains `tool/prepare_apple_consumer.py` and `tool/provision_runtime.py`. The pub archive excludes these scripts and the Apple runtime binaries.

Use Python 3.12 or later on macOS. The example below uses the published plugin 0.1.7 and upstream Sherpa ONNX 1.12.14. Download the archives separately and save them in an app-owned location. The preparation command accepts local files and runs offline. For another plugin release, use its trusted published archive hash and a matching version of the repository helper.

| Save as | SHA-256 |
| --- | --- |
| [flutter_local_voice_agent-0.1.7.tar.gz](https://pub.dev/api/archives/flutter_local_voice_agent-0.1.7.tar.gz) | `028d06328c8e34dbbe54b3d0ab6e15c9dc3f468a011c6ce1b5b4173aa7c22bf2` |
| [sherpa-onnx-v1.12.14-ios.tar.bz2](https://github.com/k2-fsa/sherpa-onnx/releases/download/v1.12.14/sherpa-onnx-v1.12.14-ios.tar.bz2) | `ce886f4d143f66e29606ee28604851247c3333fb0a94209ca248bc235751701f` |
| [sherpa-onnx-v1.12.14-osx-universal2-shared.tar.bz2](https://github.com/k2-fsa/sherpa-onnx/releases/download/v1.12.14/sherpa-onnx-v1.12.14-osx-universal2-shared.tar.bz2) | `7e0f7bec6b7a428e7594385f62ebb5c3fc9fadc863a12005302bfd67a45ee413` |

## Stage the package

From the Flutter app root, set `FLVA_HELPER_REPO` to the reviewed checkout. This recipe expects the downloaded archives in `.local/archives`. Keep `.local/` out of the app's version control.

```sh
export FLVA_HELPER_REPO=/absolute/path/to/flutter_local_voice_agent
mkdir -p .local/dependencies
python3 "$FLVA_HELPER_REPO/tool/prepare_apple_consumer.py" \
  --package-archive .local/archives/flutter_local_voice_agent-0.1.7.tar.gz \
  --package-sha256 028d06328c8e34dbbe54b3d0ab6e15c9dc3f468a011c6ce1b5b4173aa7c22bf2 \
  --destination .local/dependencies/flutter_local_voice_agent-0.1.7 \
  --ios-archive .local/archives/sherpa-onnx-v1.12.14-ios.tar.bz2 \
  --macos-archive .local/archives/sherpa-onnx-v1.12.14-osx-universal2-shared.tar.bz2
```

For an app targeting one Apple platform, supply just its archive flag and use a platform-specific destination name. Create the destination's parent directory first and start with an unused destination path. The helper publishes the complete directory and writes `.flva-apple-preparation.json` with the source, runtime and prepared-tree hashes. Repeating the same command verifies and reuses an intact copy. If the destination conflicts or is incomplete, choose a new directory. Keep a working copy available so you can switch the app back to it. The prepared directory lives outside the pub cache.

## Select the CocoaPods integration

Merge these entries into the app's `pubspec.yaml`, keeping its other dependencies and Flutter settings. For a direct dependency, point the existing dependency entry at the prepared package. If another package depends on the plugin, put the same path under `dependency_overrides` instead.

```yaml
dependencies:
  flutter_local_voice_agent:
    path: .local/dependencies/flutter_local_voice_agent-0.1.7

flutter:
  config:
    enable-swift-package-manager: false
```

On an Apple build host with full Xcode and working CocoaPods, run `flutter pub get` and build for the prepared platforms. Typical build checks are `flutter build ios --simulator`, `flutter build ios --no-codesign`, and `flutter build macos --release`. For an app that previously used Flutter's SwiftPM integration, inspect the Xcode project for the generated integration when switching managers and verify that the build uses the local CocoaPods plugin. [Flutter app configuration](https://docs.flutter.dev/packages-and-plugins/swift-package-manager/for-app-developers).

The iOS podspec declares iOS 13.0 and uses both provisioned XCFrameworks under `ios/Frameworks`. The macOS podspec declares macOS 12.0 and expects both universal dylibs under `macos/libs`. The helper stages the speech runtime. The optional local LLM has separate build inputs and a separate opt-in. Test microphone permission, audio and the desired offline models in the actual app. [Local LLM setup](llm.md).

## Apple build verification

The published 0.1.7 package and both pinned runtime archives were exercised through offline staging and reuse. In a fresh Flutter 3.50.2 app, offline dependency resolution registered the prepared path for both iOS and macOS with SwiftPM disabled. Fresh CocoaPods builds on the iOS simulator, iOS device and macOS, plus signed bundle launch and microphone behavior, remain unverified.

The default Flutter SwiftPM integration remains gated. The published SwiftPM manifest targets `../Classes`, which direct package validation rejected on both platforms. A repaired in-package source and header layout still needs Flutter-generated `FlutterFramework` and Xcode build validation. For macOS, verify that the Runner embeds the real Sherpa and ONNX Runtime dylibs in `Contents/Frameworks`, resolves their install names and signs the embedded libraries with the app. A local macOS link probe required those embedded dylibs to launch. CocoaPods app embedding and signing also need validation on the built app.

Use the prepared copy as a private build input. Review the applicable runtime notices and model terms before distributing an app. [Third-party notices](../third_party/README.md).
