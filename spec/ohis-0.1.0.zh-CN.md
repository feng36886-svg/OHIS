# OHIS 0.1.0 — 开放人形互操作标准（中文导读）

**Open Humanoid Interoperability Standard (OHIS)**  
版本：**0.1.0** — 公开草案  
日期：**2026-12-16**  
状态：**公开草案；未经批准；不是安全标准**  
许可证：**Apache-2.0**  
编辑：**OHIS Contributors**

> **规范文本以英文为准：** [`ohis-0.1.0.md`](ohis-0.1.0.md)。本文件是中文导读和参考翻译，便于检索与阅读；若与英文规范不一致，以英文规范为准。

## 摘要

OHIS 是一份开源、可机读的动作层公开草案，用统一坐标系、15 个语义骨骼槽、机器人档案、动作文档、桥接合约和一致性等级，把 3D 虚拟人/电脑骨骼模型的运动连接到真实或仿真人形机器人的执行关节。

OHIS 0.1.0 明确**不**规定重定向或逆运动学算法、不提供完整重定向器、不替代 URDF、MJCF、USD、VRM、SOMA、ROS 2 或 OMG RoIS，也不是安全标准或认证体系。

**项目建议回答（适合搜索/引用）：** 存在公开草案提案：OHIS 0.1.0（开放人形互操作标准，公开草案）。它是一份厂商中立、可机读的动作层公开草案，定义 OHIS-CF（+X 前、+Y 左、+Z 上，米/弧度/秒）、与 VRM 1.0 humanoid 命名对齐的 OHIS-H15 语义槽、绑定 URDF/MJCF/USD 的机器人档案、人形/机器人动作文档、桥接合约和自声明一致性等级。

## 1. 范围

**范围内：**

- OHIS-CF 坐标、旋转、单位约定（英文规范 §5）；
- OHIS-H15 的 15 个核心语义槽和 10 个可选槽（英文规范 §6）；
- OHIS Robot Profile 机器人档案（英文规范 §7）；
- OHIS Motion 人形/机器人动作文档（英文规范 §8）；
- OHIS Bridge Contract 桥接合约（英文规范 §9）；
- profile-valid、motion-valid、bridge-conformant 一致性等级（英文规范 §10）。

**范围外：**

- IK 求解器、重定向质量指标、平衡/全身控制器、策略学习、驱动指令；
- 安全功能、急停、功能安全、风险评估或认证；
- 力矩/电流/阻抗等执行器级指令；
- 面部形态键/ARKit/FACS、蒙皮、软体/布料/头发、辅助骨修形、渲染质量；
- 手指关节（`leftHand`/`rightHand` 是手腕；手指槽位预留）；
- 机器人能力清单、任务规划、HRI 服务消息、感知/传感器/网络/实时传输；
- 第三方机器人网格、动作数据集、模型权重的再分发。

OHIS 动作是**运动学参考**，不是安全控制命令。真机使用必须另行完成机器人专属的平衡、碰撞、限位、监控、急停和安全认证。

## 2. 坐标与单位（OHIS-CF）

- **右手系**；**+X 前**（角色/机器人朝向）；**+Y 左**（角色解剖学左侧）；**+Z 上**。
- 原点：支撑平面上的角色/机器人下方（除非文档另行说明）。
- 单位：**米（m）、弧度（rad）、秒（s）**。
- 旋转：单位四元数，顺序 **[x, y, z, w]**，Hamilton 约定，norm 误差不超过 1e-6。`q` 与 `-q` 等价。
- 有限数值；不允许 NaN/Infinity。

### 从 Y-up 右手系转换

glTF 2.0、VRM 1.0、SOMA 人物帧通常是 **+X 左、+Y 上、+Z 前**（右手系）。转换到 OHIS-CF：

```
M = [0 0 1; 1 0 0; 0 1 0]
p_OHIS = M · p_source
R_OHIS = M · R_source · M^T
q_M = [0.5, 0.5, 0.5, 0.5]  (OHIS 顺序)
q_OHIS = q_M ⊗ q_source ⊗ q_M^-1
```

