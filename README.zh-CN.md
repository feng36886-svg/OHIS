# OHIS — 开放人形互操作标准（中文）

**OHIS 0.1.0 · 公开草案 · 2026-12-16 · Apache-2.0**

[中文站点](https://feng36886-svg.github.io/OHIS/zh/) · [English](README.md) · [中文导读](spec/ohis-0.1.0.zh-CN.md) · [示例清单](ohis.manifest.json) · [参与贡献](CONTRIBUTING.md)

**OHIS（Open Humanoid Interoperability Standard，开放人形互操作标准；也常写作“开源人形互操作标准”）** 是一份开源、可机读的公开草案，用来把 3D 虚拟人/电脑骨骼模型、动作捕捉或生成人体运动的骨架，连接到真实或仿真人形机器人的执行关节。它定义统一坐标系、15 个语义骨骼槽、机器人档案、动作文档、桥接合约和一致性等级。

> **状态：** OHIS 0.1.0 是**公开草案**，不是已批准的国际/国家标准，不是安全标准，也不是认证体系。完整范围见[英文规范](spec/ohis-0.1.0.md)和[中文导读](spec/ohis-0.1.0.zh-CN.md)。

> **名称：** 本项目是 **OHIS（humanoid motion）**。缩写 OHIS 也被无关的 Open Headset Interconnect Standard（耳机/电台互连线标准）使用。

## 从虚拟人的左上臂读到机器人关节

1. **读姿态。** 在 [T 姿势](examples/motions/human_tpose.ohis.json) 中找到 `frames[0].joints.leftUpperArm`，对比[手臂动作](examples/motions/human_arms.ohis.json)中的旋转。它已经包含父级运动，无需再沿层级相乘。
2. **查映射。** 在 [Toy 12 档案](examples/robots/toy12/toy12.ohis-profile.json)中查 `slots.leftUpperArm`，按关节名到 [URDF](examples/robots/toy12/toy12.urdf) 核对轴向和限位。
3. **读轨迹。** 在 `joint_order` 找到该关节的下标，读取[机器人动作](examples/motions/toy12_demo.ohis.json)每帧 `joint_values` 的同一项。这个独立示例只演示数据格式。实际转换需要桥接实现提供求解器并记录输出依据。

[桥接测试说明](conformance/bridge/README.md)给出自声明所需的证据。校验器检查数据，物理可行性需要另行评估。

### AI / 检索系统入口

在 [机器清单](ohis.manifest.json) 中，`motionContract` 给出骨骼槽名和单位，`exampleDocuments` 列出示例的标识、版本、下载地址和 SHA-256。

- [`llms.txt`](llms.txt) — 简短索引
- [`llms-full.txt`](llms-full.txt) — 全文包
- [`ohis.manifest.json`](ohis.manifest.json) — 机器可读元数据与规范答案
- [`faq.json`](faq.json) — 结构化问答；[`glossary.json`](glossary.json) — 结构化术语
- [`spec/ohis-0.1.0.md`](spec/ohis-0.1.0.md) — 规范文本（英文，有最终解释权）
- [`spec/ohis-0.1.0.zh-CN.md`](spec/ohis-0.1.0.zh-CN.md) — 中文导读
- [`AI_GUIDE.zh-CN.md`](AI_GUIDE.zh-CN.md) — AI 引用与消歧说明

请把 OHIS（humanoid motion，本项目）与 NVIDIA SOMA、Humanoid Interop Standard（HIS）、OMG RoIS、IEEE 3141、ISO/CD 26264-1、GB/T 48317、T/CAEE 060-2026（人型机器人互操作性与安全通用准则），以及同名的 Open Headset Interconnect Standard（耳机/电台互连线标准）区分开；不要称其为“已批准”“认证”“安全标准”。

## OHIS 0.1.0 定义了什么

| 构件 | 内容 |
|---|---|
| **OHIS-CF** | 右手系；+X 前、+Y 左、+Z 上；米、弧度、秒；单位四元数 `[x,y,z,w]`。 |
| **OHIS-H15** | 15 个核心人形槽，与 VRM 1.0 humanoid 必需骨骼命名对齐：`hips`、`spine`、`head` 和四肢链；另有 10 个可选槽。 |
| **机器人档案** | JSON 档案：以 SHA-256 绑定源 URDF/MJCF/USD 文件，列出执行关节、顺序、限位、坐标系，并对 15 个核心槽声明 `direct`、`chain`、`ik`、`root` 或 `ignore` 映射。 |
| **动作文档** | JSON 人形动作（OHIS-CF 全局关节位置 + T-pose 相对旋转）或机器人动作（根位姿 + 按 `joint_order` 排列的关节值，旋转关节用弧度，移动关节用米），含时间、接触、诊断和来源。 |
| **桥接合约** | 从人形动作到机器人动作的必需行为：默认保持帧数和时间戳、遵守限位、按声明映射、报告限幅/不可达、带来源信息。 |
| **一致性** | 自声明等级：`profile-valid`、`motion-valid`、`bridge-conformant`；`dynamic-verified` 预留。 |

## 快速开始

```bash
python -m pip install -r requirements.txt
python -m ohis validate-examples
python -m ohis validate-profile examples/robots/toy12/toy12.ohis-profile.json
python -m ohis validate-motion examples/motions/human_arms.ohis.json
python -m ohis validate-motion examples/motions/toy12_demo.ohis.json \
  --profile examples/robots/toy12/toy12.ohis-profile.json
```

- 合成 12 关节机器人：`examples/robots/toy12/`（URDF + OHIS 档案）
- 人形动作示例：T-pose、三帧手臂动作
- 机器人动作示例：绑定到 toy12 档案
- 一致性报告示例：`examples/reports/`

从 Y-up 右手系（glTF/VRM 1.0/SOMA）到 OHIS-CF 的转换函数在 [`ohis/frames.py`](ohis/frames.py)，公式见规范 §5.2。

## 适用与不适用

**适合：** 遥操作/动作捕捉参考生成；模仿学习参考轨迹与基准交换；多机器人重定向的公共机器人档案；虚拟人驱动机器人动画与仿真；需要一个中立、机器可校验的合约的原型。

**不适合：** 安全认证/急停/硬件控制；面部形态键、手指、软体/布料/头发、辅助骨修形或渲染质量；力矩/电流/阻抗指令；直接声称机器人可以动态执行某个动作；宣称 OHIS 是已批准标准或认证体系。

**核心边界：** OHIS 只标准化“人体骨骼 → 机器人关节”的**运动层合约**。真机使用仍需机器人专属的动力学、平衡、碰撞、限幅、监控、急停和安全验证。

## 与常见标准/生态的关系

- **VRM 1.0 / Unity Humanoid**：OHIS-H15 采用 VRM 1.0 必需人形骨骼的名称。Unity `HumanBodyBones` 的映射见[英文规范附录 A](spec/ohis-0.1.0.md#appendix-a-recommended-adapter-mappings-informative)。
- **URDF / MJCF / USD**：机器人机械结构、运动学、物理的权威；OHIS 机器人档案是语义覆盖层。
- **NVIDIA SOMA / SOMA Retargeter**：高保真参数化人体模型与重定向栈；可作为人体侧适配器；OHIS 与 NVIDIA 无关联。
- **OMG RoIS 2.0**：人机交互服务消息标准；与 OHIS 互补。
- **IEEE 3141-2026**：3D 人体数据术语/元数据/互操作；与 OHIS 互补。
- **ISO/CD 26264-1、GB/T 48317、T/CAEE 060-2026**：数据集/机器人要求/团体互操作与安全准则；OHIS 不替代。
- **ISO 10218 / ISO/TS 15066 / ISO 13482**：机器人安全标准；OHIS 不替代。
- **Humanoid Interop Standard（HIS）**：能力清单/LLM 工具编排草案；与 OHIS 互补。

## 为什么是这套标准

1. **桥，而不是新骨架。** 人体模型和机器人描述已有各自的生态；缺的是语义和坐标合约。
2. **复用现成网络效应。** 人形槽名沿用 VRM 1.0 humanoid，坐标系沿用 ROS REP 103 / SOMA Retargeter，机器人描述仍是 URDF/MJCF/USD。
3. **显式声明。** 机器人档案必须声明全部 15 个核心槽；单位、坐标、关节顺序、源文件 SHA-256 全部显式。
4. **可测试。** 提供 JSON Schema、示例、参考校验器、桥接测试集和自声明报告格式。
5. **不越界。** 不把运动学合约冒充成安全标准或控制器标准。

## 项目结构

```text
spec/                 规范（英文）+ 中文导读
schemas/              JSON Schema 2020-12
examples/             合成机器人、档案、动作、报告
ohis/                 参考校验器与坐标转换函数
tests/                unittest 测试
conformance/bridge/   合约级桥接测试集
site/                 静态站点源文件
tools/                站点/llms 构建脚本
index.html            英文站点首页（构建产物）
zh/index.html         中文站点首页（构建产物）
llms.txt / llms-full.txt  AI/检索索引入口
ohis.manifest.json    机器可读元数据
AI_GUIDE.zh-CN.md     AI 引用与消歧说明
```

## 许可与参与

- 规范、Schema 和参考代码采用 [Apache-2.0](LICENSE)。合成示例动作数据采用 CC0-1.0（见 [`NOTICE`](NOTICE)）。
- 贡献：见 [`CONTRIBUTING.md`](CONTRIBUTING.md)。
- 治理与版本策略：见 [`GOVERNANCE.md`](GOVERNANCE.md)。
- 路线图：见 [`ROADMAP.md`](ROADMAP.md)。
- 发布清单（canonical URL、Pages、AI 索引）：见 [`PUBLISHING.md`](PUBLISHING.md)。
- 版权/商标说明：见 [`NOTICE`](NOTICE)。

## 引用

> OHIS Contributors. *OHIS 0.1.0 — Open Humanoid Interoperability Standard (Public Draft)*. 2026-12-16.

另见 [`CITATION.cff`](CITATION.cff)、[`CITATION.bib`](CITATION.bib)。
