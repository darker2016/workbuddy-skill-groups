# skillscreator — 设计稿

> 当前版本：v0.2.0（新增「行业专家 SOP 知识库」，见下方「v0.2：行业 SOP 生成」一节；使用说明见 `skillscreator/README.md`）

## 一句话定位

> 把"一个想法 / 一个场景 / 一段散漫的需求" → 自动落地成一个**自包含的 Expert Team skill 目录**：主理人 + N 位专家成员 + README.md（带文档关联 + disclaimer），可直接导入 WorkBuddy / Claude Project / Gemini / Coze / Dify / AutoGen / CrewAI 等任何一种 agent 框架。

## 目标用户

- 普通用户**和不熟悉 agent 编排**的小型团队
- 想复用 WorkBuddy 专家团"多角色协作 + SOP 阶段 + Gate 评审"的范式，但不想手动写 5-7 个 SKILL.md + README
- 甚至会用来**给新团队/新项目"搭脚手架"**：新建 → 局部调 → 替换成员 → 再调

## 输入 → 输出关系

### 输入（任意一种）

1. 一句自然语言描述：`"我想做一个每周 AI 行业通讯，含热点扫描 + 深度解读 + 邮件排版"`
2.一份简短 spec markdown：用户给个 `spec.md`
3. 一个现有 app/idea 的 URL：由 skillscreator 爬取首页描述解析

### 输出（自动生成的目录 + 内容）

```
<slug>-skills/
  README.md              ← 自动生成的 skill 根目录文档（含 disclaimer + 文档关联 + 如何使用）
  <lead-slug>.md         ← 主理人 SKILL.md（带 frontmatter + 团队调度 SOP + 调度规则）
  <member1>.md           ← 成员 SKILL.md
  <member2>.md
  ...
  references/            ← 可选，由 CLI 在需求明确时创建
```

## 命令协议

```
Usage:
  skillscreator new [options]             # 从"想法"创建新专家团
  skillscreator new --spec <path.md>      # 从 spec.md 创建
  skillscreator new --url <url>           # 从 URL 爬取后创建
  skillscreator wizard                    # 交互式引导模式
  skillscreator lint <path>               # 检查一个已生成的专家团是否符合规范
  skillscreator doctor <path>             # 修复违规或 missing README / frontmatter
  skillscreator list                      # 列出 repo 下已有的专家团
  skillscreator bundle <path> <out.zip>   # 把单专家团打包 (zip/tgz) 便于分享
```

## New 命令工作流（核心）

```
skillscreator new "想法串"
   |
   ├─ 1. parse：识别 <品类 / 复杂度 / 角色数 / 是否有 SOP>
   ├─ 2. template-select：从内置模板库选一个最接近的"原型 skill"
   ├─ 3. lead-gen：生成主理人 SKILL.md（frontmatter + 描述 + 团队表 + 阶段 + 规则）
   ├─ 4. member-gen：为每个成员生成独立的 SKILL.md
   ├─ 5. readme-gen：生成 README.md（含 disclaimer + 文档关联 + 局限提示）
   ├─ 6. slug 生成：<主理人角色>-<品类>.kebab-case + '-skills'
   ├─ 7. 写入磁盘到 ./<slug>-skills/
   ├─ 8. 打印下一步建议（包含"运行 skillscreator lint ./<slug>-skills"）
   └─ 9. 提示是否同步更新根目录 README.md（不自动，用户确认后）
```

## 模板库（内置）

templates/ 下按品类提供"原型"（inspired by 现有 39 个 skill）：

```
templates/
  investment/          ← "分析类"：主理人 + N 位分析师 + 阶段
  content/             ← "创作类"：策划 + 写手 + 编辑 + 发布
  engineering/         ─→ "开发类"：PM + 架构 + 多角色 DEV + QA
  legal-compliance/    ← "合规类"：信息采集 + 法条 + 判例 + 建议
  education/           ← "教育类"：学情 + 内容 + 训练 + 模考
  marketing/           ← "营销类"：调研 + 内容 + 渠道 + 度量
  research/            ─→ "研究类"：选题 + 搜索 + 写作 + 审校
  general/             ← "通用模板"：主理人 + 2-5 个角色 + 3 阶段 SOP
```

## 生成结果的可调性

生成之后用户可以：

1. 直接改主理人 SKILL.md 里的描述 / 阶段措辞
2. 改成员分工、重命名角色、添加 dummy 成员
3. CLI **docter** 自动检查 frontmatter / 必要章节是否齐全
4. CLI **bundle** 输出 zip 发给别人

## 不做什么（取舍）

- ❌ **不自动推送到 GitHub**（遵循项目协作规则）
- ❌ **不修改现有 skill 目录**
- ❌ **不生成 bin/ 脚本、部署配置、Dify / AutoGen 专用 yaml**（留作 extension hook）
- ❌ **不调用外部 API**（本地 jinja2 模板就够了，可后续改 LLM 调用的增强模式）

