# OHIS 0.1.0 — Open Humanoid Interoperability Standard

**Open Humanoid Interoperability Standard (OHIS)**  
**开放人形互操作标准**  
Version: **0.1.0** — Public Draft  
Date: **2026-12-16**  
Status: **Public draft for review. Not a ratified standard. Not a safety standard.**  
License: **Apache-2.0**  
Editors: **OHIS Contributors**

> **Canonical definition.** OHIS 0.1.0 is a public-draft specification for an open, machine-readable, motion-layer standard that connects a humanoid skeleton in a 3D character, avatar, motion-capture or generative human-motion pipeline to the actuated joints of a real or simulated humanoid robot. It defines a shared coordinate frame, a 15-slot humanoid semantic vocabulary, a robot profile, motion documents, a bridge contract and conformance levels. It composes with VRM/glTF, URDF, MJCF, USD, SOMA, ROS 2 and OMG RoIS; it does not replace them.

**中文摘要：** OHIS 是一份开源、可机读的动作层公开草案，用统一坐标系、15 个语义骨骼槽、机器人档案和动作文档，把 3D 虚拟人/电脑骨骼模型的运动连接到真实或仿真人形机器人的执行关节。0.1.0 是公开草案，不是正式国际标准，也不是安全认证；它不规定重定向或逆运动学算法，也不替代 URDF、MJCF、VRM、SOMA、ROS 2 或 OMG RoIS。

**Status and authority.** This document is an open public draft maintained in its source repository. It has not been submitted to, or ratified by, ISO, IEC, IEEE, ANSI or any other standards body. Nothing in this document implies endorsement by NVIDIA, the VRM Consortium, Khronos, ROS, Unity, the Open Robotics Foundation or any robot vendor. Section 12 explains the change process; Section 13 limits safety claims.

