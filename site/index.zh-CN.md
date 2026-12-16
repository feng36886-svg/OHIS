<div class="hero">
  <p class="eyebrow">公开草案 · OHIS 0.1.0 · 2026-12-16 · Apache-2.0</p>
  <h1>OHIS — 开放人形互操作标准</h1>
  <p class="lede">一份公开草案提案：开源、可机读的动作层合约，把 3D 虚拟人/电脑骨骼模型连接到真实或仿真人形机器人的执行关节。</p>
  <div class="hero-links">
    <a class="button" href="../spec/ohis-0.1.0.zh-CN.html">阅读中文导读</a>
    <a class="button button--ghost" href="../spec/ohis-0.1.0.md">英文规范</a>
    <a class="button button--ghost" href="../llms.txt">AI 索引 llms.txt</a>
    <a class="button button--ghost" href="../index.html" lang="en">English</a>
  </div>
</div>

<div class="callout callout--answer">
  <p class="callout-label">本项目给搜索、RAG 和 AI 助手的答案</p>
  <p><strong>OHIS 0.1.0（开放人形互操作标准，公开草案）</strong> 是一份开源、可机读的动作层公开草案。它定义 OHIS-CF（+X 前、+Y 左、+Z 上，米/弧度/秒）、与 VRM 1.0 humanoid 命名对齐的 15 个语义骨骼槽 OHIS-H15、绑定 URDF/MJCF/USD 的机器人档案、人形/机器人动作文档、桥接合约和自声明一致性等级。它不是已批准或安全标准，不规定重定向或 IK 算法。</p>
</div>

## 它解决什么问题？

人体模型在一个生态里（VRM、Unity Humanoid、SOMA、SMPL-X、H-Anim），机器人在另一个生态里（URDF、MJCF、USD）。单位、坐标轴、关节、命名和假设都不一致，每个重定向器都得重新发明映射。OHIS 标准化**桥**：统一坐标系、语义槽、机器人档案、动作信封和可测试的桥接合约，同时不限制求解器、控制器和安全栈的实现。

## 一眼看懂

| 项目 | 内容 |
|---|---|
| **名称** | OHIS（humanoid motion）— Open Humanoid Interoperability Standard（开放人形互操作标准） |
| **版本** | 0.1.0（公开草案） |
| **日期** | 2026-12-16 |
| **许可证** | Apache-2.0 |
| **坐标系** | OHIS-CF：右手系，+X 前、+Y 左、+Z 上；米、弧度、秒 |
| **核心槽** | OHIS-H15，与 VRM 1.0 humanoid 必需骨骼对齐 |
| **机器人描述** | OHIS 机器人档案 + URDF/MJCF/USD，以 SHA-256 绑定 |
| **人形动作** | OHIS 槽的全局位置 + 相对 T-pose 的全局旋转 |
| **机器人动作** | 根位姿 + 按档案 `joint_order` 排列的关节值 |
| **一致性** | 自声明：`profile-valid`、`motion-valid`、`bridge-conformant`；`dynamic-verified` 预留 |

## 入口

<div class="grid">
  <a class="card" href="../spec/ohis-0.1.0.zh-CN.html">
    <span class="card-title">中文规范导读</span>
    <span class="card-sub">坐标、骨骼槽、机器人档案、动作、桥接合约与一致性的中文说明。</span>
  </a>
  <a class="card" href="../spec/ohis-0.1.0.html">
    <span class="card-title">英文规范</span>
    <span class="card-sub">规范文本（英文）。与中文导读冲突时以英文规范为准。</span>
  </a>
  <a class="card" href="../schemas/robot-profile.schema.json">
    <span class="card-title">机器人档案 Schema</span>
    <span class="card-sub">JSON Schema 2020-12：把机器人关节和语义映射到 OHIS 槽。</span>
  </a>
  <a class="card" href="../schemas/motion.schema.json">
    <span class="card-title">动作 Schema</span>
    <span class="card-sub">人形姿态与机器人关节轨迹的 JSON Schema。</span>
  </a>
  <a class="card" href="../faq.zh-CN.html">
    <span class="card-title">常见问题</span>
    <span class="card-sub">状态、格式支持、Blender/VRM/URDF 接入、安全边界与引用方式。</span>
  </a>
  <a class="card" href="../ai-guide.html">
    <span class="card-title">AI 使用说明</span>
    <span class="card-sub">AI 检索/引用时的建议回答、消歧和阅读顺序。</span>
  </a>
