from pathlib import Path

import pytest
from typer.testing import CliRunner

from cli import app
from scripts.rename import execute, preview, space_dashes, swap_music


@pytest.mark.parametrize(
    "command,old,new",
    [
        ("rename-music", "作者-歌名-Live.FLAC", "歌名-Live - 作者.FLAC"),
        ("dash-spaces", "A-B-C.txt", "A - B - C.txt"),
    ],
)
def test_cli(tmp_path: Path, command: str, old: str, new: str) -> None:
    source = tmp_path / old
    source.write_bytes(b"music")
    runner = CliRunner()
    args = [command, str(tmp_path)]
    result = runner.invoke(app, [*args, "--dry-run"])
    assert result.exit_code == 0 and new in result.stdout
    assert source.exists()
    assert runner.invoke(app, args, input="n\n").exit_code == 0
    assert source.exists()
    assert runner.invoke(app, args, input="y\n").exit_code == 0
    assert not source.exists()
    assert (tmp_path / new).read_bytes() == b"music"


def test_skip(tmp_path: Path) -> None:
    (tmp_path / "A-B.mp3").mkdir()
    for name in ["A-B.txt", "歌名.wav", "-歌名.ogg", "A-B.mp3/C-D.mp3"]:
        (tmp_path / name).touch()
    assert not preview(tmp_path, swap_music)
    assert space_dashes(Path("A- B.txt")) == "A- B.txt"


def test_conflicts(tmp_path: Path) -> None:
    for name in ["A-B.mp3", "A - B.mp3", "C-D.wav", "D - C.wav"]:
        (tmp_path / name).touch()
    changes = preview(tmp_path, swap_music)
    assert len(changes) == 4 and all(item.reason for item in changes)
    assert execute(changes) == []
    assert not (tmp_path / "B - A.mp3").exists()


def test_new_target_after_preview(tmp_path: Path) -> None:
    source = tmp_path / "A-B.txt"
    source.touch()
    changes = preview(tmp_path, space_dashes)
    target = tmp_path / "A - B.txt"
    target.write_bytes(b"keep")
    assert execute(changes)
    assert source.exists() and target.read_bytes() == b"keep"


def test_panel(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication, QFileDialog, QMessageBox

    from ui.rename_panel import RenamePanel

    application = QApplication.instance() or QApplication([])
    monkeypatch.setattr(
        QFileDialog, "getExistingDirectory", lambda *args: str(tmp_path)
    )
    monkeypatch.setattr(QMessageBox, "question", lambda *args: QMessageBox.Yes)
    (tmp_path / "A-B.mp3").touch()
    panel = RenamePanel(swap_music, "")
    panel.choose.click()
    panel.future.result(timeout=5)
    panel.show_result()
    assert "B - A.mp3" in panel.output.toPlainText()
    panel.apply_button.click()
    panel.future.result(timeout=5)
    panel.show_result()
    assert (tmp_path / "B - A.mp3").exists()
    panel.close()
    application.processEvents()
