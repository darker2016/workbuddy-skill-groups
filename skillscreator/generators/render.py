"""生成器：将解析后的需求渲染成完整的 skill 目录。

member body 通过 seeds/<category>/<agent_id>.md 内容模板注入；
若不存在 seed 则 fallback 到占位符逻辑（保证 CLI 不会因 seed 缺失而报错）。
"""

from __future__ import annotations

import hashlib
import re
import unicodedata
from datetime import date
from pathlib import Path
from typing import List, Optional

from skillscreator.exceptions import SlugCollisionError
from skillscreator.generators import sop

# —— 默认 disclaimer ——
DISCLAIMER_BLOCK = """\
> **来源**：本 skill 由用户在 WorkBuddy 平台官方渠道、通过自己个人账号、以普通对话方式生成。
> 未使用破解安装包 / 获取应用文件夹内文件 / 反编译 / 抓包 / 模型 API 调用数据逆向等技术手段。
> 不保证与 WorkBuddy 原版 100% 一致（平台侧可能更新，生成结果受 prompt / 模型版本影响）。
"""

# —— seed 目录：skillscreator/generators/seeds/<category>/<agent_id>.md ——
SEEDS_DIR = Path(__file__).parent / "seeds"


def slugify(text: str) -> str:
    normalized = unicodedata.normalize("NFKC", text.lower())
    out = re.sub(r"[^\w\s-]+", "", normalized, flags=re.UNICODE)
    out = re.sub(r"[\s_]+", "-", out)
    out = re.sub(r"-+", "-", out).strip("-_")[:55]
    if not out or not re.search(r"[a-z]", out):
        h = hashlib.sha1(text.encode("utf-8")).hexdigest()[:10]
        out = f"team-{h}"
    return out


def team_slug(team_name: str) -> str:
    return f"{slugify(team_name)}-skills"


def make_phase(n: int, title: str, body: str = "") -> str:
    return f"**Phase {n} — {title}**\n\n{body}" if body else f"**Phase {n} — {title}**"


def make_lead_frontmatter(
    *,
    team_name: str,
    lead_name: str,
    lead_role: str,
    member_ids: List[str],
    phases: int,
    trigger_words: List[str],
) -> str:
    trigger_str = "、".join(f'"{w}"' for w in trigger_words)
    member_str = "、".join(member_ids)
    phases_str = f"{phases} 阶段 SOP" if phases > 0 else "按需"
    return (
        "---\n"
        f"name: {team_name}-lead\n"
        "description: >-\n"
        f"  {team_name}主理人（{lead_name} · {lead_role}）。"
        f"调度 {len(member_ids)} 位专业成员（{member_str}）按 {phases_str} 完成交付。\n"
        f'  触发词：{trigger_str}。\n'
        "agent_created: true\n"
        "---\n"
    )


def make_lead_body(
    *,
    team_name: str,
    lead_name: str,
    lead_role: str,
    members: List[dict],
    phases: List[dict],
    category: str = "general",
    output_schema: Optional[str] = None,
) -> str:
    rows = "\n".join(
        f"| `{m['id']}` | {m.get('name', '—')} | {m['role']} | {m.get('skills', '')} |"
        for m in members
    )
    phase_text = "\n\n".join(
        make_phase(i + 1, p["title"], p.get("body", "")) for i, p in enumerate(phases)
    )

    # v0.2：品类工作流剧本 → 门禁表 + 成员-阶段映射
    playbook = sop.category_playbook(category)
    pb_phases = playbook.get("阶段", [])
    gate_rows = "\n".join(
        f"| {i+1} | {p.get('输入', '—')} | {p.get('动作', '—')} | {p.get('产物', '—')} | {p.get('门禁', '—')} |"
        for i, p in enumerate(pb_phases)
    ) or "| — | — | — | — | — |"
    n_phases = max(len(pb_phases), 1)
    mapping_rows = "\n".join(
        f"| `{m['id']}` | {m.get('name', '—')} | {m['role']} | Phase {(i % n_phases) + 1}（主） | {m.get('skills', '—')} |"
        for i, m in enumerate(members)
    )

    return f"""# {team_name} · 主理人（{lead_name} · {lead_role}）

## 概述

作为 **{team_name}** 的主理人，你**不直接做专业产出**，而是编排 {len(members)} 位团队成员按 SOP 完成交付。

**你不直接做**：成员的专业结论、专业创作、专业评审。
**核心价值**：编排与调度 · 上下文注入 · Gate 与返工 · 汇编与落盘。

**行业背景**：{playbook.get('行业背景', '')}

## 团队成员

| 成员（Agent ID） | 名字 | 擅长领域 |
| --- | --- | --- |
{rows}

## 协作铁律（CRITICAL）

1. **建立团队**：主理人亲自建队，命名为 `<{team_name}>-<任务简称>`。严禁委派成员建队。
2. **调度成员**：按任务阶段拉入协作下发独立任务；**禁止代写成员的专业产出**。
3. **消息中转**：跨成员产出经主理人中转，**禁止成员直连**。
4. **成员结论为准**：成员独立产出后再采信，主理人只做编排。
5. **阶段 Gate**：每个 Phase 出口设人工审核节点，打回返工只回退当前阶段。

### 子任务命名（CRITICAL）

调度成员时，**必须**在 Agent 工具的 `name` 与 `subagent_type` 中传入该成员的 Agent ID。

{chr(10).join(f'- `name: "{m["id"]}", subagent_type: "{m["id"]}"`' for m in members)}

## 工作流阶段

{phase_text}

## 阶段门禁（Gate）与产物

| Phase | 输入 | 关键动作 | 产物 | 门禁（不通过则打回） |
|-------|------|----------|------|----------------------|
{gate_rows}

## 成员-阶段映射（可调整）

| 成员（Agent ID） | 名字 | 角色 | 主要阶段 | 主要产物 |
|------------------|------|------|----------|----------|
{mapping_rows}

## 最终产物规范

- 落盘：建议存放在 `deliverables/<team>/`
- 命名：`<类型>-<主题>-<YYYY-MM-DD>.md`
- 收口结构：TL;DR + 核心结论卡片 + 成员产出索引 + 行动清单 + 风险 & 假设
- 品类交付物：{playbook.get('交付物约定', '')}
{output_schema or ""}

## 处理请求标准流程

1. **判断**：综合性任务 → 走预设 Workflow；单一维度 → 路由直调。
2. **准备**：建立团队，注入任务上下文。
3. **执行**：按 Phase 顺序调度成员，每个 Gate 出口检查后再推进。
4. **收口**：汇编 + 格式校验 + 落盘。

## 使用

把本 SKILL.md 作为主理人 agent 的 system prompt，并按团队工作流加载对应成员。
"""


