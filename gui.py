import sys

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from scripts.rename import space_dashes, swap_music
from scripts.text_stats import analyze
from ui.rename_panel import RenamePanel
from ui.theme import STYLE, icon


class MainWindow(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("window")
        self.setWindowTitle("dvtools")
        self.setWindowIcon(icon("logo"))
        self.setStyleSheet(STYLE)
        self.resize(940, 610)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        sidebar = QWidget(objectName="sidebar")
        sidebar.setFixedWidth(202)
        layout.addWidget(sidebar)
        self.nav = QVBoxLayout(sidebar)
        self.nav.setContentsMargins(16, 28, 16, 22)
        self.nav.setSpacing(6)
        brand = QLabel("dvtools", objectName="brand")
        brand.setPixmap(icon("logo").pixmap(34, 34))
        header = QHBoxLayout()
        header.setContentsMargins(9, 0, 0, 0)
        header.addWidget(brand)
        header.addWidget(QLabel("dvtools", objectName="brand"), 1)
        self.nav.addLayout(header)
        self.nav.addSpacing(28)
        self.nav.addWidget(QLabel("   工具", objectName="muted"))

        self.pages = QStackedWidget()
        layout.addWidget(self.pages, 1)
        self.add_tool(
            "文本统计",
            "text",
            "输入或粘贴文本，实时统计字符数和行数。",
            self.stats_page(),
        )
        self.add_tool(
            "音乐改名",
            "music",
            "交换作者和歌名的位置。重复执行可能换回原顺序。",
            RenamePanel(swap_music, "作者 - 歌曲名.mp3   →   歌曲名 - 作者.mp3"),
        )
        self.add_tool(
            "连字符加空格",
            "dash",
            "处理所有文件类型，只为两侧都没有空白的连字符添加空格。",
            RenamePanel(space_dashes, "歌曲-作者.mp3   →   歌曲 - 作者.mp3"),
        )
        self.nav.addStretch()

    def add_tool(
        self, title: str, symbol: str, description: str, content: QWidget
    ) -> None:
        page = QWidget()
        body = QVBoxLayout(page)
        body.setContentsMargins(32, 28, 32, 26)
        body.setSpacing(8)
        body.addWidget(QLabel(title, objectName="title"))
        body.addWidget(QLabel(description, objectName="muted", wordWrap=True))
        body.addSpacing(18)
        body.addWidget(content, 1)
        index = self.pages.addWidget(page)

        # 每个工具只创建一次，切换页面时保留输入内容和预览结果。
        button = QPushButton(icon(symbol), "  " + title, objectName="nav")
        button.setIconSize(QSize(19, 19))
        button.setCheckable(True)
        button.setAutoExclusive(True)
        button.setChecked(index == 0)
        button.setCursor(Qt.PointingHandCursor)
        button.clicked.connect(lambda: self.pages.setCurrentIndex(index))
        self.nav.addWidget(button)

    def stats_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(14)
        self.editor = QPlainTextEdit()
        self.editor.setPlaceholderText("在这里输入文本…")
        layout.addWidget(self.editor)
        footer = QHBoxLayout()
        self.summary = QLabel(objectName="summary")
        footer.addWidget(self.summary, 1)
        paste = QPushButton("粘贴")
        paste.clicked.connect(self.editor.paste)
        footer.addWidget(paste)
        copy = QPushButton("复制统计", objectName="primary")
        copy.clicked.connect(
            lambda: QApplication.clipboard().setText(self.summary.text())
        )
        footer.addWidget(copy)
        layout.addLayout(footer)
        self.editor.textChanged.connect(self.update_stats)
        self.update_stats()
        return page

    def update_stats(self) -> None:
        result = analyze(self.editor.toPlainText())
        self.summary.setText(f"字符数 {result.characters} | 行数 {result.lines}")


def main() -> int:
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
