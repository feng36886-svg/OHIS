# OHIS roadmap

OHIS 0.1.0 is a public draft. This roadmap is informative; priorities may change with community and implementation feedback.

## Now (0.1.x)

- Fix specification, schema and validator ambiguities as implementers report them.
- Add a general bridge test harness that can run a third-party bridge command against the contract-level test set.
- Add a JSON-schema/template for adding a robot profile from a URDF/MJCF source.
- Add more public robot profiles (with explicit upstream licenses and hashes), in multiple embodiments and regions.
- Add adapters/examples for VRM/Unity Humanoid, SOMA, SMPL-X and H-Anim inputs.
- Improve the Chinese guide and add further translations.
- Harden the source-hash, URDF, time-series and diagnostics checks.

## Next (0.2)

Candidates for the next draft, only after review and tests:

- optional finger slots and a hand profile (wrist-only remains the baseline);
- explicit contact and support-polygon semantics (contact frames, sole geometry, confidence);
- an optional compact local-rotation representation in addition to global poses;
- normatively defined mapping-quality metrics and a benchmark protocol, separate from contract-level conformance;
- richer robot profile capabilities (floating base, actuator groups, joint coupling);
- bridge conformance harness and public reference reports;
- conformance badges/report tooling without implying certification.

## Toward 1.0

As stated in GOVERNANCE.md, the goal is at least:

- two independent implementations;
- at least three public robot profiles in distinct embodiments;
- a public conformance test suite with reproducible results;
- explicit security and safety guidance reviewed by people with relevant expertise;
- translations and accessible documentation.

This is a target, not a guarantee. A 1.0 release would still not be a safety certification and would still not define a controller.

## Out of scope for the foreseeable future

- safety certification and functional-safety assessment;
- low-level actuator commands, whole-body control policies, balance, collision avoidance;
- photoreal rendering, soft-body/cloth/hair physics, helper-bone rigs, facial blendshapes;
- replacing URDF/MJCF/USD, VRM, SOMA, ROS 2, OMG RoIS, IEEE 3141, ISO/CD 26264-1 or national safety/requirements standards.

## How to propose a roadmap change

Open an issue with the use case, current limitation, concrete proposal, compatibility impact and any reference implementation. For normative changes, follow CONTRIBUTING.md and GOVERNANCE.md.
