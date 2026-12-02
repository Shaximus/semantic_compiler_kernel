# V3.0.0 review patch set (2026-11-06)

> Historical patch archive, not current installation or freeze guidance. See [release status](../docs/RELEASE_STATUS.md) for the current branch and package versions. The application notes below describe the original review checkpoint; do not replay these patches onto modern main solely because this archive exists.

Source: project folder artifacts after local review. The original instructions called for ordered application to the then-pristine main; this is a historical record.

- `00-ALL-IN-ONE.patch` — combined 01–07
- `07-kestrel-integration.patch` — Kestrel lab branch integration

See `docs/REVIEW_REPORT.md` and `docs/REVIEW_REPORT-1.md` for the written review.

Companion expansion added in the same session:
- `expansion/templates/android_connectivity.yaml` (pattern-lock / Ark diagnosis domain)
- `expansion/templates/bluetooth.yaml` (Bluetooth/BLE domain)

## Incoming 2026-11-06 bundle

`incoming-20261106/` keeps the later review delivery (patches 01–09, not only 01–07). The stub files above stay as pointers to the earlier project-folder copies. SHA-256 sums of the preserved bytes are in `incoming-20261106/SHA256SUMS.txt`. The full narrative, including sections H and I, is `docs/REVIEW_REPORT_20261106_FULL.md`. `docs/REVIEW_REPORT.md` and `docs/REVIEW_REPORT-1.md` remain the shorter notes that already mention the handset domains.

Applied on top of current `main`, without replaying hunks that would overwrite newer files:

- Translation repairs in `translation/structural_resolver.py`, `translation/buildcraft.py`, and `translation/fractal.py`, with their regression tests.
- `expansion/templates/poe_chaos_inoculation.yaml`, `docs/POE_CHAOS_INOCULATION_INVARIANTS.md`, routing keywords, calibration samples, and the reference-model test. The single-buffer note in the delivery is byte-identical to that provenance document.
- Optional `medical_map` on domain-template components, which the shipped templates already use.

Left in place because `main` is newer:

- `expansion/templates/mobile_security.yaml`, `networking.yaml`, `trust_chain.yaml`, and `docs/DEEP_SYSTEM_INVARIANTS.md` (precision pass; Knox is not modeled as generic Android).
- `docs/kestrel/Kestrel_Lab_3_Cycle_Report.md` and `.github/workflows/ci.yml` (later verification note and `kestrel/v3` branch).
- `android_connectivity` and `bluetooth` templates, `CLAUDE.md`, and the review summaries.

Not applied, because `core/` and `registry/` stay frozen without a separate waiver. The change is still inside `00-ALL-IN-ONE-01-through-09.patch` (one `claim_type` read in `core/pipeline.py`, plus consistency checks in `registry/cosmological_constants.py` and their tests). The review itself marks that patch as needing a decision.


## Incoming 2026-12-01 bundle

`incoming-20261201/` preserves the author-supplied Ashborn/Yuta entries, OMNI acquisition correction, Part 35 consent-renewal correction and original checksums byte for byte. The original README describes the pre-integration state. Current application status, clarifications, validation and the missing Soul Eater source are in [the integration record](../docs/INTEGRATION_2026-12-01_CONSENT_DOMAINS.md). Do not replay the source commit after it has been integrated.

The replacement December 1 bundle adds RADPATH and DR-002. All eight replacement files are preserved with seven valid checksums. DR-002 is applied to the verified `SC-DIVINE-RLHF-001` target and V7 Parts 12/36.2, with prevention-only, non-scoring qualifications recorded in `docs/RADPATH_PREVENTION_REVIEW.md`. Earlier delivery hashes remain in the integration record.
