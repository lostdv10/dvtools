"""文件改名规则与批量执行。预览阶段不修改磁盘。"""

import os
import re
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

AUDIO_EXTENSIONS = {".mp3", ".flac", ".wav", ".m4a", ".ogg", ".aac"}
Rule = Callable[[Path], str | None]


def swap_music(path: Path) -> str | None:
    """只交换第一个连字符两侧的内容，保留歌名中的其他连字符。"""
    if path.suffix.lower() not in AUDIO_EXTENSIONS:
        return None
    author, _, song = path.stem.partition("-")
    if not author.strip() or not song.strip():
        return None
    return f"{song.strip()} - {author.strip()}{path.suffix}"


def space_dashes(path: Path) -> str:
    """沿用原脚本，只处理两侧都没有空白的连字符。"""
    stem = re.sub(r"(?<!\s)-(?!\s)", " - ", path.stem)
    return stem + path.suffix


@dataclass(frozen=True)
class Change:
    source: Path
    target: Path
    reason: str = ""

    def describe(self) -> str:
        names = f"{self.source.name} → {self.target.name}"
        return f"跳过（{self.reason}） {names}" if self.reason else names


def preview(directory: Path, rule: Rule) -> list[Change]:
    """只查看当前层的普通文件，把所有同名冲突都标出来。"""
    candidates = []
    for path in sorted(directory.iterdir()):
        if path.is_symlink() or not path.is_file():
            continue
        name = rule(path)
        if name and name != path.name:
            candidates.append((path, path.with_name(name)))

    # 多个源文件可能得到同一目标名，不能由遍历顺序决定保留哪一个。
    counts = Counter(target for _, target in candidates)
    changes = []
    for source, target in candidates:
        reason = ""
        # 已占用其他文件目标名的文件也留在原处，避免冲突双方被拆开。
        if source in counts:
            reason = "原名是其他文件的目标"
        elif counts[target] > 1:
            reason = "多个文件目标同名"
        elif os.path.lexists(target):
            reason = "目标已存在"
        changes.append(Change(source, target, reason))
    return changes


def execute(changes: list[Change]) -> list[str]:
    """只执行预览中通过检查的项目，返回逐项错误。"""
    errors = []
    for change in changes:
        if change.reason:
            continue
        source, target = change.source, change.target
        try:
            if source.is_symlink() or not source.is_file():
                errors.append(f"{source.name} 已移走或不再是普通文件")
                continue
            # 确认期间目标可能已出现。Windows 的 rename 本身也拒绝覆盖。
            if os.name == "nt":
                source.rename(target)
            else:
                # Unix 的 rename 会覆盖目标，改用独占创建硬链接后移除旧名。
                os.link(source, target)
                source.unlink()
        except OSError as error:
            errors.append(f"{source.name} → {target.name} 失败：{error}")
    return errors