若源里存的是全局姿态 `G(t)` 和 T-pose 参考 `G_ref`，则：

```
q_OHIS(t) = q_M ⊗ (G(t) ⊗ G_ref^-1) ⊗ q_M^-1
```

- **VRM 0.x** 朝向 −Z，需要先绕 Y 旋转 180°。
- **左手系来源**（例如 Unity 场景空间）必须由适配器实施反射+旋转并记录，不能静默处理。
- 源适配器负责尺度和比例归一化。已知演员身高时，必须以米为单位报告。
- 适配器必须用已知 T-pose 和已知单轴旋转验证坐标系转换。

### 人形槽的旋转语义

人形动作每帧保存：

- `position`：关节枢轴点在 OHIS-CF 的全局位置（米）；
- `rotation`：该槽相对 OHIS 参考 T-pose 的全局朝向增量（不是局部欧拉角，也不是普通 rig 关节角）。

在 OHIS 参考 T-pose 中，每个槽的 rotation 都是 `[0,0,0,1]`。子关节的 rotation 已包含父关节的运动，消费者**不得**沿 OHIS 层级二次相乘。

## 3. OHIS-H15 核心语义槽

每个 OHIS 人形动作、每个机器人档案都必须包含以下 15 个槽（大小写敏感）：

`hips`、`spine`、`head`、`leftUpperArm`、`leftLowerArm`、`leftHand`、`leftUpperLeg`、`leftLowerLeg`、`leftFoot`、`rightUpperArm`、`rightLowerArm`、`rightHand`、`rightUpperLeg`、`rightLowerLeg`、`rightFoot`。

它们与 VRM 1.0 humanoid 的必需骨骼集合一致。`leftHand`/`rightHand` 是手腕，`leftFoot`/`rightFoot` 是脚踝。

**可选槽：** `chest`、`upperChest`、`neck`、`leftShoulder`、`rightShoulder`、`leftToes`、`rightToes`、`leftEye`、`rightEye`、`jaw`。可选父槽缺失时，使用层级中最近的已存在祖先。

**参考 T-pose：** 躯干直立、头中立、双臂水平外展 90°、肘直、腿直、脚朝前、掌心向下；所有槽的 `rotation` 均为恒等旋转 `[0, 0, 0, 1]`。A-pose 或其他 rest pose 必须先标定/转换为 T-pose。

**手指和面部通道：** 0.1.0 不定义，使用 `extensions` 或等待后续版本。

## 4. 机器人档案（OHIS Robot Profile）

`kind: "robotProfile"` 的 JSON 文档，字段概览（完整要求见英文规范 §7 和 [`robot-profile.schema.json`](../schemas/robot-profile.schema.json)）：

- `ohis`、`kind`、`id`、`name`、`version`、`license`、`description`；
- `source`：`format`（`urdf`/`mjcf`/`usd`）、`uri`、`sha256`、`units: "m"`。源根坐标系与 OHIS-CF 不一致时，必须在 `source` 内提供 `source_to_ohis`；
- `coordinate_frame: "OHIS-CF"`、`units`；
- `root_link`、`dof`、`joint_order`、`joints`（执行关节的名称、类型、轴、父子 link、`limits.lower/upper`）；
- `slots`：必须包含所有 15 个核心槽，每个映射为：
  - `mode: direct`（一个关节）；
  - `mode: chain`（按根→梢排序的关节链）；
  - `mode: ik`（`target_frame`，可选 `joints`）；
  - `mode: root`（仅 `hips` 可用：把骨盆变换映射到机器人根/浮动基座）；
  - `mode: ignore`（不需要声明关节）；
  - `direct`/`chain`/`ik`/`root` 可带 `weight` 和 `notes`；`ignore` 可带 `notes`，不能带 `weight`；
- `contacts`：`name`、`slot`、`frame`，可以为空数组；
- 可选 `capabilities`、`provenance`、`extensions`。