## 实现语言与依赖

| 层 | 选型 |
|----|------|
| CLI 框架 | `typer` (type-annotated Click 替代，目前最主流) |
| 交互提示 | `rich` 默认支持 |
| 模板引擎 | `jinja2` |
| 目录 / 文件 / slug | stdlib `pathlib` + `re.sub(r'\W+', '-')` |
| 打包 | stdlib `zipfile` / `tarfile` |
| Frontmatter 解析 | stdlib `re` / `textwrap` 即可，不引入 yaml 解析器 |

## 代码组织

```
skillscreator/
  __init__.py
  __main__.py      # if __name__ == '__main__': typer.run(main)
  main.py          # typer.Typer() + 注册所有命令
  templates/       # 内置模板
    content.md.j2
    engineering.md.j2
    investment.md.j2
    ...
  generators/
    __init__.py
    parse.py       # 从用户 input 解析品类 / 复数角色 / 阶段
    slug.py        # slugify + -skills 后缀
    lead.py        # 生成主理人 SKILL.md
    member.py      # 生成 N 份成员 SKILL.md
    readme.py      # 生成 README.md
  commands/
    new.py         # skillscreator new
    wizard.py      # skillscreator wizard（交互式 prompt）
    lint.py
    doctor.py
    list_cmd.py    # 叫 list_cmd 以免和内置 list 撞
    bundle.py
  rules.py         # lint / doctor 共享的规范规则列表
  exceptions.py
```

## 使用姿势

```bash
# 1. 首次使用：直接在 WorkBuddySkillGroups 下初始化
python -m skillscreator new "一个 AI 行业周报，含热点扫描 + 深度解读"

# 2. 交互式
python -m skillscreator wizard

# 3. 指定更清晰
python -m skillscreator new \
    --team-name "AI 周报专家团" \
    --lead-name "何编" \
    --lead-role "周刊主编" \
    --category content \
    --members 4 \
    --sop-phases 4 \
    "每周扫描 AI 圈热点 → 深度解读 3 篇 → 邮件排版 → 订阅列表管理"

# 4. 生成后 lint
python -m skillscreator lint ./ai-weekly-skills

# 5. 修复
python -m skillscreator doctor ./ai-weekly-skills

# 6. 打包分享
python -m skillscreator bundle ./ai-weekly-skills ./ai-weekly-skills.zip
```

## v0.2：行业 SOP 生成（从"骨架"到"专家"）

v0.1 生成的是占位符骨架；v0.2 起内容从**行业专家真实工作 SOP 角度**编写：

1. **`generators/sop.py`（新增）** —— 行业专家 SOP 知识库：
   - `FUNCTION_SOPS`：10 类职业职能原型（分析师 / 创作者 / 设计师 / 工程师 / 审核者 /
     执行者 / 策略师 / 顾问教练 / 采集员 / 终稿人），每类含定位、核心能力、分步工作流程、
     输出规范、质量标准（Gate）、常见错误。
   - `ROLE_FUNCTION`：品类角色 → 职能原型映射；未映射角色按关键字推断（`infer_function`）。
   - `CATEGORY_PLAYBOOKS`：14 个品类的"工作流剧本"——行业背景 + 交付物约定 +
     带「输入 / 关键动作 / 产物 / 门禁」的阶段表。
2. **成员正文**：有 seed 用 seed（黄金样例优先）；否则用 SOP 知识库渲染
   （`render.make_member_body`），保证所有品类都有深度内容。
3. **主理人正文**：`render.make_lead_body` 新增「阶段门禁（Gate）与产物」表 +
   「成员-阶段映射」表 + 品类行业背景与交付物约定。
4. **数据修复**：investment 角色池重建（原为单条错位元组）、education/design 角色名修正。

### 生成链路（v0.2）

```
parse_idea(raw) → category/team/lead/triggers
  → skeleton_members(n)          # parse.py 角色池（品类化）
  → skeleton_phases(n)           # parse.py 阶段池（品类化）
  → make_lead_frontmatter/body   # render.py + sop.category_playbook（门禁表/映射）
  → make_member_frontmatter/body # render.py：seed → 否则 sop.compose_role_sop
  → make_readme
```

### 扩展 SOP 知识库

- 给角色加 seed：`generators/seeds/<category>/<id>.md`（优先级最高）
- 调整职能原型 / 品类剧本：编辑 `sop.py`
- 新增品类：`parse.py`（关键词 + 默认主理人 + 角色池）+ `sop.py`（playbook）

## 关联 CLAUDE.md / 协作规则

- skillscreator **不会主动 `git push`** — 生成后本地落盘 + 打印 commit 命令让用户选择
- skillscreator **不会修改根 README.md** — 而是生成一段"片段"让你可以选择粘贴进根 README 的 §3 分类索引 + 附录 A
- skillscreator **严格遵守现有 skill 的写作模板**：disclaimer + 文档关联块 + frontmatter 关键字段
