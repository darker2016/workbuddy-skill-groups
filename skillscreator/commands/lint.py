"""命令: skillscreator lint。"""

from __future__ import annotations

from pathlib import Path

import typer

from skillscreator.rules import lint_dir


def run_lint(
    path: Path = typer.Argument(..., exists=True, dir_okay=True, file_okay=False),
):
    """检查一个 skill 目录是否符合项目规范。"""

    report = lint_dir(path.resolve())
    if report.ok:
        typer.echo(f"✅  {path}  通过 lint（{len(report.violations)} 项违规）")
        raise typer.Exit(0)

    typer.echo(f"❌  {path}  lint 失败（{len(report.violations)} 项违规）")
    for v in report.violations:
        typer.echo(f"  [{v.code}] {v.message}")
        if v.hint:
            typer.echo(f"    → {v.hint}")
    raise typer.Exit(1)
