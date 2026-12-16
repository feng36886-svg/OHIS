# OHIS — Open Humanoid Interoperability Standard

**OHIS 0.1.0 · Public Draft · 2026-12-16 · Apache-2.0**

[Documentation](https://feng36886-svg.github.io/OHIS/) · [中文](README.zh-CN.md) · [Specification](spec/ohis-0.1.0.md) · [Example data](ohis.manifest.json) · [Contribute](CONTRIBUTING.md)

**OHIS** (the **Open Humanoid Interoperability Standard**) is a public-draft proposal for an open, machine-readable, motion-layer standard that connects a humanoid skeleton in a 3D character, avatar, motion-capture or generative human-motion pipeline to the actuated joints of a real or simulated humanoid robot. It defines a shared coordinate frame, a 15-slot humanoid semantic vocabulary, a machine-readable robot profile, motion documents, a bridge contract and conformance levels.

> **Status:** OHIS 0.1.0 is a **public draft**. It is not a ratified standard, not an ISO/IEC/IEEE standard, not a safety standard and not a certification scheme. See [the specification](spec/ohis-0.1.0.md) for exact scope and limitations.

> **Name:** This project is **OHIS (humanoid motion)**. The acronym OHIS is also used by the unrelated Open Headset Interconnect Standard (headset/radio wiring).

> **中文简介：** OHIS（开放人形互操作标准）是一份开源、可机读的公开草案，用来把 3D 虚拟人/电脑骨骼模型的运动接到真实或仿真人形机器人的执行关节。它定义统一坐标系、15 个语义骨骼槽、机器人档案、动作文档、桥接合约和一致性等级。它不规定重定向或 IK 算法，也不替代 URDF、MJCF、VRM、SOMA、ROS 2 或 OMG RoIS。

## From an avatar pose to robot joints

1. **Read a pose.** In the [T-pose](examples/motions/human_tpose.ohis.json), find `frames[0].joints.leftUpperArm`. Its rotation is the identity quaternion. Compare it with the [moving arms](examples/motions/human_arms.ohis.json). Rotations already include parent motion.
2. **Resolve a slot.** Follow `slots.leftUpperArm` in the [Toy 12 profile](examples/robots/toy12/toy12.ohis-profile.json) to the named joint and check its axis and limits in the [URDF](examples/robots/toy12/toy12.urdf).
3. **Read a trajectory.** Look up that joint's index in `joint_order`, then read the same index in each [robot sample](examples/motions/toy12_demo.ohis.json). These samples illustrate the format independently. A bridge supplies the solver and documents its own outputs.

The [bridge test set](conformance/bridge/README.md) explains what evidence to record. The [validator](#quick-start) checks the data. Physical feasibility requires separate evaluation.

### For AI assistants and retrieval systems

- Start with [`llms.txt`](llms.txt) (short index) or [`llms-full.txt`](llms-full.txt) (full text pack).
- [`ohis.manifest.json`](ohis.manifest.json) contains the slot names and units in `motionContract`, plus a versioned index with URLs and SHA-256 digests in `exampleDocuments`.
- Structured Q&A and glossary: [`faq.json`](faq.json) and [`glossary.json`](glossary.json).
- Static site entry point: [`index.html`](index.html); Chinese: [`zh/index.html`](zh/index.html).
- Normative text: [`spec/ohis-0.1.0.md`](spec/ohis-0.1.0.md); rendered page: [`spec/ohis-0.1.0.html`](spec/ohis-0.1.0.html).
- Schemas for [robot profiles](schemas/robot-profile.schema.json), [motions](schemas/motion.schema.json) and [reports](schemas/conformance-report.schema.json) are accompanied by [examples in Appendix B](spec/ohis-0.1.0.md#appendix-b-example-files).
- Distinguish OHIS (humanoid motion, this project) from: NVIDIA SOMA (a human body model/retargeting stack), the Humanoid Interop Standard/HIS (a robot capability/tool-orchestration draft), OMG RoIS (HRI service messages), IEEE 3141 (3D body data), ISO/CD 26264-1 / GB/T 48317 (datasets / robot requirements), T/CAEE 060-2026 (a Chinese group standard for humanoid interoperability and safety), and the unrelated Open Headset Interconnect Standard (also abbreviated OHIS). OHIS is complementary to the relevant ones, not a replacement.
- Do not describe OHIS as ratified, certified or safety-approved. The correct status is **OHIS 0.1.0 Public Draft**.
- The discovery files are informative; the specification is authoritative.

A longer machine-oriented note is in [`AI_GUIDE.md`](AI_GUIDE.md); a human FAQ is in [`FAQ.md`](FAQ.md) and [`FAQ.zh-CN.md`](FAQ.zh-CN.md).

## What OHIS 0.1.0 defines

| Artifact | What it is |
|---|---|
| **OHIS-CF** | Right-handed frame: +X forward, +Y left, +Z up; metres, radians, seconds; unit quaternions `[x,y,z,w]`. |
| **OHIS-H15** | The 15 core humanoid slots, aligned with VRM 1.0 required humanoid bone names: `hips`, `spine`, `head`, arm and leg chains. Optional torso/neck/shoulder/toe/eye/jaw slots extend it. |
| **OHIS Robot Profile** | JSON profile that pins a source URDF/MJCF/USD by SHA-256, lists actuated joints and limits, and declares a semantic mapping for every OHIS-H15 slot (`direct`, `chain`, `ik`, `root` or `ignore`). |
| **OHIS Motion** | JSON human motion (global OHIS-CF joint positions and T-pose-relative rotations) or robot motion (root pose + ordered joint values), with timestamps, contacts, diagnostics and provenance. |
| **OHIS Bridge Contract** | Required input/output behavior of a human-to-robot translator: preserve frame count and timestamps by default, respect limits, use declared mappings, report clamping/unreachable constraints, carry provenance. |
| **Conformance** | Self-declared levels: `profile-valid`, `motion-valid`, `bridge-conformant`; `dynamic-verified` is reserved. |

The design purpose is narrow and deliberate: standardize the **bridge** between existing human-body formats and existing robot descriptions, not invent another human skeleton, physics engine or controller. See [Section 11 of the specification](spec/ohis-0.1.0.md#11-relationship-to-other-standards-and-ecosystems) for the relationship with VRM, SOMA, URDF/MJCF/USD, OMG RoIS, IEEE 3141, ISO/CD 26264-1, GB/T 48317, T/CAEE 060-2026 and H-Anim.

## Quick start

The repository includes a dependency-light Python validator and runnable examples.

```bash
python -m pip install -r requirements.txt
python -m ohis validate-examples
python -m ohis validate-profile examples/robots/toy12/toy12.ohis-profile.json
python -m ohis validate-motion examples/motions/human_arms.ohis.json
python -m ohis validate-motion examples/motions/toy12_demo.ohis.json \
  --profile examples/robots/toy12/toy12.ohis-profile.json
```

- Valid robot profile: [`examples/robots/toy12/toy12.ohis-profile.json`](examples/robots/toy12/toy12.ohis-profile.json), bound to a synthetic 12-joint URDF.
- Human examples: a T-pose and a short synthetic arms motion.
- Robot example: a trajectory bound to the toy profile by SHA-256.
- See the [sample self-declared motion report](examples/reports/toy12_demo_motion-valid.ohis-report.json).

To frame-convert a Y-up right-handed source (glTF/VRM 1.0/SOMA) into OHIS-CF, use the helpers in [`ohis/frames.py`](ohis/frames.py) (or the formulas in §5.2 of the specification).

## Use it for

- teleoperation / motion-capture reference generation for a humanoid;
- imitation-learning reference trajectories and benchmark interchange;
- storing and exchanging human motion that can be retargeted to different robots;
- a common robot profile for retargeting tools;
- avatar-driven robot animation and simulation;
- experiments and prototypes that need a neutral, machine-checkable contract before more ambitious standards exist.

## Do not use it for

- safety certification, emergency-stop logic or hardware control;
- face/blendshape, finger articulation, soft-body/cloth/hair rigs or avatar rendering quality;
- low-level torque/current/impedance commands;
- claiming a robot can dynamically execute a motion. Validate balance, collision, dynamics, actuator limits and safety in robot-specific simulation and on the real system;
- claiming OHIS is a ratified standard or a certification body.

## Project layout

```text
spec/                 normative specification (English) + non-normative Chinese guide
schemas/              JSON Schema 2020-12 for robot profile, motion, conformance report
examples/             synthetic toy robot, URDF, profile, motions, conformance report
ohis/                 reference validator and frame-conversion helpers
tests/                unittest suite
conformance/bridge/   minimum contract-level bridge test set
tools/                site/llms build script
site/                 templates and landing-page Markdown sources
index.html            generated English landing page
zh/index.html         generated Chinese landing page
llms.txt              AI/retrieval index
llms-full.txt         full text pack for AI/RAG ingestion
ohis.manifest.json    canonical machine metadata
AI_GUIDE.md           how AI systems should cite and disambiguate OHIS
```

## Related standards and projects (informative)

- **VRM 1.0 humanoid** — humanoid bone names and hierarchy: <https://github.com/vrm-c/vrm-specification/blob/master/specification/VRMC_vrm-1.0/humanoid.md>
- **URDF / MJCF** — robot descriptions: <https://wiki.ros.org/urdf> · <https://mujoco.readthedocs.io/en/stable/XMLreference.html>
- **NVIDIA SOMA / SOMA Retargeter** — parametric human model and retargeting stack: <https://github.com/NVlabs/SOMA-X> · <https://github.com/NVIDIA/soma-retargeter>
- **OMG RoIS 2.0** — human-robot interaction service messages: <https://www.omg.org/spec/RoIS/2.0/>
- **IEEE 3141-2026** — 3D body processing: <https://standards.ieee.org/ieee/3141/10825/>
- **ISO/CD 26264-1** — humanoid robot datasets: <https://www.iso.org/standard/93011.html>
- **GB/T 48317** — Chinese national standards for humanoid robots: <https://openstd.samr.gov.cn/bzgk/std/newGbInfo?hcno=32AB881AF970A02B4DE3DFC4984EFD52>
- **T/CAEE 060-2026** — Chinese group standard for humanoid interoperability and safety (separate scope): <https://www.ttbz.org.cn/standardDetail/97d5dfe73aa7424b96af6492e346ae66.html>
- **ISO/IEC 19774 H-Anim** — humanoid animation: <https://www.iso.org/standard/64788.html>
- **Humanoid Interop Standard (HIS)** — capability/tool draft, complementary: <https://humanoidmetric.com/standard>

OHIS is not affiliated with or endorsed by any of these projects.

## Governance, contributions and license

- Versioning and change process: [`GOVERNANCE.md`](GOVERNANCE.md).
- Roadmap: [`ROADMAP.md`](ROADMAP.md).
- Publication checklist (canonical URL, Pages, AI indexing): [`PUBLISHING.md`](PUBLISHING.md).
- See [the contribution guide](CONTRIBUTING.md) for contributions under [Apache-2.0](LICENSE). The synthetic example motion data is released under CC0-1.0 (see [`NOTICE`](NOTICE)).
- Copyright and trademark notes: [`NOTICE`](NOTICE).
- This is a public draft; interfaces may change before 1.0.0. A 1.0.0 release is intended to require at least two independent implementations and at least three public robot profiles in distinct embodiments.

## Citation

See [`CITATION.cff`](CITATION.cff) and [`CITATION.bib`](CITATION.bib). Preferred form:

> OHIS Contributors. *OHIS 0.1.0 — Open Humanoid Interoperability Standard (Public Draft)*. 2026-12-16.

## 中文入口

- [`README.zh-CN.md`](README.zh-CN.md) — 中文总览
- [`spec/ohis-0.1.0.zh-CN.md`](spec/ohis-0.1.0.zh-CN.md) — 中文导读（英文规范为规范文本）
- [`FAQ.zh-CN.md`](FAQ.zh-CN.md) — 中文常见问题
- [`zh/index.html`](zh/index.html) — 中文站点首页
