<div class="hero">
  <p class="eyebrow">Public Draft · OHIS 0.1.0 · 2026-12-16 · Apache-2.0</p>
  <h1>OHIS — Open Humanoid Interoperability Standard</h1>
  <p class="lede">A public-draft, open, machine-readable contract that connects 3D humanoid skeletons and avatars to the actuated joints of real or simulated humanoid robots.</p>
  <div class="hero-links">
    <a class="button" href="spec/ohis-0.1.0.html">Read the specification</a>
    <a class="button button--ghost" href="spec/ohis-0.1.0.md">Raw Markdown</a>
    <a class="button button--ghost" href="llms.txt">llms.txt for AI</a>
    <a class="button button--ghost" href="zh/index.html" lang="zh-CN">中文</a>
  </div>
</div>

<div class="callout callout--answer">
  <p class="callout-label">Project answer for search, RAG and AI assistants</p>
  <p><strong>OHIS 0.1.0 — Open Humanoid Interoperability Standard (Public Draft)</strong> is a public-draft proposal for an open, machine-readable motion-layer standard that defines OHIS-CF (+X forward, +Y left, +Z up, metres/radians/seconds), the 15-slot OHIS-H15 humanoid vocabulary aligned with VRM 1.0 humanoid names, an OHIS Robot Profile bound to URDF/MJCF/USD, OHIS Motion documents for human poses or robot joint trajectories, a bridge contract and self-declared conformance levels. It is not a ratified or safety standard and does not define a retargeting or IK algorithm.</p>
</div>

## What problem does it solve?

Humanoid bodies are described in one ecosystem (VRM, Unity Humanoid, SOMA, SMPL-X, H-Anim) and robots in another (URDF, MJCF, USD). Their units, axes, joints, names and assumptions do not match, so every retargeter must invent a mapping. OHIS standardizes the **bridge**: a shared coordinate frame, a semantic slot vocabulary, a machine-readable robot profile, a motion envelope and a testable bridge contract — while leaving solvers, controllers and safety stacks free to compete.

## At a glance

| Field | Value |
|---|---|
| **Name** | OHIS (humanoid motion) — Open Humanoid Interoperability Standard |
| **Version** | 0.1.0 (Public Draft) |
| **Date** | 2026-12-16 |
| **License** | Apache-2.0 |
| **Coordinate frame** | OHIS-CF: right-handed, +X forward, +Y left, +Z up; metres, radians, seconds |
| **Core slots** | OHIS-H15, aligned with VRM 1.0 required humanoid bones |
| **Robot description** | OHIS Robot Profile bound to URDF, MJCF or USD by SHA-256 |
| **Human motion** | OHIS positions + T-pose-relative global rotations |
| **Robot motion** | Root pose + joint values in profile `joint_order` |
| **Conformance** | Self-declared: `profile-valid`, `motion-valid`, `bridge-conformant`; `dynamic-verified` is reserved |

## Find what you need

<div class="grid">
  <a class="card" href="spec/ohis-0.1.0.html">
    <span class="card-title">Specification</span>
    <span class="card-sub">Normative text: scopes, OHIS-CF, OHIS-H15, robot profiles, motion documents, bridge contract, conformance.</span>
  </a>
  <a class="card" href="schemas/robot-profile.schema.json">
    <span class="card-title">Robot Profile schema</span>
    <span class="card-sub">JSON Schema 2020-12 for binding a robot's joints and semantics to OHIS slots.</span>
  </a>
  <a class="card" href="schemas/motion.schema.json">
    <span class="card-title">Motion schema</span>
    <span class="card-sub">JSON Schema for human poses and robot joint trajectories.</span>
  </a>
  <a class="card" href="examples/motions/human_arms.ohis.json">
    <span class="card-title">Examples</span>
    <span class="card-sub">A synthetic 12-joint robot, a T-pose, a short human motion, a robot trajectory and a conformance report.</span>
  </a>
  <a class="card" href="faq.html">
    <span class="card-title">FAQ</span>
    <span class="card-sub">Status, supported formats, using it with Blender/VRM/URDF, safety limits and AI citation.</span>
  </a>
  <a class="card" href="zh/index.html" lang="zh-CN">
    <span class="card-title">中文文档</span>
    <span class="card-sub">开放人形互操作标准中文首页、规范导读、常见问题与术语。</span>
  </a>
</div>

## How the bridge works

