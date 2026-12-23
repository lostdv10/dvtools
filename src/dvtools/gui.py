import sys

from PySide6.QtWidgets import QApplication, QLabel, QPlainTextEdit, QVBoxLayout, QWidget

from dvtools.core import analyze


class MainWindow(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("dvtools · 文本统计")
        self.resize(640, 400)

        layout = QVBoxLayout(self)
        self.editor = QPlainTextEdit()
        self.editor.setPlaceholderText("输入或粘贴文本，实时查看统计结果")
        self.summary = QLabel()
        layout.addWidget(self.editor)
        layout.addWidget(self.summary)

        self.editor.textChanged.connect(self.update_stats)
        # 刚打开窗口时还没有输入事件，先显示空文本的统计结果。
        self.update_stats()

    def update_stats(self) -> None:
        text = self.editor.toPlainText()
        result = analyze(text)
        self.summary.setText(f"字符数 {result.characters} | 行数 {result.lines}")


def main() -> int:
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    return app.exec()
