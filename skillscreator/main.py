"""Typer 应用根：注册所有子命令。"""

import typer

from skillscreator import __app_name__, __version__
from skillscreator.commands import new_cmd, wizard, lint, doctor, list_cmd, bundle

app = typer.Typer(
    name=__app_name__,
    help="把一个想法落地成完整的 WorkBuddy-style Expert Team skill 目录。",
    no_args_is_help=True,
    add_completion=False,
)


def _version_callback(value: bool):
    if value:
        typer.echo(f"{__app_name__} v{__version__}")
        raise typer.Exit()


@app.callback(invoke_without_command=False)
def main(
    version: bool = typer.Option(
        False, "--version", "-V", help="显示版本", callback=_version_callback
    )
):
    """skillscreator — Expert Team skill 生成器。"""
    pass


app.command("new")(new_cmd.run_new)
app.command("wizard")(wizard.run_wizard)
app.command("lint")(lint.run_lint)
app.command("doctor")(doctor.run_doctor)
app.command("list")(list_cmd.run_list)
app.command("bundle")(bundle.run_bundle)