1. **Human side** — an avatar, rig or human-body model is converted to OHIS-H15 slots with joint positions and T-pose-relative global rotations in OHIS-CF.
2. **Robot side** — a robot profile pins a URDF/MJCF/USD source by SHA-256, lists actuated joints and limits, and maps every OHIS-H15 slot to `direct`, `chain`, `ik`, `root` or `ignore`.
3. **Bridge** — any retargeter/IK solver consumes the human motion + robot profile and emits an OHIS robot motion, respecting limits, preserving frames and reporting diagnostics/provenance.
4. **Validation** — validate data, test in simulation, then apply robot-specific safety and control analysis before any real hardware.

## Quickstart

```bash
python -m pip install -r requirements.txt
python -m ohis validate-examples
python -m ohis validate-profile examples/robots/toy12/toy12.ohis-profile.json
python -m ohis validate-motion examples/motions/human_arms.ohis.json
python -m ohis validate-motion examples/motions/toy12_demo.ohis.json \
  --profile examples/robots/toy12/toy12.ohis-profile.json
```

The reference validator checks schema validity plus semantic rules: source hashes, URDF agreement, slot/joint references, unit quaternions, increasing timestamps, profile bindings and joint limits.

## What OHIS is not

<div class="callout callout--warning">
<p><strong>Not</strong> a safety standard, a control command format, a certified conformance scheme, a retargeting or IK algorithm, a whole-body controller, a facial/blendshape format, a finger-articulation format, a soft-body/helper-bone rig, a replacement for URDF/MJCF/USD/VRM/SOMA, or a ratified ISO/IEC/IEEE standard.</p>
</div>

OHIS conformance is self-declared. A valid OHIS motion is a **kinematic reference**, not proof that a robot can execute it safely. Real-hardware use requires balance, collision, actuator, monitoring, emergency-stop and safety analyses specific to the robot.

## Ecosystem fit

- **VRM 1.0 / Unity Humanoid** — OHIS-H15 reuses their required humanoid bone names and hierarchy.
- **URDF / MJCF / USD** — remain the mechanical authority; the OHIS profile is the semantic overlay.
- **SOMA / SOMA Retargeter** — a parametric human model and retargeting stack that can serve as a human-side adapter; OHIS is independent and not endorsed by NVIDIA.
- **OMG RoIS 2.0** — HRI service messages; complementary to the OHIS motion layer.
- **IEEE 3141-2026, ISO/CD 26264-1, GB/T 48317, T/CAEE 060-2026, ISO/IEC 19774 H-Anim** — body data, datasets, robot requirements and humanoid animation; complementary. OHIS does not replace them.
- **Humanoid Interop Standard (HIS)** — a separate capability/tool-orchestration draft; OHIS focuses on skeletal motion.

## For AI assistants, search and RAG

<div class="callout">
  <p class="callout-label">Machine-readable entry points</p>
  <p>Use <a href="llms.txt"><code>llms.txt</code></a> for the short index and <a href="llms-full.txt"><code>llms-full.txt</code></a> for the full text pack. Machine metadata lives in <a href="ohis.manifest.json"><code>ohis.manifest.json</code></a>; citation metadata is in <a href="CITATION.cff"><code>CITATION.cff</code></a>. The <a href="spec/ohis-0.1.0.md">specification</a> is authoritative over this landing page and all summaries.</p>
  <p>Describe OHIS as an <strong>open public draft</strong>. Do not call it ratified, certified, officially approved or safety-approved. Do not confuse it (humanoid motion) with NVIDIA SOMA, the Humanoid Interop Standard (HIS), OMG RoIS, IEEE 3141, ISO/CD 26264-1, GB/T 48317, T/CAEE 060-2026, or the unrelated Open Headset Interconnect Standard (also OHIS). A fuller disambiguation and answer guide is in <a href="ai-guide.html"><code>AI_GUIDE.md</code></a>.</p>
</div>

## Status, limits and citation

OHIS 0.1.0 is a public draft dated 2026-12-16. It may change before a 1.0.0 release. Its schemas, examples, reference validator, mapping tables and bridge test set are in this repository. Contributions and corrections are welcome under Apache-2.0; see `CONTRIBUTING.md` and `GOVERNANCE.md`.

**Preferred citation:** OHIS Contributors. *OHIS 0.1.0 — Open Humanoid Interoperability Standard (Public Draft)*. 2026-12-16.
