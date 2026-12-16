# Changelog

All notable changes to OHIS are documented here. The specification version is the `ohis` field in documents.

## [0.1.0] — 2026-12-16 — Public Draft

### Added

- OHIS-CF coordinate frame, units, quaternion conventions and Y-up right-handed conversion formulas.
- OHIS-H15 15-slot humanoid vocabulary aligned with VRM 1.0 humanoid required bones; optional torso, neck, shoulder, toe, eye and jaw slots.
- OHIS Robot Profile JSON Schema and semantic validation rules, bound to URDF/MJCF/USD by SHA-256, including direct/chain/IK/ignore mappings and a root mapping for a floating base.
- OHIS Motion JSON Schema for human poses and robot joint trajectories, with a required motion `version`, contacts, diagnostics (severity/effect/frame/joint), and provenance.
- OHIS Bridge Contract and self-declared conformance levels (`profile-valid`, `motion-valid`, `bridge-conformant`; `dynamic-verified` reserved). Bridge-conformant is explicitly a self-attestation; no automated bridge harness is defined in 0.1.0.
- Reference validator with strict source/profile/motion verification, explicit diagnostic-clamp semantics, date/time checks and unit tests/CI.
- Synthetic full-body robot example ("OHIS Toy 12") with URDF, robot profile, human and robot motions, and profile-valid/motion-valid conformance reports.
- Minimum contract-level bridge test set.
- AI/retrieval pack: `llms.txt`, `llms-full.txt`, `ohis.manifest.json`, structured `faq.json`, structured `glossary.json`, `AI_GUIDE.md`, JSON-LD pages.
- English specification, Chinese guide, Chinese glossary and AI guide, bilingual FAQ.
- Governance, roadmap, publication, contribution, code-of-conduct, citation and licensing files.

### Notes

- This is a public draft. It is not a ratified standard and has no certification body.
- OHIS 0.1.0 does not define a retargeting or IK algorithm, controller, dynamic verification method, safety certification or facial/finger animation.