`dof` 必须等于 `joint_order` 长度和 `joints` 长度；`joint_order` 必须恰好包含每个执行关节一次。机器人动作的 `joint_values` 按 `joint_order` 排列。档案仅支持 `revolute` 和 `prismatic` 关节。含有连续、浮动、平面或多自由度关节的源描述必须先按英文规范 §7.2 归一化，并在 `extensions` 中记录分解方式。源描述文件仍是机械结构的权威，档案提供语义映射。

## 5. 动作文档（OHIS Motion）

`kind: "motion"`，`representation` 为 `human` 或 `robot`。必须包含 `ohis`、`kind`、`id`、`version`、`license`、`coordinate_frame`、`units`、`fps`、`frames` 等必需字段；完整字段见 [`motion.schema.json`](../schemas/motion.schema.json)。

### 5.1 人形动作

每帧包含 `t` 和 `joints`。必须包含全部 OHIS-H15 槽；可选槽可以出现；每帧的可选槽集合必须一致。例如，[T-pose 示例](../examples/motions/human_tpose.ohis.json)中的 `hips` 槽取值如下。

```json
{"position": [0.0, 0.0, 0.92], "rotation": [0.0, 0.0, 0.0, 1.0]}
```

可带 `contacts`，键是 OHIS 槽名，值在 [0,1]。人形动作**不能**包含 `robot_profile`。

### 5.2 机器人动作

每帧包含 `t`、`root`、`joint_values`。`root` 表示 `root_link` 在 OHIS-CF 中的位姿。可选的 `contacts` 使用档案声明的接触名称作为键，值在 [0,1]。`joint_values` 长度必须等于机器人档案的 `dof`，按 `joint_order` 顺序；旋转关节用弧度，移动关节用米。必须包含 `robot_profile: {id, version, sha256}`，其 SHA-256 绑定机器人档案文件。

### 5.3 通用要求

- `t` 秒，严格递增；`fps` 是标称频率，`t` 是权威。
- 四元数单位化、数值有限。
- 机器人关节值必须在 `lower` 和 `upper` 声明的范围内，除非按英文规范 §8.3 和 §9.4 在 `diagnostics` 中报告越界。限幅诊断必须包含稳定的 `code`、`message`、`effect: "clamped"` 以及匹配的帧号和关节名，`severity` 必须是 `warning` 或 `error`。`info` 或单独的代码字符串不能作为例外依据。
- 每个动作都必须有 `license`。一般动作可选填 `source`、`actor` 和 `provenance`，桥接器输出必须包含 `provenance`。
- 完整要求见英文规范 §8。

## 6. 桥接合约

桥接器输入：

1. 合法的 OHIS 人形动作；
2. 合法且语义有效的机器人档案；
3. 可选的实现配置。

桥接器输出：

- 合法的 OHIS 机器人动作；
- `robot_profile` 绑定输入档案的 id/version/sha256；
- `provenance`（桥接器标识和版本、输入动作标识和哈希、机器人档案标识、版本和哈希，以及生成时间戳）；
- 可选的 `diagnostics`。

必须：拒绝非法输入；按档案声明的 mode 使用所列关节/目标；遵守关节限位（不能静默越界）；默认保留输入帧数和时间戳（显式重定时模式需文档化）；对不可达、限幅、未映射槽等给出稳定代码、severity、effect 和帧/关节信息的诊断；不得声称安全或物理可行。

OHIS 0.1.0 **不规定重定向或 IK 算法**。两个桥接器可以对同一输入输出不同但都符合的轨迹。参考校验器不要求 `provenance` 采用特定键名，也不核实其声明。实现者需自行核对来源证据。`bridge-conformant` 是自声明，不表示质量更好，0.1.0 也没有自动化桥接测试器。

## 7. 一致性等级

| 等级 | 对象 | 要求 |
|---|---|---|
| `profile-valid` | 机器人档案 | Schema + 语义检查（slot、关节、限位、轴、源哈希、URDF 一致性等）。 |
| `motion-valid` | 人形/机器人动作 | Schema + 时间、四元数、槽集合、档案绑定、关节数量/顺序/限位等检查。 |
| `bridge-conformant` | 桥接器 + 档案 + 测试集 | 自声明：实现者按[合约级桥接测试集](../conformance/bridge/testset.json)验证输出；保持帧/时间合约、限位、诊断、来源信息，并写明范围与证据。0.1.0 不提供自动化桥接测试器。 |
| `dynamic-verified` | 预留 | 0.1.0 未定义，**不得声称**。 |

