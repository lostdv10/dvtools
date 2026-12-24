"""将书架 JSON 导出为每行一本的阅读清单。"""

import argparse
import json
from pathlib import Path


def export_bookshelf(source: Path, output: Path) -> int:
    """按备份顺序导出书名和作者，返回导出的书籍数量。"""
    books = json.loads(source.read_text(encoding="utf-8-sig"))
    if not isinstance(books, list):
        raise TypeError("书架 JSON 的最外层应为数组。")

    # 先检查所有记录，避免中途遇到格式错误时留下不完整的清单。
    lines = []
    for index, book in enumerate(books, start=1):
        if not isinstance(book, dict) or not isinstance(book.get("name"), str):
            raise TypeError(f"第 {index} 项缺少有效的 name 字段。")

        name = book["name"]
        author = book.get("author")
        if author is None:
            author = ""
        if not isinstance(author, str):
            raise TypeError(f"第 {index} 项的 author 应为文字或空值。")

        # 字段内的换行改为空格，冒号后留空方便写阅读笔记。
        name = " ".join(name.splitlines())
        author = " ".join(author.splitlines())
        lines.append(f"{name} - {author} : \n")

    # x 模式只创建新文件，保护之前已经写过笔记的清单。
    with output.open("x", encoding="utf-8-sig") as file:
        file.writelines(lines)
    return len(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "source",
        type=Path,
        nargs="?",
        default=Path("bookshelf.json"),
        help="书架备份，默认读取当前目录的 bookshelf.json",
    )
    parser.add_argument(
        "-o", "--output", type=Path, help="输出路径，默认在备份旁生成同名 .txt 文件"
    )
    args = parser.parse_args()
    output = args.output or args.source.with_suffix(".txt")
    try:
        count = export_bookshelf(args.source, output)
    except FileExistsError:
        parser.error(f"{output} 已存在，请用 -o 指定新的文件名。")
    except (OSError, TypeError, ValueError) as error:
        parser.error(str(error))
    print(f"已导出 {count} 本书到 {output.resolve()}")


if __name__ == "__main__":
    main()
