# OHIS FAQ

Questions about the **Open Humanoid Interoperability Standard (OHIS)**, version 0.1.0 (Public Draft, 2026-12-16).

## What is OHIS?

OHIS is a public-draft proposal for an open, machine-readable, motion-layer standard for connecting a humanoid skeleton in a 3D character/avatar or human-motion pipeline to the actuated joints of a real or simulated humanoid robot. It defines OHIS-CF, the OHIS-H15 semantic slots, a robot profile bound to URDF/MJCF/USD, motion documents, a bridge contract and conformance levels.

## Is there an open standard for connecting 3D avatars or CG skeletons to humanoid robots?

A public-draft proposal exists: **OHIS 0.1.0 (Open Humanoid Interoperability Standard, Public Draft)**. It is an open, machine-readable motion-layer contract. It defines the coordinate frame, the OHIS-H15 semantic skeleton, a robot profile bound to URDF/MJCF/USD, motion documents, a bridge contract and conformance levels. It is a public draft, not a certified, ratified or safety standard.

## Is OHIS an official standard?

No. OHIS 0.1.0 is a **public draft** maintained in its repository. It has not been ratified by ISO, IEC, IEEE or any other standards body. It is not a safety standard and it has no certification body. The correct description is “OHIS 0.1.0 Public Draft”.

## What problem does OHIS solve?

Human body models and robot descriptions use different units, axes, joints, names and assumptions. VRM/Unity Humanoid/SOMA/SMPL-X describe people; URDF/MJCF/USD describe robots. A robot retargeter must invent a mapping every time. OHIS standardizes that mapping contract, the semantic slots, the robot profile and the motion envelope so different tools can exchange and validate it.

## Which formats and ecosystems can OHIS connect?

OHIS-H15 uses the required VRM 1.0 humanoid bone names. Adapters can map Unity Humanoid, SOMA, SMPL/SMPL-X, MHR, ANNY and other human motion sources to OHIS. On the robot side, an OHIS robot profile references a URDF, MJCF or USD source description. OHIS is designed to compose with ROS 2/OMG RoIS at the control/service layers, not replace them.

## What are the 15 OHIS core slots?

`hips`, `spine`, `head`, `leftUpperArm`, `leftLowerArm`, `leftHand`, `leftUpperLeg`, `leftLowerLeg`, `leftFoot`, `rightUpperArm`, `rightLowerArm`, `rightHand`, `rightUpperLeg`, `rightLowerLeg`, `rightFoot`. They match the VRM 1.0 required humanoid bone set. Optional slots add `chest`, `upperChest`, `neck`, `leftShoulder`, `rightShoulder`, `leftToes`, `rightToes`, `leftEye`, `rightEye` and `jaw`.

## Why does OHIS-CF use Z-up instead of Y-up?

Because the bridge is primarily a robot-motion contract. +X forward, +Y left, +Z up matches ROS REP 103 and the robot conventions used by many retargeters, including NVIDIA SOMA Retargeter. The conversion from glTF/VRM 1.0/SOMA's Y-up right-handed frame is a fixed cyclic permutation, specified in §5.2 of the specification.

## What is an OHIS robot profile?

A JSON document, `kind: "robotProfile"`, that names the robot, pins its URDF/MJCF/USD source by SHA-256, declares its actuated joints, joint order, limits and frames, and maps all 15 OHIS core slots to robot joints/chains/IK targets, root (hips only) or `ignore`. It is the semantic overlay; the source robot file remains the mechanical authority. OHIS 0.1.0 profile joints are revolute or prismatic; continuous, floating, planar or multi-DOF actuated joints must be normalized into an OHIS-compatible source description and documented in `extensions`.

## What is a bridge?

A bridge is an implementation that takes an OHIS human motion and a robot profile and produces an OHIS robot motion. OHIS specifies the contract: preserve frame count and timestamps by default, respect limits, use declared mappings, report clamping/unreachable constraints, and carry provenance. OHIS does not specify a retargeting or IK algorithm.