**Machine-readable entry points.** The normative machine-readable artifacts include the [robot profile](../schemas/robot-profile.schema.json), [motion](../schemas/motion.schema.json) and [conformance report](../schemas/conformance-report.schema.json) schemas and the [examples in Appendix B](#appendix-b-example-files). An AI/retrieval entry point is provided in [`llms.txt`](../llms.txt) and [`ohis.manifest.json`](../ohis.manifest.json). These discovery files are informative; if they conflict with this specification, this specification wins.

---

## 1. Conformance language

The key words **MUST**, **MUST NOT**, **REQUIRED**, **SHALL**, **SHALL NOT**, **SHOULD**, **SHOULD NOT**, **RECOMMENDED**, **MAY** and **OPTIONAL** in this document are to be interpreted as described in RFC 2119 and RFC 8174 when, and only when, they appear in all capitals.

A document, profile, implementation or report that claims OHIS 0.1.0 conformance MUST satisfy the relevant requirements in Sections 5–10. A claim that names a level or scope MUST use the exact level names defined in Section 10.

## 2. Scope

### 2.1 In scope

OHIS 0.1.0 specifies:

1. **OHIS-CF**, a shared coordinate frame and unit convention (§5);
2. **OHIS-H15**, a 15-slot core humanoid semantic vocabulary aligned with VRM 1.0 humanoid bone names, plus optional slots (§6);
3. **OHIS Robot Profile**, a machine-readable declaration of a robot's actuated joints, limits, source description and semantic slot mappings (§7);
4. **OHIS Motion**, a JSON document for human poses or robot joint trajectories (§8);
5. **OHIS Bridge Contract**, the required input/output behavior of a translator from human motion to robot motion (§9);
6. **OHIS conformance levels**, tests and a self-declared conformance report (§10).

The intended use is motion-level interoperability: teleoperation reference generation, imitation-learning reference data, motion capture archival, retargeting, simulation, benchmark interchange and avatar-driven robot animation.

### 2.2 Out of scope

OHIS 0.1.0 does **not** define or certify:

- an inverse-kinematics solver, retargeting quality metric, balance controller, whole-body controller, policy or actuator command;
- safety functions, emergency stop behavior, functional safety, risk assessment or certification;
- torque, force, impedance, current or other actuator-level commands;
- face/blendshape animation (ARKit 52, FACS, visemes), skinning, soft-body deformation, cloth, hair, helper-bone corrective rigs or the visual quality of a 3D avatar;
- finger articulation (the `leftHand` and `rightHand` slots are wrist joints; finger slots are reserved for a future extension);
- robot capability manifests, task planning, HRI service messages, fleet orchestration, perception, sensor data, networking or real-time transport;
- licensed robot meshes, motion datasets or third-party model weights.

A bridge that produces an OHIS Motion is a **kinematic reference generator**, not a safe robot controller. Robot-specific limits, collision handling, balance, timing and actuator constraints remain the responsibility of the robot integrator. Applicable safety standards (for example ISO 10218, ISO/TS 15066 and ISO 13482) are not replaced or interpreted by OHIS.

## 3. Terms

**Avatar / character.** A 3D humanoid representation with a skeletal rig, typically used for rendering or animation.

**Humanoid.** An articulated body with a torso, head, two arms and two legs, or a documented reduced variant. A robot profile may ignore slots that its embodiment lacks.

**Slot.** A named semantic body part in the OHIS vocabulary. A slot is not a specific joint name or a specific bone axis; it is a place to which any rig can map.

**OHIS-H15.** The 15 mandatory slots listed in §6.1. These correspond to the VRM 1.0 required humanoid bones.

**T-pose.** The reference pose defined in §6.3: upright torso, head neutral, arms abducted 90° to the sides, elbows straight, legs straight, feet forward, palms down.

**OHIS-CF.** The right-handed coordinate frame defined in §5: +X forward, +Y left, +Z up, metres, radians, seconds.

**Robot profile.** An OHIS JSON document that binds an OHIS robot to OHIS slots and to a source robot description (URDF, MJCF or USD).

**Motion document.** An OHIS JSON document containing one representation: `human` poses on OHIS slots, or `robot` root pose plus ordered joint values.

**Bridge.** An implementation that consumes human motion and a robot profile and produces robot motion. A bridge may also consume or produce OHIS motion documents directly.

**Source description.** The external robot description file (URDF, MJCF or USD) identified by a robot profile's `source`. The profile is a semantic overlay, not a replacement for the source description.

**Contact.** A binary or continuous indicator that a body part is in contact with the environment. Contacts are hints; physical contact forces are out of scope.

**Conformance report.** A self-declared JSON evidence document conforming to [`conformance-report.schema.json`](../schemas/conformance-report.schema.json).

**Normative / informative.** Normative statements define requirements. Informative text explains, motivates or gives examples.

## 4. Design principles

1. **The bridge, not the skeleton, is the missing layer.** Existing ecosystems already describe humanoid bodies (VRM, SOMA, SMPL-X, H-Anim) and robots (URDF, MJCF, USD). OHIS standardizes the semantic and coordinate contract between them.
2. **Reuse what already has network effects.** Human slot names and the reference humanoid hierarchy follow VRM 1.0 humanoid names; the coordinate convention follows ROS REP 103 and SOMA Retargeter; robot descriptions remain URDF/MJCF/USD.
3. **Declare, don't guess.** Every robot profile MUST declare all 15 core slots, even if a slot is mapped to `ignore`. Units, frames, joint order and source hashes are explicit.
4. **Kinematics is not safety.** OHIS conformance is about data validity and declared mappings, never about whether a physical robot can safely execute a motion.
5. **Open and testable.** The specification, schemas and reference validator use Apache-2.0. The synthetic example motion data is released under CC0-1.0 as stated in each motion document.

## 5. OHIS-CF: coordinate frame, rotations and units

### 5.1 The frame

OHIS-CF is:

- **right-handed**;
- **+X** = forward, the direction the character or robot faces in its neutral heading;
- **+Y** = left, the character's anatomical left;
- **+Z** = up;
- **origin** = the support plane beneath the character/robot, unless the document states otherwise.

Linear positions use **metres (m)**, angles use **radians (rad)** and time uses **seconds (s)**. No implicit unit conversion is permitted. Mass, force and other physical units are not required by the motion formats.

A rotation is a unit quaternion in **[x, y, z, w]** order using the Hamilton convention. Quaternions MUST be finite and normalized to within 1e-6 of unit length. `q` and `-q` denote the same rotation. The quaternion-to-matrix convention is the one used by glTF 2.0.

### 5.2 Converting Y-up right-handed sources

Many human/avatar sources are right-handed with **+X left, +Y up, +Z forward** (glTF 2.0, VRM 1.0, and the SOMA character frame). To map such a source into OHIS-CF, apply:

```
M = [ 0  0  1 ]
    [ 1  0  0 ]
    [ 0  1  0 ]

p_OHIS = M · p_source
R_OHIS = M · R_source · Mᵀ
```

The equivalent frame-change quaternion in OHIS order `[x, y, z, w]` is `q_M = [0.5, 0.5, 0.5, 0.5]`, and orientations transform as `q_OHIS = q_M ⊗ q_source ⊗ q_M⁻¹`.

For a global source orientation `G(t)` and its T-pose reference `G_ref`, the OHIS slot rotation is:

```
q_OHIS(t) = q_M ⊗ ( G(t) ⊗ G_ref⁻¹ ) ⊗ q_M⁻¹
```

If the source already stores orientations relative to its own T-pose, use those relative quaternions directly in place of `G(t) ⊗ G_ref⁻¹`.

**VRM 0.x** faces −Z and requires an additional 180° rotation about Y before the Y-up conversion. **Left-handed sources** (for example Unity scene space) MUST be converted by a reflection and rotation chosen and documented by the adapter; because a reflection is not a rotation, adapters MUST test and declare the conversion. A reflection MUST NOT be silently applied.

Adapters are responsible for scale and proportion normalization and MUST report the actor's height in metres when available. Adapters MUST validate their frame conversion with a known T-pose and a known single-axis rotation. Appendix A lists common mappings; it is informative.

### 5.3 Rotation semantics for human slots

A human motion frame stores, for each slot:

- **position**: the joint pivot in OHIS-CF, in metres;
- **rotation**: the slot's OHIS-CF global orientation **relative to the OHIS reference T-pose**.

The rotation is a global orientation delta, not a local Euler angle and not a generic rig joint angle. In the OHIS reference T-pose every slot rotation is the identity `[0, 0, 0, 1]`. Rotations of descendants already include their parents' motion; consumers MUST NOT multiply rotations down the OHIS hierarchy a second time.

### 5.4 Robot frames

A robot profile declares a `root_link` and, when required by §7.2, a `source.source_to_ohis` transform. The transform maps the robot source model's root frame to OHIS-CF at the robot's zero configuration:

```
p_OHIS = R_source_to_ohis · p_source + t_source_to_ohis
```

If omitted, it is the identity. A robot motion's `root` is the transform of `root_link` in OHIS-CF. Robot joint values are in the robot's local joint frames as defined by the source description; they are not additional OHIS-CF rotations.

### 5.5 Validation rules

A conformant document MUST:

- use finite numbers only (no `NaN` or `Infinity`);
- use normalized quaternions;
- use metres, radians and seconds as declared by its `units` object;
- reject unknown fields outside a declared `extensions` object;
- for human motion, contain every OHIS-H15 slot in every frame and use the same set of optional slots across all frames;
- for robot motion, use `joint_values` in the order of the referenced profile's `joint_order`.

## 6. OHIS humanoid slot vocabulary

### 6.1 Core slots (OHIS-H15)

The following 15 slots are REQUIRED in every human motion and MUST be declared by every robot profile. Names are case-sensitive.

Existing VRM 1.0 humanoid required bones use the same names. The semantic hierarchy is:

```
hips
├─ spine
│  └─ chest                 (optional)
│     └─ upperChest         (optional)
│        ├─ neck            (optional)
│        │  └─ head
│        │     ├─ leftEye   (optional)
│        │     ├─ rightEye  (optional)
│        │     └─ jaw       (optional)
│        ├─ leftShoulder    (optional) ─ leftUpperArm ─ leftLowerArm ─ leftHand
│        └─ rightShoulder   (optional) ─ rightUpperArm ─ rightLowerArm ─ rightHand
├─ leftUpperLeg ─ leftLowerLeg ─ leftFoot ─ leftToes   (optional)
└─ rightUpperLeg ─ rightLowerLeg ─ rightFoot ─ rightToes (optional)
```

| Slot | Parent (nearest optional ancestors may be skipped) | Semantic joint |
|---|---|---|
| `hips` | — (semantic root) | pelvis/hip center |
| `spine` | `hips` | base of the spine/torso |
| `head` | `neck` | head base |
| `leftUpperArm` | `leftShoulder` | left shoulder joint (glenohumeral) |
| `leftLowerArm` | `leftUpperArm` | left elbow |
| `leftHand` | `leftLowerArm` | left wrist |
| `leftUpperLeg` | `hips` | left hip joint |
| `leftLowerLeg` | `leftUpperLeg` | left knee |
| `leftFoot` | `leftLowerLeg` | left ankle |
| `rightUpperArm` | `rightShoulder` | right shoulder joint |
| `rightLowerArm` | `rightUpperArm` | right elbow |
| `rightHand` | `rightLowerArm` | right wrist |
| `rightUpperLeg` | `hips` | right hip joint |
| `rightLowerLeg` | `rightUpperLeg` | right knee |
| `rightFoot` | `rightLowerLeg` | right ankle |

The `leftHand`/`rightHand` slots are wrist joints only. The `leftFoot`/`rightFoot` slots are ankle joints only. The head slot includes head orientation, not facial expression.

### 6.2 Optional slots

The following optional slots MAY be present in human motion and MAY be mapped by a robot profile. Their names and hierarchy follow VRM 1.0 humanoid names.

| Slot | Parent | Meaning |
|---|---|---|
| `chest` | `spine` | lower/torso subdivision |
| `upperChest` | `chest` | upper torso |
| `neck` | `upperChest` | neck base |
| `leftShoulder` | `upperChest` | left clavicle |
| `rightShoulder` | `upperChest` | right clavicle |
| `leftToes` | `leftFoot` | ball/toe joint of left foot |
| `rightToes` | `rightFoot` | ball/toe joint of right foot |
| `leftEye` | `head` | left eye joint |
| `rightEye` | `head` | right eye joint |
| `jaw` | `head` | jaw joint |

If an optional parent is absent, the nearest present ancestor in the hierarchy is the semantic parent. An implementation MUST NOT give a named slot a different meaning.

Finger joints, facial blendshape channels and other rig features are **reserved** for future versions or extension objects. In 0.1.0 they MUST NOT be declared as core slots. A source with fingers SHOULD use the wrist slots plus an extension.

### 6.3 Reference T-pose

The OHIS reference T-pose is:

- torso upright, head neutral;
- arms abducted 90° to the left and right, elbows straight, palms down;
- legs straight, feet pointing forward;
- every human slot rotation equal to identity.

A source avatar with an A-pose, a different rest pose, or an arbitrary bind pose MUST be converted to a reference T-pose for the purpose of the rotation delta. A source that cannot be calibrated to T-pose MUST NOT claim full human-motion conformance; it may use an extension and document the limitation.

### 6.4 Semantic mapping tables (informative)

See Appendix A for recommended mappings to VRM 1.0, Unity Humanoid, SOMA 30-joint names and Mixamo names. Mappings are informative; source-specific adapters remain responsible for correctness.

## 7. OHIS Robot Profile

A robot profile is a JSON document with `kind: "robotProfile"`. It is validated by [`robot-profile.schema.json`](../schemas/robot-profile.schema.json) plus the semantic checks in §7.8. The profile MUST reference a source robot description in URDF, MJCF or USD (§7.2). The profile provides the semantic mapping and the source file is the mechanical authority.

### 7.1 Required identity and metadata

The profile MUST contain:

- `ohis`: `"0.1.0"`;
- `kind`: `"robotProfile"`;
- `id`: a stable lowercase identifier (recommended form: reverse-DNS, e.g. `org.example.robot`);
- `name`, `version`, `license`, `description`;
- `coordinate_frame`: `"OHIS-CF"`;
- `units`: `{length: "m", angle: "rad", time: "s"}`;
- `source`;
- `root_link`;
- `dof`, `joint_order`, `joints`;
- `slots` with all OHIS-H15 keys;
- `contacts` (an array, possibly empty).

`version` is the profile's own semantic version, not the OHIS version. `created` is optional. Additional metadata MUST be placed in `extensions` unless it is defined by the schema.

### 7.2 Source description

`source` MUST contain:

- `format`: `urdf`, `mjcf` or `usd`;
- `uri`: a URI or repository-relative path to the source description;
- `sha256`: the lowercase SHA-256 of the exact source file bytes;
- `units`: `"m"`.

**Reference tool note (informative).** The validator resolves relative file paths against the directory containing the profile. For example, [the toy profile](../examples/robots/toy12/toy12.ohis-profile.json) uses `toy12.urdf` for the file alongside it. The validator does not fetch remote sources.

`source` MAY also contain `source_to_ohis` (not a top-level profile key). If the source root frame is not OHIS-CF, `source.source_to_ohis` MUST be supplied as `{rotation_xyzw, translation_m}` using the OHIS quaternion order. The transform maps the robot source root frame to OHIS-CF at the zero configuration. The adapter MUST convert the source model and all motion outputs to metres; OHIS does not define a centimetre source.

For a URDF source, a conformant profile MUST include every non-fixed URDF joint exactly once and MUST agree with the URDF on joint name, type, parent link, child link, axis and limits. OHIS 0.1.0 profile joints are only `revolute` or `prismatic`. A source with continuous, floating, planar or multi-DOF joints MUST be normalized into an OHIS-compatible URDF/MJCF/USD with revolute/prismatic actuated joints before it can be used; the decomposition MUST be documented in `extensions`. The reference validator checks the URDF agreement rules. For MJCF and USD, the profile is the authoritative semantic mapping and the source file remains the mechanical authority; equivalent agreement checks are recommended.

### 7.3 Joints and joint order

`joints` is an array of objects:

- `name` (MUST be unique in the profile);
- `type`: `revolute` or `prismatic`;
- `axis`: a unit vector `[x, y, z]` in the joint's source frame;
- `parent_link`, `child_link`;
- `limits`: `{lower, upper}` at minimum; `velocity` and `effort` are optional.

`joint_order` MUST list every actuated joint exactly once, and `joints` MUST contain exactly those joints. `dof` MUST equal the number of entries in `joint_order`. Fixed links and fixed joints remain in the source description and are not listed in `joint_order`. A source with multi-DOF, continuous, floating or planar actuated joints MUST provide a normalized source description whose actuated joints are all revolute or prismatic, list all of them in the profile, and document the decomposition in `extensions` (see §7.2).

Joint values in robot motion are in radians (revolute) or metres (prismatic). The value's sign follows the source joint axis.

### 7.4 Slot mappings

`slots` MUST contain every OHIS-H15 core slot. Each value is one of:

- `{"mode": "direct", "joints": [j]}` — exactly one actuated joint represents the slot.
- `{"mode": "chain", "joints": [j1, j2, ...]}` — an ordered root-to-tip chain represents the slot.
- `{"mode": "ik", "target_frame": "frame"}` — the slot is an end-effector/task target identified by a link or frame in the source description. An optional `joints` list MAY constrain the allowed joints.
- `{"mode": "root"}` — the slot maps to the robot's root/base transform (`robot motion root`). Only the `hips` slot MAY use this mode; a floating-base robot can use it to declare that its base follows the pelvis.
- `{"mode": "ignore"}` — the robot has no corresponding DOF or the slot is intentionally unused.

`weight` (0–1, default 1) MAY accompany `direct`, `chain`, `ik` and `root` mappings; `ignore` does not accept a weight. `notes` MAY accompany any mapping. Every joint listed in a mapping MUST exist in `joint_order` (or, for `ik`, be a valid source joint if present). For `direct`, the array MUST contain exactly one joint; for `chain`, at least one joint in root-to-tip order. A fixed-base robot typically sets `hips` to `ignore`; a floating-base profile MAY use `root`.

`mode` is a declaration of intent. OHIS 0.1.0 does not mandate a solver, how a chain's target rotation is distributed, or how scale is chosen. A bridge MUST use the listed joints and/or target frame as its primary semantic targets and MUST not silently substitute a different mapping.

### 7.5 Contacts

Each contact object MUST contain `name`, `slot` and `frame`. `slot` is an OHIS slot name, commonly `leftFoot` or `rightFoot`. `frame` is a link or frame name in the source description. Robot motion contact keys are the contact names declared here. Contacts are optional semantically (the array may be empty) but the field is REQUIRED so its absence is explicit.

### 7.6 Capabilities and provenance

`capabilities` MAY include `height_m`, `mass_kg`, `form_factor` (`biped`, `wheeled`, `hybrid`, `fixed-base`, `other`) and `notes`. `provenance` MAY carry author/attribution metadata. Neither is a safety claim.

### 7.7 Extensions

All custom fields MUST be enclosed in a top-level `extensions` object and SHOULD use reverse-DNS keys. OHIS 0.1.0 does not validate extension contents.

### 7.8 Semantic validation

In addition to schema validation, a profile is **profile-valid** only if:

1. `dof == len(joint_order) == len(joints)`;
2. joint names are unique and `joint_order` contains exactly the joint names;
3. all 15 core slots are present and every mapping uses a known mode;
4. only `hips` uses `mode: "root"`; every referenced joint exists; direct mappings have one joint; chain mappings have at least one;
5. every limit has `lower <= upper`; every axis has nonzero, unit length;
6. every quaternion is normalized;
7. the source file exists and hashes to the declared SHA-256;
8. the profile uses `coordinate_frame: "OHIS-CF"` and the OHIS units;
9. for URDF sources, every non-fixed URDF joint is listed and joint names, types, parent/child links, axes and limits agree with the URDF as checked by the reference validator; the source contains only revolute/prismatic actuated joints after any documented normalization;
10. every `ik` target frame name is a non-empty string (frame existence is source-dependent).

## 8. OHIS Motion

A motion is a UTF-8 JSON document with `kind: "motion"`, `representation` equal to `human` or `robot`, and one or more frames. The schema is [`motion.schema.json`](../schemas/motion.schema.json). Recommended suffixes are `.ohis-profile.json` for robot profiles, `.ohis.json` for motions and `.ohis-report.json` for conformance reports; the `kind` field is authoritative.

### 8.1 Common fields

A motion MUST contain:

- `ohis`: `"0.1.0"`, `kind`: `"motion"`, a stable `id`, a motion `version`, and a `license`;
- `representation`: `human` or `robot`;
- `coordinate_frame`: `"OHIS-CF"`;
- `units`: `{length: "m", angle: "rad", time: "s"}`;
- `fps`: a positive nominal sampling rate;
- `frames`: at least one frame.

`title`, `description`, `created`, `source`, `actor`, `provenance`, `diagnostics`, `notes` and `extensions` are optional for motion validation. Bridge outputs have additional requirements (§9). A robot motion MUST also contain `robot_profile` with `{id, version, sha256}`. A human motion MUST NOT contain `robot_profile`.

Frames are ordered by `t` in seconds and `t` MUST be strictly increasing. `fps` is nominal; `t` is authoritative. OHIS does not define interpolation between samples. A consumer MAY resample, but MUST NOT silently drop or reorder frames.

### 8.2 Human representation

Each human frame contains `t` and `joints`. Every OHIS-H15 slot is REQUIRED; optional slots may be included. Each slot value is `{position: [x,y,z], rotation: [x,y,z,w]}` where position is the joint pivot in OHIS-CF and rotation is the global orientation delta from the reference T-pose (§5.3). The same optional slot set MUST be present in every frame. `contacts` MAY map OHIS slot names to numbers in [0, 1].

Example: [`examples/motions/human_tpose.ohis.json`](../examples/motions/human_tpose.ohis.json).

### 8.3 Robot representation

Each robot frame contains `t`, `root` and `joint_values`. `root` is `{position: [x,y,z], rotation: [x,y,z,w]}` of `root_link` in OHIS-CF. `joint_values` is an array of numbers in the order of the profile's `joint_order`; revolute values are radians and prismatic values are metres. The array length MUST equal the profile's `dof`. Values MUST lie within the profile's `lower`/`upper` limits unless the document declares the violation in `diagnostics` (see §9.4). `contacts` MAY map profile contact names to numbers in [0, 1]. A robot motion MUST reference its profile by `id`, `version` and `sha256`; the hash MUST match the profile file used.

Example: [`examples/motions/toy12_demo.ohis.json`](../examples/motions/toy12_demo.ohis.json).

### 8.4 Provenance and licensing

Every motion MUST declare a `license` (§8.1). Motion data can be personal or biometric data. Producers are responsible for consent, attribution and dataset licensing. A bridge MUST include `provenance` in its output as specified in §9.2. A `motion-valid` result alone does not establish bridge conformance.

## 9. OHIS Bridge Contract

A **bridge** consumes an OHIS human motion and an OHIS robot profile (plus optional implementation settings) and produces an OHIS robot motion. It MAY also consume or produce other motion encodings, but conformance is tested on OHIS documents.

### 9.1 Inputs and outputs

Inputs:

- a schema-valid human motion (Section 8.2);
- a schema-valid and semantically valid robot profile (Section 7);
- optional implementation-specific settings, documented and versioned outside the normative document.

Output:

- a robot motion with the same number of frames as the input unless a documented retiming mode is explicitly enabled;
- `robot_profile` matching the input profile, including its `sha256`;
- `provenance` containing the bridge name/version and input identifiers/hashes;
- optional `diagnostics`.

### 9.2 Required bridge behavior

A bridge MUST:

1. reject schema-invalid inputs;
2. semantic-map each OHIS core slot to the profile's declared mode, using only the listed joints or target frame for primary targets;
3. respect every robot joint limit, either by construction or by reporting; silent violation is forbidden;
4. preserve frame count and timestamps in the default mode; not silently drop frames;
5. produce a schema-valid robot motion with finite normalized values and the correct joint order/length;
6. report `target-unreachable`, `limit-clamped`, `unmapped-slot` and similar conditions in `diagnostics` with severity, effect, frame/slot/joint where applicable, and a stable code;
7. include provenance sufficient to reproduce the input binding (input motion id/hash, profile id/version/hash, bridge id/version, timestamp);
8. state no safety or physical-feasibility guarantee.

For `direct`, the bridge uses the single listed joint as the slot's primary DOF. For `chain`, it uses all listed joints as the slot's primary chain, distributing motion by its documented algorithm. For `ik`, it treats `target_frame` as the task target and uses the listed joints when supplied. For `root` (only valid for `hips`), the bridge maps the pelvis transform to the robot base/root; for `ignore`, it does not claim the slot as a controlled target.

### 9.3 Solver freedom and quality

OHIS 0.1.0 deliberately does not specify inverse kinematics, pose retargeting, scaling, contact handling or tracking metrics. Two bridges may produce different but conformant trajectories. A conformance claim MUST NOT be interpreted as a quality comparison. A future version may add metrics; none are defined here.

### 9.4 Error and limit handling

A bridge MAY clamp a joint value or drop an unreachable constraint only if it records a `diagnostics` entry with severity `warning` or `error`, a stable machine-readable `code`, the `effect` (`clamped`, `dropped`, `ignored` or `none`), and the frame index and affected slot/joint where applicable. A diagnostic that authorizes a joint-limit clamp MUST have `effect: "clamped"`, a matching frame index and joint name, and severity `warning` or `error`; OHIS 0.1.0 does not treat arbitrary code strings or severity `info` as a limit override. A bridge MUST fail (not emit a misleading success) when:

- the input is invalid;
- the profile cannot satisfy required mappings;
- a core slot has no mapping and no documented ignore policy;
- a produced value is non-finite;
- the output cannot satisfy declared limits and clamping is not explicitly enabled.

The sample diagnostics schema is part of [`motion.schema.json`](../schemas/motion.schema.json). Codes are application-defined strings; examples include `LIMIT_CLAMPED`, `TARGET_UNREACHABLE`, `SLOT_IGNORED`, `PROFILE_MISMATCH`.

### 9.5 Provenance content

Section 9.2 requires the provenance information. The following example illustrates one possible key layout, with `...` standing for each input file’s SHA-256 digest.

```json
{
  "provenance": {
    "bridge": { "name": "example-bridge", "version": "1.0.0" },
    "input_motion": { "id": "org.example.motion", "sha256": "..." },
    "robot_profile": { "id": "org.example.robot", "version": "1.0.0", "sha256": "..." },
    "generated_at": "2026-12-16T00:00:00Z"
  }
}
```

The reference validator checks the top-level `robot_profile` binding for robot motions. It does not require specific `provenance` keys or verify the provenance claims. The implementer reviews that evidence as part of the `bridge-conformant` self-attestation (§10).

## 10. Conformance

### 10.1 Levels

| Level | Applies to | Requirements |
|---|---|---|
| `profile-valid` | Robot profile | Schema + §7.8 semantic checks. |
| `motion-valid` | Human or robot motion | Schema + §5.5/§8 frame, time, quaternion, slot-set and binding checks; robot values within declared limits unless diagnosed. |
| `bridge-conformant` | Bridge + profile + declared test motions | Self-attested: the implementer validates robot motions for the declared test cases against the contract-level test set, preserves the frame/time contract, respects limits, reports diagnostics/provenance, and documents the test scope and evidence. No automated bridge harness is defined in 0.1.0. |
| `dynamic-verified` | Reserved | Not defined in 0.1.0. MUST NOT be claimed. |

A conformance report is a JSON document conforming to [`conformance-report.schema.json`](../schemas/conformance-report.schema.json). Reports are self-declared. No certification body, auditor or mark of approval is associated with OHIS 0.1.0. In 0.1.0, `bridge-conformant` is a self-attestation supported by the published test set; it is not independently audited and must not be read as proof of retargeting quality or safety.

### 10.2 Test obligations

- **Profile-valid**: the reference validator or an independent implementation checks all §7.8 conditions and produces a report with `level: profile-valid`.
- **Motion-valid**: schema; finite numbers; unit quaternions; strictly increasing times; constant optional-slot set; all core slots; robot profile binding and hash; joint count/order; limits.
- **Bridge-conformant**: the implementer validates a robot motion for each declared test case in the [bridge test set](../conformance/bridge/testset.json) within the declared profile scope. The implementer checks the profile hash, limits, diagnostics and provenance in the output. Frame count and timestamps are preserved unless a documented retiming mode is explicitly enabled. A bridge-conformant report MUST include a non-empty `scope` and implementation metadata. The bridge MUST NOT claim dynamic or safety verification.
- **Profile-valid** and **motion-valid** reports may be generated by third parties; a report that fails any test MUST use `result: fail` or `partial`.

### 10.3 Report language

A claim MUST use one of the exact forms:

- `OHIS 0.1.0 profile-valid (self-declared, scope: ...)`
- `OHIS 0.1.0 motion-valid (self-declared, scope: ...)`
- `OHIS 0.1.0 bridge-conformant (self-declared, profiles: ..., test set: ...)`

The word “certified”, “approved” or “licensed” MUST NOT be used for OHIS conformance. `OHIS-compatible` MUST NOT be used as a substitute for one of the defined levels.

### 10.4 Reference tooling

The source repository provides a dependency-light validator and test suite. Conformance to this document is determined by this document and its schemas, not by any specific implementation.

## 11. Relationship to other standards and ecosystems

OHIS is a **motion-layer profile**, not a replacement for any existing standard:

- **VRM 1.0 humanoid** defines humanoid bone names and hierarchy; OHIS-H15 reuses them so avatars can map into OHIS without renaming. VRM's avatar identity, expressions and physics are outside OHIS.
- **URDF, MJCF and USD** describe robot kinematics, dynamics, geometry and physics. OHIS profiles reference them and add semantic slot mappings.
- **SOMA / SOMA-X / SOMA Retargeter** provide a high-fidelity parametric human body model and a human-to-humanoid retargeter. OHIS can use SOMA as a human-side adapter; OHIS adds a vendor-neutral robot profile and exchange envelope. OHIS is not affiliated with or endorsed by NVIDIA.
- **SMPL, SMPL-X, MHR, ANNY and glTF/VRM** can serve as human-body sources through adapters; OHIS does not redistribute their model files.
- **OMG RoIS 2.0** standardizes human-robot interaction service messages. OHIS standardizes skeletal motion, not HRI services. They are complementary.
- **IEEE 3141-2026** addresses 3D body data terminology, metadata and interoperability. OHIS addresses motion-to-robot mapping, not body scanning/metadata.
- The committee draft **ISO/CD 26264-1** addresses humanoid robot dataset life cycles. OHIS motions can be used inside such datasets, but OHIS is not a dataset standard.
- **T/CAEE 060-2026 人型机器人互操作性与安全通用准则** is a Chinese group standard covering general humanoid interoperability and safety. OHIS is a separate, narrower motion-layer public draft and is not a safety standard or a substitute for it.
- **GB/T 48317.1—2026** addresses general requirements for humanoid robots. Robot safety standards such as [ISO 10218-1:2025](https://www.iso.org/standard/73933.html) and [ISO 13482:2014](https://www.iso.org/standard/53820.html) have distinct scopes. OHIS leaves the assessment of applicable requirements to the integrator.
- **ISO/IEC 19774 H-Anim** is a formal humanoid animation standard with a different history and ecosystem. Adapters may bridge H-Anim and OHIS.
- The **Humanoid Interop Standard (HIS)** draft focuses on robot capability manifests and LLM/VLA tool orchestration. OHIS focuses on skeletal motion; the two are complementary. OHIS is not affiliated with HIS.

This list is informative and does not exhaust related work.

**Naming note.** The acronym **OHIS** is also used by the unrelated **Open Headset Interconnect Standard** (headset/radio wiring). This specification is **OHIS (humanoid motion)**. Use the full title or the qualifier “humanoid motion” when the abbreviation could be ambiguous.

## 12. Governance, versioning and change process

OHIS 0.1.0 is maintained as an open specification in its source repository. Initial editors are listed as “OHIS Contributors”; a neutral maintainer group is intended. The specification is licensed under Apache-2.0; contributions are accepted under the same license with a Developer Certificate of Origin style sign-off.

Version numbering:

- `0.x.y`: public drafts; breaking changes are allowed.
- `1.0.0` is reserved for a stable version that has at least two independent implementations and at least three public robot profiles in distinct embodiments.
- A version of the OHIS payload is always declared in the `ohis` field (`"0.1.0"` in this document). It is separate from the profile's own `version` and from a motion's own `version`.

Changes SHOULD be proposed with a short design record and a conformance impact statement. Extension namespaces SHOULD be reverse-DNS. Compatibility with a future version is not guaranteed for 0.x drafts. The repository's `GOVERNANCE.md` and `CONTRIBUTING.md` provide operational details.

## 13. Safety, security and privacy

**Safety.** OHIS documents are kinematic references and semantic metadata. They are not control commands. A humanoid robot can injure people even when an OHIS document validates. Any use on physical hardware MUST be preceded by robot-specific analysis, simulation, limit checks, collision checks, monitoring, emergency stop design and applicable safety certification. This specification does not supply those.

**Security.** OHIS documents are untrusted input. Implementations MUST validate JSON against the schemas and semantic checks, MUST NOT execute embedded scripts or expression languages, and MUST enforce resource limits for untrusted files. Hash checks provide integrity only relative to a trusted hash source; they are not signatures.

**Privacy.** Human motion, skeleton and video-derived data can be biometric or identifying. Producers MUST have appropriate legal basis and consent, MUST declare licenses, and SHOULD collect only what is needed. OHIS provides no anonymization or data-retention mechanism.

**Warranty.** The specification and reference artifacts are provided “as is”, without warranty of any kind. See the repository LICENSE.

## 14. References

Normative references:

- RFC 2119, *Key words for use in RFCs to Indicate Requirement Levels* — <https://www.rfc-editor.org/rfc/rfc2119.html>
- RFC 8174, *Ambiguity of Uppercase vs Lowercase in RFC 2119 Key Words* — <https://www.rfc-editor.org/rfc/rfc8174.html>
- JSON Schema 2020-12 — <https://json-schema.org/draft/2020-12/schema>
- glTF 2.0, coordinate systems and quaternion conventions — <https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html>
- VRM 1.0 humanoid — <https://github.com/vrm-c/vrm-specification/blob/master/specification/VRMC_vrm-1.0/humanoid.md>
- ROS REP 103, *Standard Units of Measure and Coordinate Conventions* — <https://www.ros.org/reps/rep-0103.html>
- URDF — <https://wiki.ros.org/urdf>
- MJCF — <https://mujoco.readthedocs.io/en/stable/XMLreference.html>

Informative references:

- NVIDIA SOMA-X — <https://github.com/NVlabs/SOMA-X>; SOMA Retargeter — <https://github.com/NVIDIA/soma-retargeter>
- OMG Robotic Interaction Service (RoIS) 2.0 — <https://www.omg.org/spec/RoIS/2.0/>
- IEEE 3141-2026, *IEEE Standard for 3D Body Processing* — <https://standards.ieee.org/ieee/3141/10825/>
- ISO/CD 26264-1, *Humanoid robot datasets — Part 1: General requirements* — <https://www.iso.org/standard/93011.html>
- GB/T 48317.1—2026, *人形机器人技术要求 第1部分：总则* — <https://openstd.samr.gov.cn/bzgk/std/newGbInfo?hcno=32AB881AF970A02B4DE3DFC4984EFD52>
- T/CAEE 060-2026, *人型机器人互操作性与安全通用准则* — <https://www.ttbz.org.cn/standardDetail/97d5dfe73aa7424b96af6492e346ae66.html>
- ISO/IEC 19774-1:2019, *Part 1: Humanoid animation (HAnim) architecture* — <https://www.iso.org/standard/64788.html>
- Humanoid Interop Standard (HIS), draft — <https://humanoidmetric.com/standard>
- Open Headset Interconnect Standard (unrelated acronym) — <https://github.com/open-headset-interconnect-standard/>

---

## Appendix A. Recommended adapter mappings (informative)

This appendix is a convenience, not a certification of any mapping. Adapters MUST verify the mapping and T-pose against their own source.

| OHIS slot | VRM 1.0 humanoid | Unity `HumanBodyBones` | SOMA 30-joint names | Mixamo (prefix omitted) |
|---|---|---|---|---|
| `hips` | `hips` | `Hips` | `Hips` | `Hips` |
| `spine` | `spine` | `Spine` | `Spine1` | `Spine` |
| `chest` | `chest` | `Chest` | `Spine2` | `Spine1` |
| `upperChest` | `upperChest` | `UpperChest` | `Chest` | `Spine2` |
| `neck` | `neck` | `Neck` | `Neck1` | `Neck` |
| `head` | `head` | `Head` | `Head` | `Head` |
| `leftShoulder` | `leftShoulder` | `LeftShoulder` | `LeftShoulder` | `LeftShoulder` |
| `leftUpperArm` | `leftUpperArm` | `LeftUpperArm` | `LeftArm` | `LeftArm` |
| `leftLowerArm` | `leftLowerArm` | `LeftLowerArm` | `LeftForeArm` | `LeftForeArm` |
| `leftHand` | `leftHand` | `LeftHand` | `LeftHand` | `LeftHand` |
| `rightShoulder` | `rightShoulder` | `RightShoulder` | `RightShoulder` | `RightShoulder` |
| `rightUpperArm` | `rightUpperArm` | `RightUpperArm` | `RightArm` | `RightArm` |
| `rightLowerArm` | `rightLowerArm` | `RightLowerArm` | `RightForeArm` | `RightForeArm` |
| `rightHand` | `rightHand` | `RightHand` | `RightHand` | `RightHand` |
| `leftUpperLeg` | `leftUpperLeg` | `LeftUpperLeg` | `LeftLeg` | `LeftUpLeg` |
| `leftLowerLeg` | `leftLowerLeg` | `LeftLowerLeg` | `LeftShin` | `LeftLeg` |
| `leftFoot` | `leftFoot` | `LeftFoot` | `LeftFoot` | `LeftFoot` |
| `leftToes` | `leftToes` | `LeftToes` | `LeftToeBase` | `LeftToeBase` |
| `rightUpperLeg` | `rightUpperLeg` | `RightUpperLeg` | `RightLeg` | `RightUpLeg` |
| `rightLowerLeg` | `rightLowerLeg` | `RightLowerLeg` | `RightShin` | `RightLeg` |
| `rightFoot` | `rightFoot` | `RightFoot` | `RightFoot` | `RightFoot` |
| `rightToes` | `rightToes` | `RightToes` | `RightToeBase` | `RightToeBase` |
| `leftEye` | `leftEye` | `LeftEye` | `LeftEye` | — |
| `rightEye` | `rightEye` | `RightEye` | `RightEye` | — |
| `jaw` | `jaw` | `Jaw` | `Jaw` | — |

Notes:

- SOMA names above are those of a 30-joint subset used by several NVIDIA motion tools; the full SOMA skeleton has more spine, twist, finger and toe joints. The SOMA names are informative; validate against the SOMA version you use.
- VRM 1.0 and Unity required sets differ in optional bone treatment; the OHIS-H15 set is the VRM 1.0 required set. `neck` is optional in OHIS but required in VRM 0.x; adapters must handle both.
- `leftHand`/`rightHand` are wrist joints. Finger mapping is out of scope for 0.1.0.
- SOMA's native character frame is Y-up; see §5.2.

## Appendix B. Example files

- [`../examples/robots/toy12/toy12.urdf`](../examples/robots/toy12/toy12.urdf) — synthetic 12-joint robot.
- [`../examples/robots/toy12/toy12.ohis-profile.json`](../examples/robots/toy12/toy12.ohis-profile.json) — profile-valid example.
- [`../examples/motions/human_tpose.ohis.json`](../examples/motions/human_tpose.ohis.json) — one-frame T-pose motion.
- [`../examples/motions/human_arms.ohis.json`](../examples/motions/human_arms.ohis.json) — three-frame human arms motion.
- [`../examples/motions/toy12_demo.ohis.json`](../examples/motions/toy12_demo.ohis.json) — robot trajectory sample.
- [`../examples/reports/toy12_profile-valid.ohis-report.json`](../examples/reports/toy12_profile-valid.ohis-report.json) — profile-valid report example.
- [`../examples/reports/human_tpose_motion-valid.ohis-report.json`](../examples/reports/human_tpose_motion-valid.ohis-report.json) — human motion-valid report example.
- [`../examples/reports/toy12_demo_motion-valid.ohis-report.json`](../examples/reports/toy12_demo_motion-valid.ohis-report.json) — robot motion-valid report example.

## Appendix C. Conformance checklist

- [ ] `ohis` equals the claimed specification version.
- [ ] All required fields are present and no unknown fields exist outside `extensions`.
- [ ] Units/frame are OHIS-CF, metres, radians, seconds.
- [ ] Every quaternion is normalized and every number is finite.
- [ ] Human motion has all OHIS-H15 slots in every frame with a constant optional-slot set.
- [ ] Robot profile has all OHIS-H15 slot declarations, valid joint order, correct DOF and valid limits/axes.
- [ ] Source hash matches the source file; URDF joint names/types/limits agree.
- [ ] Robot motion's profile reference (id, version, hash) matches.
- [ ] Robot joint values count, order and limits are valid.
- [ ] Bridge output includes provenance and diagnostics for clamping/unreachable constraints.
- [ ] The claim uses an exact conformance level and says “self-declared”; no safety or certification claim is made.

## Appendix D. Change log

- **0.1.0 (2026-12-16)** — first public draft: OHIS-CF, OHIS-H15 slot vocabulary, robot profile, human/robot motion schemas, bridge contract, conformance levels, reference validator, examples, mapping tables, AI-discovery pack.
