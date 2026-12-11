# Tasks

1. Toolchain. Update example and plugin Android versions, migrate the example Material imports, and cover both exact SDKs in checked package and APK jobs. Record upstream requirements and negative baseline outputs. AC-001, AC-002.
2. Apple preparation. Provide digest-verified staging, make the original iOS provisioning retry safe, add focused fixtures and write the clean consumer recipe. Validate the official archived inputs. AC-003, AC-004.
3. Speech qualification. Add explicit isolated candidate selection and matching-version rejection around the existing host test harness. Run the unchanged compact pack on stock and candidate. AC-005, AC-006.
4. Parent integration and review. Run both exact SDK check suites, preserve and verify distribution boundaries, record evidence, and update the wiki and product instructions. AC-001 through AC-006.

Implementation runs in order in the current checkout. The next writer begins after its predecessor's changes and evidence are integrated. The package and native harness checks may run read-only against isolated snapshots.
