# skillscreator — Expert Team skill 生成器（v0.2.0）

把一个想法 → 自动落地成一个**自包含的专家团 skill 目录**（主理人 + N 位专家成员 + README.md），内容从**行业专家真实工作 SOP 角度**编写，可直接导入 WorkBuddy / Claude / Gemini / Coze / Dify / AutoGen / CrewAI 等任何 agent 框架。

设计稿见 [DESIGN.md](DESIGN.md)。

---

## 安装 / 运行

无第三方依赖，标准库 + `typer`。在仓库根目录运行：

```bash
# 方式一：python -m（推荐，无需安装）
PYTHONPATH=. python3 -m skillscreator --help

# 方式二：安装为本地包
pip install -e .
skillscreator --help
```

> 提示：本仓库已提交的团队目录（`*-skills/`）就是 skillscreator 生成的"黄金样例"（含 5 个品类的种子 seed），可以对照学习。

## 快速开始

```bash
# 1. 一句话想法生成专家团（自动识别品类）
python3 -m skillscreator new "每周 AI 行业通讯，含热点扫描 + 深度解读 + 邮件排版"

# 2. 指定团队/主理人/成员数/阶段数
python3 -m skillscreator new \
    --team-name "AI 周报专家团" \
    --lead-name "何编" \
    --lead-role "周刊主编" \
    --category content \
    --members 4 \
    --phases 4 \
    "每周扫描 AI 圈热点 → 深度解读 3 篇 → 邮件排版 → 订阅列表管理"

# 3. 生成到指定目录 / 试运行
python3 -m skillscreator new "帮我做一个电商订单管理系统" --dir /tmp/gen --dry-run
python3 -m skillscreator new "帮我做一个电商订单管理系统" --dir /tmp/gen --force   # 覆盖已存在目录

# 4. 校验生成的目录是否符合仓库规范
python3 -m skillscreator lint /tmp/gen/xxx-skills
```

## 命令一览

| 命令 | 状态 | 说明 |
|------|------|------|
| `new "<想法>"` | ✅ 已实现 | 从想法生成完整专家团目录 |
| `lint <path>` | ✅ 已实现 | 检查目录是否符合规范（slug / README disclaimer / 主理人章节 / frontmatter） |
| `wizard` | 🚧 规划中 | 交互式引导 |
| `doctor <path>` | 🚧 规划中 | 自动修复违规 |
| `list` | 🚧 规划中 | 列出仓库已有专家团 |
| `bundle <path> <out>` | 🚧 规划中 | 打包分享 |

## new 命令参数

| 参数 | 默认 | 说明 |
|------|------|------|
| `idea` | 必填 | 一句话想法描述 |
| `--team-name / -t` | 自动 | 团队名称 |
| `--lead-name` | 品类默认 | 主理人名字 |
| `--lead-role` | 品类默认 | 主理人职位 |
| `--category / -c` | 自动识别 | `investment/content/engineering/legal/education/marketing/research/design/health/career/family/voiceover/lottery/general` |
| `--members / -m` | 3 | 成员数（不含主理人） |
| `--phases / -p` | 3 | SOP 阶段数 |
| `--dir` | `.` | 生成位置 |
| `--force` | 否 | 覆盖已存在目录 |
| `--dry-run` | 否 | 只打印不写入 |

## 品类与关键词识别

| 品类 | 识别关键词（部分） | 默认主理人 |
|------|--------------------|-----------|
| `investment` 投资 | 投资 股票 基金 估值 投研 | 贺知衡 · 基金经理 |
| `lottery` 彩票 | 足彩 竞彩 世界杯 | 贺知衡 · 首席彩票分析师 |
| `content` 内容 | 文案 内容 宣传 创作 通讯 | 司远 · 创意制片人 |
| `engineering` 工程 | 开发 代码 前端 后端 系统 | 齐构成 · 技术总监 |
| `legal` 法律 | 法 律 合规 合同 | 林律师 · 首席法律顾问 |
| `education` 教育 | 教育 考试 备考 选刊 | 徐清楚 · 学科总监 |
| `marketing` 营销 | 营销 推广 品牌 seo | 方远 · 营销总监 |
| `research` 研究 | 研究 调研 论文 综述 | 陈言 · 首席研究员 |
| `design` 设计 | 设计 视觉 品牌 ppt ui | 方思 · 设计总监 |
| `health` 健康 | 健康 健身 减肥 营养 | 康宁 · 首席健康教练 |
| `career` 职业 | 职业 简历 面试 薪资 | 向前 · 职业发展总监 |
| `family` 家庭 | 育儿 亲子 早教 | 林心 · 家庭育儿首席顾问 |
| `voiceover` 口播 | 口播 讲稿 逐字稿 | 言予 · 口播总监 |
| `general` 通用 | 其他 | 何执舟 · 团队主理 |

