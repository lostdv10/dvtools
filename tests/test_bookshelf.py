from pathlib import Path

import pytest

from scripts.export_bookshelf import export_bookshelf


def test_export_bookshelf(tmp_path: Path) -> None:
    source = tmp_path / "bookshelf.json"
    output = tmp_path / "bookshelf.txt"
    source.write_text(
        r'[{"name":"甲\n乙","author":"作者"},{"name":"甲"},{"name":"甲","author":null}]',
        encoding="utf-8-sig",
    )
    assert export_bookshelf(source, output) == 3
    expected = "甲 乙 - 作者 : \n甲 -  : \n甲 -  : \n"
    assert output.read_text(encoding="utf-8-sig") == expected

    with pytest.raises(FileExistsError):
        export_bookshelf(source, output)
    assert output.read_text(encoding="utf-8-sig") == expected


def test_invalid_book(tmp_path: Path) -> None:
    source = tmp_path / "bookshelf.json"
    output = tmp_path / "bookshelf.txt"
    source.write_text('[{"name":"甲"},{}]', encoding="utf-8")
    with pytest.raises(TypeError, match="第 2 项"):
        export_bookshelf(source, output)
    assert not output.exists()
