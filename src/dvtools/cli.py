import typer

from dvtools.core import analyze

app = typer.Typer(no_args_is_help=True)


# 保留命令组，让只有一个子命令时也能使用 dvtools stats。
@app.callback()
def main() -> None:
    """dvtools 实用工具集。"""


@app.command()
def stats(text: str) -> None:
    """统计字符数和行数。"""
    result = analyze(text)
    typer.echo(f"字符数 {result.characters} | 行数 {result.lines}")
