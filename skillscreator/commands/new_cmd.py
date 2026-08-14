"""命令：skillscreator new。"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import List, Optional

import typer

from skillscreator import __version__
from skillscreator.exceptions import SlugCollisionError, TemplateNotFoundError
from skillscreator.generators import render
from skillscreator.generators import parse as parse_mod


def run_new(
    idea: Optional[str] = typer.Argument(None, help="一句话描述你要生成的专家团"),
    team_name: Optional[str] = typer.Option(None, "--team-name", "-t", help="团队名称"),
    lead_name: Optional[str] = typer.Option(None, "--lead-name", help="主理人名字，例 '何执舟'"),
    lead_role: Optional[str] = typer.Option(None, "--lead-role", help="主理人职位，例 '投顾总监'"),
    category: str = typer.Option("general", "--category", "-c", help="品类，决定模板选择"),
    members: int = typer.Option(3, "--members", "-m", help="自动生成的团队成员数（不含主理人）"),
    phases: int = typer.Option(3, "--phases", "-p", help="自动生成的阶段数"),
    project_dir: str = typer.Option(".", "--dir", help="生成位置（默认当前目录）"),
    force: bool = typer.Option(False, "--force", help="若目标目录已存在则覆盖"),
    dry_run: bool = typer.Option(False, "--dry-run", help="只打印不写入磁盘"),
):
    """从一个想法生成完整的 Expert Team skill 目录。"""

    # —— 解析 ——
    if idea is None:
        typer.echo("请提供一个想法，例：\n  skillscreator new '每周 AI 行业通讯，含热点扫描 + 深度解读'")
        raise typer.Exit(1)

    parsed = parse_mod.parse_idea(idea, category=category)

    final_team_name = team_name or parsed.team_name
    final_lead_name = lead_name or parsed.lead_name
    final_lead_role = lead_role or parsed.lead_role
    final_members = members
    final_phases = phases
    slug = render.team_slug(final_team_name)

    # —— 选模板（目前都是内置 heuristic） ——
    tpl = parse_mod.choose_template(parsed)
    typer.echo(f"[skillscreator v{__version__}] 选择模板: {tpl.name}")
    typer.echo(f"  team={final_team_name}  lead={final_lead_name} · {final_lead_role}")
    typer.echo(f"  members={final_members}  phases={final_phases}  slug={slug}")

    # —— 生成各部分 frontmatter + body ——
    members_spec = parse_mod.skeleton_members(parsed, n=final_members)
    phases_spec = parse_mod.skeleton_phases(parsed, n=final_phases)

    lead_fm = render.make_lead_frontmatter(
        team_name=final_team_name,
        lead_name=final_lead_name,
        lead_role=final_lead_role,
        member_ids=[m["id"] for m in members_spec],
        phases=final_phases,
        trigger_words=parsed.trigger_words,
    )
    lead_body = render.make_lead_body(
        team_name=final_team_name,
        lead_name=final_lead_name,
        lead_role=final_lead_role,
        members=members_spec,
        phases=phases_spec,
        category=parsed.category,
    )
    lead_md = lead_fm + "\n" + lead_body

    member_mds = []
    for m in members_spec:
        m_fm = render.make_member_frontmatter(m["id"], m["role"], m.get("triggers", []))
        m_body = render.make_member_body(
            category=parsed.category,
            agent_id=m["id"],
            role=m["role"],
            name=m.get("name", ""),
            skills=m.get("skills", ""),
        )
        member_mds.append((f"{m['id']}.md", m_fm + "\n" + m_body))

    readme_md = render.make_readme(
        team_name=final_team_name,
        slug=slug,
        description=parsed.description,
        owner=parsed.owner_hint,
    )

    # —— 写入 ——
    base = Path(project_dir).resolve()
    if not force:
        render.check_slug_available(base, slug)
    target = base / slug
    target.mkdir(parents=True, exist_ok=True)

    files = [(f"{slug}-team-lead.md", lead_md)] + member_mds + [("README.md", readme_md)]
    if dry_run:
        typer.echo("\n[DRY RUN] 将写入以下文件：")
        for name, content in files:
            typer.echo(f"  {target / name}  ({len(content.splitlines())} lines)")
    else:
        for name, content in files:
            p = target / name
            p.write_text(content, encoding="utf-8")
            typer.echo(f"  wrote  {p}")
        typer.echo(f"\n✅ 已生成 {target}")

    # —— 下一步建议 ——
    typer.echo("\n下一步：")
    typer.echo(f"  1) 立即 lint:    skillscreator lint {target}")
    typer.echo(f"  2) 修改主理人 SKILL.md: {target}/{slug}-team-lead.md")
    typer.echo(f"  3) 手动将 '{slug}' 加入根 README.md §3 分类索引 + 附录 A")
    typer.echo(f"  4) cd {base} && git add -A && git commit -m '{final_team_name} expert team: skeleton'")