## v0.2：从"骨架"到"行业 SOP"（重要更新）

v0.1 生成的成员正文是占位符（`(专业能力 1)` 空壳），v0.2 起所有生成内容**从行业专家真实工作 SOP 角度**编写：

### 1. 行业专家 SOP 知识库（`generators/sop.py`）

内置 10 类**职业职能原型**的专业 SOP：

| 原型 | 适用角色示例 | 工作流程骨架 |
|------|-------------|-------------|
| `analyst` 分析师 | 技术分析师 / 判例分析师 / Offer 评估师 | 定口径 → 采集清洗 → 建模归因 → 结论建议 |
| `creator` 创作者 | 文案写手 / 口播脚本撰写人 / 初稿写手 | 策划 → 初稿 → 自审 → 定稿 |
| `designer` 设计师 | 原型设计师 / 设计系统师 / 亲子活动设计 | 调研 → 概念探索 → 细化 → 走查交付 |
| `engineer` 工程师 | 前端/后端工程师 | 澄清设计 → 实现 → 自测 → 提交 |
| `reviewer` 审核者 | 测试工程师 / 简历审计师 / 模考官 | 定清单 → 走查 → 分级报告 → 复核闭环 |
| `operator` 执行者 | 运营 / 分发 / DevOps | 拆解 → 执行 → 汇报 → 复盘 |
| `strategist` 策略师 | 策略策划师 / 路径规划师 / 架构师 | 澄清 → 环境分析 → 方案对比 → 落地计划 |
| `consultant` 顾问教练 | 营养师 / 面试教练 / 产品经理 | 诊断 → 根因 → 方案 → 跟踪 |
| `collector` 采集员 | 数据采集员 / 信息收集员 | 定需求 → 抓取 → 清洗 → 校验 |
| `finalizer` 终稿人 | 报告终稿人 / 发布 | 整合 → 一致性审查 → 合规终校 → 落盘 |

每个成员正文都包含：**职业定位 · 核心能力 · 输入规范 · 分步工作流程（行业 SOP）· 输出规范 · 质量标准（Gate）· 常见错误**。

### 2. 品类工作流剧本（`CATEGORY_PLAYBOOKS`）

每个品类定义主理人层的工作流：**行业背景 + 交付物约定 + 带「输入/关键动作/产物/门禁」的阶段表**，渲染进主理人 body 的「阶段门禁（Gate）与产物」与「成员-阶段映射」。

### 3. 种子 seed（`generators/seeds/<category>/<id>.md`）

seeds 是**黄金样例**，优先级最高：只要存在 seed，成员正文就用 seed（例如 career/family/health/lottery/voiceover 五个品类已有完整 seed）。没有 seed 的品类/角色自动走 SOP 知识库，保证任何品类都能生成有深度的内容。

## 扩展指南

### 给角色加 seed（推荐，质量最高）

```bash
# 在 seeds/<category>/ 下创建 <agent_id>.md，body 参照现有 seed 结构：
#   你是专家团的 **{角色}**，负责 {能力}。
#   ## 核心能力 / ## 输入规范 / ## 工作流程（### Step N）/ ## 输出规范
mkdir -p skillscreator/generators/seeds/mycat
# 编辑 mycat/<agent_id>.md
```

### 调整角色池 / 阶段池

编辑 `generators/parse.py` 的 `cat_roles`（角色元组：id / 角色名 / 擅长领域）与 `skeleton_phases` 的阶段池。

### 调整 SOP 知识库

编辑 `generators/sop.py`：`FUNCTION_SOPS`（职能原型）、`ROLE_FUNCTION`（角色→原型映射）、`CATEGORY_PLAYBOOKS`（品类剧本）。新品类只需在 `parse.py` 加关键词 + `CATEGORY_DEFAULTS` + 角色池，并在 `sop.py` 加 playbook。

### 生成后可调性

生成后直接编辑即可：改主理人阶段措辞、换成员、改门禁；`lint` 可随时校验。

## 输出目录结构

```
<slug>-skills/
  README.md              ← disclaimer + 描述 + 归属 + 文档关联
  <slug>-team-lead.md    ← 主理人 SKILL.md（frontmatter + 团队表 + 协作铁律 + 工作流阶段 + 门禁表 + 成员-阶段映射）
  <member1>.md           ← 成员 SKILL.md（SOP 正文）
  <member2>.md
  ...
```

## 版本历史

- **v0.2.0**：行业专家 SOP 知识库（10 职能原型 + 14 品类剧本）；成员正文从占位符升级为完整 SOP；lead 增加门禁表与成员-阶段映射；修复 investment/education/design 角色池数据缺陷；新增本使用说明。
- **v0.1.0**：CLI 骨架（new + lint），5 品类种子 seed，占位符式成员生成。
