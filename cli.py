from pathlib import Path
from typing import Annotated

import typer

from scripts.rename import Rule, execute, preview, space_dashes, swap_music
from scripts.text_stats import analyze

app = typer.Typer(no_args_is_help=True)


@app.callback()
def main() -> None:
    """dvtools 实用工具集。"""


@app.command()
def stats(text: str) -> None:
    """统计字符数和行数。"""
    result = analyze(text)
    typer.echo(f"字符数 {result.characters} | 行数 {result.lines}")


def run_rename(directory: Path, rule: Rule, dry_run: bool) -> None:
    try:
        changes = preview(directory, rule)
    except OSError as error:
        raise typer.BadParameter(str(error)) from error

    for change in changes:
        typer.echo(change.describe())
    count = sum(not change.reason for change in changes)
    typer.echo(f"可改名 {count} 个，冲突 {len(changes) - count} 个")
    if dry_run or not count or not typer.confirm("确认执行改名？", default=False):
        return

    errors = execute(changes)
    typer.echo(f"成功 {count - len(errors)} 个，失败 {len(errors)} 个")
    for error in errors:
        typer.echo(error, err=True)
    if errors:
        raise typer.Exit(1)


@app.command("rename-music")
def rename_music(
    directory: Annotated[Path, typer.Argument()] = Path("."),
    dry_run: Annotated[bool, typer.Option("--dry-run", help="只预览")] = False,
) -> None:
    """交换音乐文件的作者和歌名。重复执行可能换回原顺序。"""
    run_rename(directory, swap_music, dry_run)


@app.command("dash-spaces")
def dash_spaces(
    directory: Annotated[Path, typer.Argument()] = Path("."),
    dry_run: Annotated[bool, typer.Option("--dry-run", help="只预览")] = False,
) -> None:
    """为所有文件名中两侧均无空白的连字符添加空格。"""
    run_rename(directory, space_dashes, dry_run)


if __name__ == "__main__":
    app()
