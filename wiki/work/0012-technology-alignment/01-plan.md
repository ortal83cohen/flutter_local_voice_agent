# Technology alignment plan

## Goal

Restore strict compatibility checks on the latest verified stable Flutter patch and retain the current minimum. Give Apple consumers a verified way to prepare a private dependency from a published package, and give maintainers a repeatable native speech qualification run for candidate engines.

## Approach

Use the verified Material package in the unpublished example and raise Android tool versions to the documented compatible minimum combination. Run the existing package suite and a real example Android build on both SDKs in the checks workflow. Keep the existing minimum package status name and the separate release and publish behavior.

Keep the Apple native archive pins and prepare private consumer source and selected official libraries using the existing verification and provisioning code. Stage a complete version before the destination is made visible. Reuse an existing preparation identified by the requested source and runtime set only after checking required paths. Reject conflicting or incomplete destinations with an actionable diagnostic. Repair repeat provisioning of identical original iOS framework symlinks in existing checkouts. Describe CocoaPods consumption and the independent Xcode and SwiftPM gates.

Extend the existing host-native test command to accept an explicit C header for a qualified candidate release. Establish header identity using a committed digest of the official tagged header keyed by release, initially for Sherpa 2.0.4. Validate that digest before compilation and independently verify the linked runtime's reported release before model construction. Only the isolated qualification compile supplies the alternate version. Use the existing genuine engine tests and their pinned catalog fixture for the baseline and candidate, with a different temporary output location for each candidate invocation. Keep the normal app build's exact production version check.

## Why this scope

The exact SDK baselines identify build and analysis defects with a small compatibility fix. Raising the package minimum or removing Android validation would leave existing consumers with avoidable breakage. Apple source and binary delivery can be verified without requiring a new legal distribution decision. Actual SwiftPM layout and bundle embedding need the unavailable Xcode matrix. A successful host candidate test justifies repeatable qualification, while the verified header layout and archive differences require a coordinated future cutover.

## Sequence

1. The toolchain implementer owns the Android Gradle settings, example Material dependency and imports, and checks workflow. Keep Gradle at 9.3.1, align both AGP pins at 9.1.1 and set the example Kotlin plugin to 2.4.20. Preserve app UI, icon font setting, compatibility flags and minimum SDK declarations. Run both SDKs against the package checks and the provisioned arm64 example. Preserve the existing package job's display name for its minimum-SDK leg.
2. The Apple implementer owns the consumer preparation utility, iOS provisioning retry change, provisioning regression tests and Apple instructions. Accept local published source archives with an explicit trusted SHA-256 and one or both platform runtime archives. Check inputs before publication and validate the expected output for the chosen platforms. Include a verified preparation receipt inside the result and publish it by a same-filesystem directory move. Verify that repeated preparation and bad inputs leave a valid copy usable. Exercise the official published source and pinned archives in addition to small fixtures.
3. The speech implementer owns the native version check's build-time configuration and qualification test command. Keep the default production Sherpa version at 1.12.14 and fail on an actual version mismatch. Reject missing or malformed candidate arguments, an unregistered release and a nonmatching header before compilation. Exercise a wrong header with an otherwise valid candidate selection. Exercise a matching header paired with the wrong linked runtime before constructing models. Prove the existing command and the explicit candidate command with genuine assets and record the precise comparison boundary.
4. The parent integrates in order, adds new repository-only checks and documents their usage and limitations. Run the full suite with both SDKs using clean snapshots for package validation. Collect targeted negative evidence, independent implementation review and the final wiki checks.

## Risks and rollback

Latest-template Android settings and newer AGP have broader compatibility consequences than the selected version changes. If Android regresses, restore both coordinated AGP pins and the example Kotlin pin together. If the example Material migration regresses, restore its dependency and two imports as a unit. The CI package legs expose regressions independently.

Apple staging must never overlay an existing prepared tree. Consumers can keep or select a prior prepared dependency directory after a failed attempt. Platform builds and signing still require a separately verified Apple environment.

Mixing runtime and header can change memory layout even when the linker finds the same symbols. The qualification runner verifies the tagged header digest and the loaded runtime release independently for the same selected upstream release. Keep the verified production selection available; the tool allows candidate measurements without replacing it. The comparison records host smoke and fixture parity. Corpus-level quality, physical-device behavior and performance remain separate gates.

## Scope

This work includes local source and tooling, local compatibility evidence, and check workflow definitions. It excludes release execution, binary redistribution, native SDK or model cutover, public API changes, package minimum changes, an Apple SwiftPM source overhaul and macOS Runner signing integration.