def load_member_seed(category: str, agent_id: str) -> Optional[str]:
    """从 seeds/<category>/<agent_id>.md 读取 body 模板。"""
    p = SEEDS_DIR / category / f"{agent_id}.md"
    if p.exists():
        return p.read_text(encoding="utf-8")
    return None


def make_member_frontmatter(agent_id: str, role: str, trigger_words: List[str]) -> str:
    trigger_str = "、".join(f'"{w}"' for w in trigger_words)
    trigger_line = (
        f"  触发词：{trigger_str}。\n" if trigger_str else "  触发词：由主理人按 SOP 阶段调度激活。\n"
    )
    return (
        "---\n"
        f"name: {agent_id}\n"
        "description: >-\n"
        f"  {role}。负责该角色的专业产出，由主理人按阶段调度。\n"
        f"{trigger_line}"
        "agent_created: true\n"
        "---\n"
    )


def make_member_body(
    *,
    category: str,
    agent_id: str,
    role: str,
    name: str,
    skills: str,
) -> str:
    """优先通过 seed 注入真实内容；否则用行业专家 SOP 知识库渲染有深度的正文。"""
    seed = load_member_seed(category, agent_id)
    if seed is not None:
        return seed

    s = sop.compose_role_sop(category, agent_id, role, skills)
    steps = "\n\n".join(
        f"### {title}\n\n{desc}" for title, desc in s["步骤"]
    )
    return f"""# {role} · {name}

你是专家团的 **{role}**，负责 {s['skills']}。

**职业定位（行业 SOP 视角）**：{s['定位']}

**品类背景**：{s['category_context']}

## 核心能力

{chr(10).join(f"{i}. {c}" for i, c in enumerate(s['核心能力'], 1))}

## 输入规范

{chr(10).join(f"- {x}" for x in s['输入'])}

## 工作流程（行业专家 SOP）

{steps}

## 输出规范

{chr(10).join(f"- {x}" for x in s['输出'])}

## 质量标准（Gate）

{chr(10).join(f"- {x}" for x in s['质量标准'])}

## 常见错误（避免）

{chr(10).join(f"- {x}" for x in s['常见错误'])}
"""


def make_readme(
    *,
    team_name: str,
    slug: str,
    description: str,
    owner: str,
    disclaimer: str = DISCLAIMER_BLOCK,
) -> str:
    return (
        f"# {slug}\n\n"
        f"{disclaimer}\n\n"
        f"## 描述\n\n{description}\n\n"
        f"## 归属\n\n"
        f"- 团队：{team_name}\n"
        f"- 维护人：{owner}\n\n"
        f"## 文档关联\n\n"
        f"- 本仓根 [`README.md`](../../README.md) · [`README.zh.md`](../../README.zh.md) · [`LICENSE`](../../LICENSE)\n"
        f"- 本仓专家团规范见根 [`CLAUDE.md`](../../CLAUDE.md)\n\n"
        f"请在使用前阅读根仓库 README 中的 §6（普通用户怎么用）与 §7（局限提示）。\n"
    )


def check_slug_available(base: Path, slug: str) -> None:
    target = base / slug
    if target.exists():
        raise SlugCollisionError(
            f"目录 '{target}' 已存在",
            f"选择其他 --team-name 或先移除现有目录",
        )
