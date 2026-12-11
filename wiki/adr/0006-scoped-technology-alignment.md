---
id: scoped-technology-alignment
title: Scope toolchain, Apple preparation and candidate qualification separately
status: active
owner: unassigned
last_verified: 2026-12-11
applies_to: [".github/workflows/checks.yml", "android/**", "example/**", "tool/**", "native/**"]
summary: Keep the minimum consumer contract and validate candidate components before promotion.
---

# Scope toolchain, Apple preparation and candidate qualification separately

## Context

Flutter 3.50.2 rejects the previous Android Gradle Plugin version and strict analysis flags the example's Material imports. Flutter 3.47.0 is the public minimum. The published Apple source needs local native inputs, and the published SwiftPM target layout and a macOS embedding probe exposed independent integration gaps. Sherpa 2.0.4 changes the C struct layouts used for streaming recognition and synthesis. [Research](../work/0012-technology-alignment/00-research.md)

## Decision

Use an example-only standalone Material package and the compatible Android Gradle Plugin and Kotlin versions. Run the package suite and provisioned arm64 example on both Flutter versions. Preserve the existing status name for the minimum-SDK package leg.

Prepare Apple dependencies in an app-owned directory from explicit source and runtime archives. Confirm the selected registrations, source layout and library inputs before publishing the complete directory. Use the existing CocoaPods paths for the documented consumer setup. Resolve full Apple package-manager integration and signing in an Xcode environment.

Qualify a speech engine candidate from explicit local inputs. A trusted tagged header digest and the loaded runtime release establish independent checks on the two sides of the ABI. Use the existing real-engine tests with an identical model pack and audio fixture. A runtime cutover requires platform, browser and model evidence beyond this host run.

## Consequences

The maintained branch covers a broader exact SDK range with the existing minimum. New Apple preparation can be reproduced without sharing a local dependency cache. A developer can run an isolated Sherpa comparison without moving the default engine or installed model manifests. The verified limits and remaining platform work are recorded in the [verification report](../work/0012-technology-alignment/04-verification.md).
