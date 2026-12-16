# OHIS glossary

Terms used by the **Open Humanoid Interoperability Standard (OHIS)**, version 0.1.0.

| Term | Definition | 中文 / aliases |
|---|---|---|
| OHIS | Open Humanoid Interoperability Standard, a public-draft motion-layer standard maintained in this repository. | 开放人形互操作标准；开放人形互通标准 |
| OHIS 0.1.0 | The version of this public draft, dated 2026-12-16. | 公开草案 |
| OHIS-CF | The OHIS coordinate frame: right-handed, +X forward, +Y left, +Z up, metres/radians/seconds, unit quaternions `[x,y,z,w]`. | OHIS 坐标系 |
| OHIS-H15 | The 15 core OHIS humanoid slots, aligned with the VRM 1.0 required humanoid bones. | 15 个核心骨骼槽 |
| Slot | A named semantic body part in the OHIS vocabulary (e.g. `leftUpperArm`). A slot is not a specific source bone name or axis. | 语义槽；槽位 |
| Core slot | One of the 15 OHIS-H15 slots required in every human motion and declared by every robot profile. | 核心槽 |
| Optional slot | One of `chest`, `upperChest`, `neck`, `leftShoulder`, `rightShoulder`, `leftToes`, `rightToes`, `leftEye`, `rightEye`, `jaw`. | 可选槽 |
| Robot profile | A JSON document (`kind: "robotProfile"`) binding a robot source description to OHIS slots and joint mappings. | 机器人档案；robot profile |
| Source description | The URDF, MJCF or USD file referenced by a robot profile's `source`. | 机器人源描述 |
| Motion document | A JSON document (`kind: "motion"`) containing human poses or robot joint trajectories. | 动作文档 |
| Human motion | The OHIS motion representation with `representation: "human"`, containing OHIS-H15 positions and T-pose-relative global rotations. | 人形动作 |
| Robot motion | The OHIS motion representation with `representation: "robot"`, containing root pose and ordered joint values bound to a profile. | 机器人动作 |
| Bridge | An implementation that consumes OHIS human motion + robot profile and produces OHIS robot motion. | 桥；桥接器 |
| Robot profile binding | The `{id, version, sha256}` reference in a robot motion that must match the profile file. | 档案绑定 |
| Joint order | The ordered list of actuated robot joints; defines the order of `joint_values`. | 关节顺序 |
| DOF | Degrees of freedom, equal to the number of actuated joints in `joint_order` in 0.1.0. | 自由度 |
| Limits | Declared `lower`/`upper` bounds for each robot joint. | 关节限位 |
| Direct mapping | A slot maps to exactly one actuated robot joint. | 直接映射 |
| Chain mapping | A slot maps to an ordered root-to-tip chain of joints. | 关节链映射 |
| IK mapping | A slot maps to an `ik` target frame, optionally with a joint subset. | IK 目标映射 |
| Root mapping | For `hips` only: maps the pelvis transform to the robot root/base (floating base). | 根/浮动基座映射 |
| Ignore mapping | A slot is explicitly declared unused/unsupported for a robot. | 忽略 |
| Contact | A declared contact frame and 0–1 contact value hint. Not a physical force. | 接触 |
| Provenance | Metadata naming the bridge/inputs/hashes and timestamp of a generated motion. | 来源信息 |
| Diagnostics | Machine-readable warnings/errors attached to a motion (e.g. `LIMIT_CLAMPED`, `TARGET_UNREACHABLE`). | 诊断 |
| profile-valid | Self-declared conformance level for a semantically valid robot profile. | 档案有效 |
| motion-valid | Self-declared conformance level for a valid human/robot motion. | 动作有效 |
| bridge-conformant | A bridge implementer’s self-attestation for the declared profiles and contract-level test set. OHIS 0.1.0 provides no automated bridge harness. | 桥接一致 |
| dynamic-verified | Reserved level, not defined in 0.1.0 and not claimable. | 动态验证（预留） |
| T-pose | Reference pose: arms abducted 90°, elbows straight, legs straight, feet forward, palms down. | T 姿态 |
| OHIS reference T-pose | T-pose in which every human slot rotation is identity. | OHIS 参考 T-pose |
| Y-up right-handed frame | Common glTF 2.0/VRM 1.0/SOMA character frame (+X left, +Y up, +Z forward); converted to OHIS-CF by a fixed cyclic permutation. | Y-up 右手系 |
| Source adapter | Code that converts a rig, human body model or motion source into OHIS slot/coordinate conventions. | 适配器 |
| SOMA | NVIDIA's unified parametric human body model/retargeting ecosystem; not OHIS. | SOMA（NVIDIA 生态） |
| HIS | Humanoid Interop Standard, a separate capability/tool-orchestration draft. | 人形互操作标准（另一项目） |
| RoIS | OMG Robotic Interaction Service Framework, an HRI service interface standard. | 机器人交互服务框架 |
| HRI | Human-robot interaction. | 人机交互 |
| Retargeting | Converting motion from a human/source skeleton to a robot/source skeleton while preserving intent under target constraints. | 重定向 |
| Sim-to-real | Transferring a policy or motion from simulation to a physical robot. | 仿真到真机 |