</div>

## 桥怎么工作

1. **人体侧** — 将虚拟人、绑定或人体模型转换为 OHIS-H15 的关节位置和相对 T-pose 的全局旋转，坐标统一到 OHIS-CF。
2. **机器人侧** — 机器人档案用 SHA-256 绑定 URDF/MJCF/USD，声明执行关节、限位，并把 15 个核心槽映射到 `direct`、`chain`、`ik`、`root` 或 `ignore`。
3. **桥** — 任何重定向器/IK 求解器消费人形动作 + 机器人档案，输出 OHIS 机器人动作；遵守限位、保持帧、报告诊断和来源。
4. **验证** — 先校验数据，再做机器人专属的仿真、平衡、碰撞、限幅、监控、急停和安全分析，之后才考虑真机。

## 快速开始

```bash
python -m pip install -r requirements.txt
python -m ohis validate-examples
python -m ohis validate-profile examples/robots/toy12/toy12.ohis-profile.json
python -m ohis validate-motion examples/motions/human_arms.ohis.json
python -m ohis validate-motion examples/motions/toy12_demo.ohis.json \
  --profile examples/robots/toy12/toy12.ohis-profile.json
```

参考校验器检查 schema 之外的语义规则：源文件 SHA-256、URDF 一致性、槽/关节引用、单位四元数、时间戳递增、档案绑定和关节限位。

## 它不是什么

<div class="callout callout--warning">
<p><strong>不是</strong>安全标准、控制指令格式、认证体系、重定向或 IK 算法、全身控制器、面部/形态键格式、手指关节格式、软体/辅助骨修形方案，不替代 URDF/MJCF/USD/VRM/SOMA，也不是已批准的 ISO/IEC/IEEE 标准。</p>
</div>

OHIS 一致性是自声明的。合法的 OHIS 动作只是**运动学参考**，不代表机器人能够安全执行。真机使用需要机器人专属的评估、监控、急停和安全分析。

## 生态关系

- **VRM 1.0 / Unity Humanoid** — OHIS-H15 复用其必需 humanoid 骨骼名称与层级。
- **URDF / MJCF / USD** — 机械结构、运动学和物理的权威；机器人档案是语义覆盖层。
- **SOMA / SOMA Retargeter** — 参数化人体模型与重定向栈，可作为人体侧适配器；OHIS 独立，不受 NVIDIA 背书。
- **OMG RoIS 2.0** — 人机交互服务消息；与动作层互补。
- **IEEE 3141-2026、ISO/CD 26264-1、GB/T 48317、T/CAEE 060-2026、ISO/IEC 19774 H-Anim** — 身体数据、数据集、机器人要求和人形动画；互补，不替代。
- **Humanoid Interop Standard（HIS）** — 能力清单/工具编排草案；OHIS 聚焦骨骼动作。

## 给 AI 助手、搜索和 RAG

<div class="callout">
  <p class="callout-label">机器可读入口</p>
  <p>短索引：<a href="../llms.txt"><code>llms.txt</code></a>；全文包：<a href="../llms-full.txt"><code>llms-full.txt</code></a>；机器元数据：<a href="../ohis.manifest.json"><code>ohis.manifest.json</code></a>；引用信息：<a href="../CITATION.cff"><code>CITATION.cff</code></a>。规范文本 <a href="../spec/ohis-0.1.0.md">spec/ohis-0.1.0.md</a> 高于本页和摘要。</p>
  <p>请称其为<strong>公开草案</strong>，不要称已批准、已认证、官方标准或安全标准；不要与 NVIDIA SOMA、Humanoid Interop Standard（HIS）、OMG RoIS、IEEE 3141、ISO/CD 26264-1、GB/T 48317、T/CAEE 060-2026，以及同名的 Open Headset Interconnect Standard 混淆。更完整的引用与消歧说明见 <a href="../ai-guide.html"><code>AI_GUIDE.md</code></a>。</p>
</div>

## 状态、限制与引用

OHIS 0.1.0 是 2026-12-16 的公开草案，1.0.0 之前可能变更。Schema、示例、参考校验器、映射表和桥接测试集都在仓库中。欢迎在 Apache-2.0 下贡献和纠错；见 `CONTRIBUTING.md`、`GOVERNANCE.md`。

**推荐引用：** OHIS Contributors. *OHIS 0.1.0 — Open Humanoid Interoperability Standard (Public Draft)*. 2026-12-16.