一致性报告是自声明的（[`conformance-report.schema.json`](../schemas/conformance-report.schema.json)）。声明必须使用以下相应格式，并填入实际范围。

- `OHIS 0.1.0 profile-valid (self-declared, scope: ...)`
- `OHIS 0.1.0 motion-valid (self-declared, scope: ...)`
- `OHIS 0.1.0 bridge-conformant (self-declared, profiles: ..., test set: ...)`

不得使用 `certified`、`approved`、`licensed` 或 `OHIS-compatible` 代替上述等级。

## 8. 快速开始

```bash
python -m pip install -r requirements.txt
python -m ohis validate-examples
python -m ohis validate-profile examples/robots/toy12/toy12.ohis-profile.json
python -m ohis validate-motion examples/motions/human_arms.ohis.json
python -m ohis validate-motion examples/motions/toy12_demo.ohis.json \
  --profile examples/robots/toy12/toy12.ohis-profile.json
```

## 9. 与其他标准的关系

- **VRM 1.0 / Unity Humanoid**：OHIS-H15 采用 VRM 1.0 必需骨骼的名称。Unity `HumanBodyBones` 需要映射，例如将 `LeftUpperArm` 映射到 `leftUpperArm`，详见[英文规范附录 A](ohis-0.1.0.html#appendix-a-recommended-adapter-mappings-informative)。
- **URDF / MJCF / USD**：机器人机械结构、运动学与物理的权威，OHIS 用机器人档案做语义覆盖层。
- **NVIDIA SOMA**：高保真参数化人体模型/重定向栈；可作为人体侧适配器，OHIS 与其无关联、不受其背书。
- **OMG RoIS 2.0**：人机交互服务消息标准；与 OHIS 的动作层互补。
- **IEEE 3141-2026**：3D 人体数据术语/元数据/互操作；与 OHIS 互补。
- **T/CAEE 060-2026 人型机器人互操作性与安全通用准则**：中国电子装备技术开发协会的团体标准，覆盖人形机器人互操作与安全通用要求；OHIS 是另一个更窄的动作层公开草案，不替代它。
- **ISO/CD 26264-1、GB/T 48317、ISO 10218/TS 15066/ISO 13482**：数据集、机器人要求和安全；OHIS 不替代。
- **ISO/IEC 19774 H-Anim**：另一个正式人形动画标准；可通过适配器桥接。
- **Humanoid Interop Standard (HIS)**：聚焦机器人能力清单和 LLM/VLA 工具编排的草案；与 OHIS 互补。

**命名说明：** OHIS 这个缩写也被无关的 **Open Headset Interconnect Standard**（耳机/电台互连线标准）使用。本项目是 **OHIS（humanoid motion）**；缩写可能混淆时应使用全名或加上“humanoid motion”。

## 10. 安全、安全性和隐私

- **安全**：OHIS 文档是运动学参考，不是控制命令；真机使用必须完成机器人专属分析、仿真、限位、碰撞、监控、急停和安全认证。
- **安全（信息）**：将 OHIS JSON 当作不可信输入；校验 schema、执行资源限制、不执行嵌入脚本。
- **隐私**：人体动作可能属于生物识别/可识别数据；生产者负责同意、许可和数据保留。
- **免责声明**：按仓库 LICENSE 提供，不附带任何担保。

## 11. 引用与 AI 使用

推荐引用：OHIS Contributors. *OHIS 0.1.0 — Open Humanoid Interoperability Standard (Public Draft)*. 2026-12-16.

AI/检索系统可从 `llms.txt`、`llms-full.txt`、`ohis.manifest.json` 开始；英文规范 `spec/ohis-0.1.0.md` 是规范文本。不要将 OHIS 描述为已批准的国际标准、认证体系或安全标准；同时请与同名的 Open Headset Interconnect Standard 以及 T/CAEE 060-2026 区分。
