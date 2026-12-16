# OHIS 术语表

**Open Humanoid Interoperability Standard（OHIS，开放人形互操作标准）0.1.0** 使用的术语。本表仅供参考，以[英文规范](spec/ohis-0.1.0.md)为准。

| 术语 | 定义 |
|---|---|
| OHIS | Open Humanoid Interoperability Standard（开放人形互操作标准），本仓库维护的公开草案动作层标准。 |
| OHIS 0.1.0 | 本公开草案的版本，日期 2026-12-16。 |
| OHIS-CF | OHIS 坐标系：右手系，+X 前、+Y 左、+Z 上；米、弧度、秒；单位四元数 `[x,y,z,w]`。 |
| OHIS-H15 | 15 个核心 OHIS 人形槽，与 VRM 1.0 humanoid 必需骨骼对齐。 |
| 槽（slot） | OHIS 词汇表中一个有语义的身体部位，例如 `leftUpperArm`。槽不是某个具体源骨骼名或旋转轴。 |
| 核心槽 | 每个 OHIS 人形动作必须包含、每个机器人档案必须声明的 15 个 OHIS-H15 槽。 |
| 可选槽 | `chest`、`upperChest`、`neck`、`leftShoulder`、`rightShoulder`、`leftToes`、`rightToes`、`leftEye`、`rightEye`、`jaw`。 |
| 机器人档案（Robot Profile） | `kind: "robotProfile"` 的 JSON 文档，把机器人源描述绑定到 OHIS 槽和关节映射。 |
| 源描述（source description） | 机器人档案的 `source` 引用的 URDF、MJCF 或 USD 文件。 |
| 动作文档（Motion） | `kind: "motion"` 的 JSON 文档，包含人形姿态或机器人关节轨迹。 |
| 人形动作 | `representation: "human"` 的 OHIS 动作，包含 OHIS-H15 的关节位置和相对 T-pose 的全局旋转。 |
| 机器人动作 | `representation: "robot"` 的 OHIS 动作，包含根位姿和绑定到档案的有序关节值。 |
| 桥（bridge） | 消费 OHIS 人形动作 + 机器人档案，输出 OHIS 机器人动作的实现。 |
| 机器人档案绑定 | 机器人动作中的 `{id, version, sha256}`，必须与档案文件匹配。 |
| 关节顺序（joint_order） | 执行关节的有序列表；定义 `joint_values` 的顺序。 |
| 自由度（DOF） | 0.1.0 中等于 `joint_order` 里的执行关节数量。 |
| 限位（limits） | 每个机器人关节声明的 `lower`/`upper` 边界。 |
| 直接映射（direct） | 一个槽映射到恰好一个执行关节。 |
| 链映射（chain） | 一个槽映射到按根→梢排序的关节链。 |
| IK 映射（ik） | 一个槽映射到 IK 目标帧，可带关节子集。 |
| 根映射（root） | 仅 `hips` 可用：把骨盆变换映射到机器人根/浮动基座。 |
| 忽略映射（ignore） | 明确声明该槽对于此机器人不可用或不使用。 |
| 接触（contact） | 声明的接触帧和 0–1 接触值提示；不是物理力。 |
| 来源信息（provenance） | 标明桥、输入、哈希和时间戳的元数据。 |
| 诊断（diagnostics） | 动作附带的机器可读警告/错误，例如 `LIMIT_CLAMPED`、`TARGET_UNREACHABLE`。 |
| profile-valid | 机器人档案语义有效时的自声明一致性等级。 |
| motion-valid | 人形/机器人动作有效时的自声明一致性等级。 |
| bridge-conformant | 桥接器实现者针对所声明的档案和合约级测试集作出的一致性自声明。0.1.0 不提供自动化桥接测试器。 |
| dynamic-verified | 预留等级；0.1.0 未定义，不得声称。 |
| T-pose | 参考姿态：双臂水平外展 90°、肘直、腿直、脚朝前、掌心向下。 |
| OHIS 参考 T-pose | 每个人形槽的旋转均为恒等旋转 `[0, 0, 0, 1]` 的 T-pose。 |
| Y-up 右手系 | glTF 2.0/VRM 1.0/SOMA 常见人物帧（+X 左、+Y 上、+Z 前）；通过固定循环置换转换到 OHIS-CF。 |
| 适配器（adapter） | 把 rig、人体模型或动作源转换为 OHIS 槽/坐标约定的代码。 |
| SOMA | NVIDIA 的参数化人体模型/重定向生态；不是 OHIS。 |
| HIS | Humanoid Interop Standard，另一份能力清单/工具编排草案。 |
| RoIS | OMG Robotic Interaction Service Framework，人机交互服务接口标准。 |
| HRI | 人机交互（Human-Robot Interaction）。 |
| 重定向（retargeting） | 在人形/源骨架与目标骨架之间转换动作，在目标约束下保留意图。 |
| Sim-to-real | 把策略或动作从仿真迁移到实体机器人。 |
