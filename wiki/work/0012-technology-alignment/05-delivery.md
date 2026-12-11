# Technology alignment delivery

The toolchain, Apple distribution and speech work streams completed their research before implementation. The plan and implementation each received independent validation. Implementation findings and their resolution are recorded in the [work state](STATE.yaml).

- The checks workflow exercises Flutter 3.47.0 and 3.50.2. Both built the provisioned arm64 example. The 3.50.2 APK also installed and launched on an Android emulator with 16 KiB pages.
- The Apple consumer command prepared and reused the published plugin source and both official runtime archives. A fresh Flutter app resolved the local preparation as a native dependency for iOS and macOS. Required headers and platform registration are checked before publication.
- Native host qualification runs the provisioned production runtime and the explicit Sherpa 2.0.4 candidate with the same compact pack and audio fixture. Each completed the smoke and failure tests. Header and linked-runtime mismatches were rejected.

[Full verification and limitations](04-verification.md) · [Final independent verification](validation/impl-review-02.md) · [Architecture decision](../../adr/0006-scoped-technology-alignment.md)

Open platform work includes Xcode builds, SwiftPM source packaging, macOS embedding and signing, browser audio, real-device tests, additional candidate model packs and a latency and accuracy corpus. Hosted CI run results remain unverified. These are tracked independently from the local installation and host inference evidence.
