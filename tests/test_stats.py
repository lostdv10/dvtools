import pytest
from typer.testing import CliRunner

from dvtools.cli import app
from dvtools.core import TextStats, analyze


@pytest.mark.parametrize(
    "text,expected",
    [
        ("", TextStats(0, 0)),
        ("A\r\nB", TextStats(4, 2)),
        ("你好\nA", TextStats(4, 2)),
        ("A\n", TextStats(2, 1)),
    ],
)
def test_analyze(text: str, expected: TextStats) -> None:
    assert analyze(text) == expected


def test_cli() -> None:
    result = CliRunner().invoke(app, ["stats", "你好\nA"])
    assert result.exit_code == 0
    assert result.stdout.strip() == "字符数 4 | 行数 2"


def test_gui(monkeypatch: pytest.MonkeyPatch) -> None:
    # 创建 Qt 应用前启用离屏模式，测试时无需弹出窗口。
    monkeypatch.setenv("QT_QPA_PLATFORM", "offscreen")
    from dvtools.gui import MainWindow, QApplication

    application = QApplication.instance() or QApplication([])
    window = MainWindow()
    assert window.summary.text() == "字符数 0 | 行数 0"
    window.editor.setPlainText("你好\nA")
    assert window.summary.text() == "字符数 4 | 行数 2"
    window.close()
    application.processEvents()
