"""命令行和桌面界面共用的文本统计规则。"""

from dataclasses import dataclass


@dataclass(frozen=True)
class TextStats:
    """一次统计得到的字符数和行数。"""

    characters: int
    lines: int


def analyze(text: str) -> TextStats:
    """统计原文中的字符和行，空文本按零行计算。"""
    # 空格和换行符也计入字符数，因此保留首尾空白。
    character_count = len(text)

    # splitlines() 能识别 Windows 换行符，末尾换行也不会多算一行。
    line_count = len(text.splitlines())
    return TextStats(characters=character_count, lines=line_count)