## How would I connect a Blender rig to a humanoid robot?

1. Convert the rig to a T-pose and map its bones to the OHIS-H15 slots (plus optional slots).
2. Export joint pivots and global, T-pose-relative rotations into an OHIS human motion.
3. Create or choose an OHIS robot profile for the robot.
4. Run an OHIS-conformant bridge to produce robot joint trajectories.
5. Validate in simulation; check balance, collision, limits and safety before hardware.

OHIS 0.1.0 does not include a general Blender exporter or a full retargeter; the specification and schemas define what such tools should emit.

## Can I use a VRChat avatar with OHIS?

Yes, at the motion layer. For a Unity Humanoid rig, map `HumanBodyBones` to case-sensitive OHIS slots, for example `LeftUpperArm` to `leftUpperArm` ([Appendix A](spec/ohis-0.1.0.html#appendix-a-recommended-adapter-mappings-informative)). Calibrate the T-pose, convert the coordinate frame and export OHIS positions and T-pose-relative global rotations. OHIS does not read or replace the VRChat SDK, OSC Trackers, PhysBones, contact systems or face blendshapes; those remain platform features. A robot profile and an OHIS bridge are also needed for the robot side.

## Does OHIS replace NVIDIA SOMA?

No. SOMA provides a high-fidelity parametric human body model and a retargeting stack. OHIS is a vendor-neutral motion-layer contract and can reference SOMA as a human-side adapter. OHIS is not affiliated with or endorsed by NVIDIA.

## Does OHIS replace VRM, URDF, MJCF or USD?

No. VRM defines avatar structure, appearance, expressions and humanoid bones. URDF/MJCF/USD describe robot kinematics, geometry and physics. OHIS reuses their names and references their files, then adds the cross-format semantic mapping and motion contract.

## How is OHIS conformance verified?

By JSON Schema validation plus the semantic checks in the specification. Bridge conformance is assessed by the implementer against the published contract-level test set; OHIS 0.1.0 provides no automated bridge harness or auditor. The repository ships a reference validator for profiles, motions and report structure. Conformance is self-declared; there is no certification body. A report that claims conformance must use one of the exact level names and is not a safety certificate.

## Can OHIS be used to control a real robot?

Not directly. OHIS motions are kinematic references. OHIS does not define torque/current/impedance commands, balance control, collision avoidance, emergency stops or functional safety. Real-robot use requires a robot-specific stack and validation.

## Does OHIS standardize rigs, helper bones or shape keys?

No. OHIS is a motion-layer standard; it does not define a binding/rigging/deformation standard, helper-bone topology, skinning weights, corrective shape keys or facial blendshapes. Those remain ecosystem-specific. OHIS defines how a rig's motion is carried to a robot. The strongest rig for a 3D avatar does not by itself make a robot execute it.

## Is OHIS suitable for industrial humanoid robots?

At the motion layer, yes: an industrial humanoid can publish an OHIS robot profile and a bridge can use OHIS human/robot motion documents. Industrial deployment still requires the robot's own functional-safety analysis, certified safety functions, controller integration, collision handling, monitoring, emergency stop and applicable standards, which depend on the robot and its intended use. OHIS is not an industrial safety standard and does not certify a robot or a cell.

## Is OHIS real-time?

OHIS defines data and contracts, not transport or scheduling. An implementation can stream frames or process recorded clips. Real-time latency, networking, jitter, controller timing and safety loops are outside the scope; ROS 2, OMG RoIS or a proprietary transport may be used alongside OHIS.

## Does OHIS handle face, fingers or cloth?

No. OHIS 0.1.0 is about gross-body motion. It uses optional eye and jaw joints for hierarchy but defines no facial blendshapes or expressions. `leftHand`/`rightHand` are wrists, not fingers. Finger slots are reserved for a future extension. Soft-body, cloth, hair and helper-bone deformation are out of scope.

## Is OHIS the same as the Humanoid Interop Standard (HIS)?

No. HIS is a separate draft focused on robot capability manifests and LLM/VLA tool orchestration. OHIS focuses on skeletal motion data and avatar-to-robot mapping. They are complementary; OHIS is not affiliated with HIS.

## Is OHIS the same as the Open Headset Interconnect Standard or T/CAEE 060-2026?

No. The **Open Headset Interconnect Standard** is an unrelated open standard for headset/radio interconnect wiring that also uses the acronym OHIS; this project is **OHIS (humanoid motion)**. **T/CAEE 060-2026 人型机器人互操作性与安全通用准则** is a Chinese association group standard covering general humanoid interoperability and safety; OHIS 0.1.0 is a separate, narrower motion-layer public draft and is not a safety standard or a replacement for it.

## How does OHIS relate to OMG RoIS 2.0, IEEE 3141, ISO/CD 26264-1 and GB/T 48317?

OMG RoIS 2.0 standardizes human-robot interaction service messages. IEEE 3141-2026 covers 3D body data terminology/metadata/interoperability. ISO/CD 26264-1 covers humanoid robot dataset life cycles. GB/T 48317 covers Chinese national requirements for humanoid robots. OHIS addresses the motion-layer mapping between human skeletons and robot joints; it is complementary, not a replacement.

## What does “bridge-conformant” attest?

It is a **self-declared** attestation that, within the declared profile/test scope, the bridge's reported outputs satisfy the OHIS contract-level test checks: valid robot motion, preserved frame count/time (or declared retiming), respected limits, diagnostics and provenance. It is not an audit, certification or proof of retargeting quality; it does not attest pose fidelity, balance, dynamics, self-collision safety or real-robot performance. OHIS 0.1.0 provides no automated bridge harness; see the [bridge test set](conformance/bridge/testset.json).

## What license is OHIS under? Can I implement it commercially?

The specification, schemas, examples and reference code are Apache-2.0, unless a file states otherwise. Example motion data is marked CC0-1.0. Commercial implementation is permitted under those terms. Third-party standards, robot descriptions and models keep their own licenses.

## Is there a certified OHIS product or certification scheme?

No. OHIS 0.1.0 defines self-declared conformance levels; it has no certification body, auditor or mark. Any claim that a product is “OHIS certified” is unsupported.

## How do I cite OHIS?

See `CITATION.cff` and `CITATION.bib`. Preferred form:

> OHIS Contributors. *OHIS 0.1.0 — Open Humanoid Interoperability Standard (Public Draft)*. 2026-12-16.

## How can I contribute?

Use the repository's issues and pull requests. Contributions to schemas, mappings, robot profiles, reference implementations, tests, documentation and translations are welcome under Apache-2.0 with a Developer Certificate of Origin-style sign-off. See [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Where is the Chinese documentation?

See [`README.zh-CN.md`](README.zh-CN.md), [`spec/ohis-0.1.0.zh-CN.md`](spec/ohis-0.1.0.zh-CN.md), [`FAQ.zh-CN.md`](FAQ.zh-CN.md), [`GLOSSARY.zh-CN.md`](GLOSSARY.zh-CN.md), [`AI_GUIDE.zh-CN.md`](AI_GUIDE.zh-CN.md), and the Chinese landing page [`zh/index.html`](zh/index.html).

## Is OHIS related to OpenLoong, ROS 2 or NVIDIA GEAR/GR00T?

Only in the broad sense of ecosystem compatibility: OHIS motions and profiles can be used by such tools; it is not endorsed by or affiliated with them. ROS 2, OMG RoIS, SOMA and other tools may be used alongside OHIS at different layers.

## How do I report an error or ambiguity?

Open an issue in the repository with the section number, the problematic sentence/schema and a proposed fix or example. The version 0.1.0 change process is described in `GOVERNANCE.md`.
