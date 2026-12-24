"""两个批量改名工具共用的预览界面。"""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from scripts.rename import Rule, execute, preview
from ui.theme import icon

workers = ThreadPoolExecutor(max_workers=2)


class RenamePanel(QWidget):
    def __init__(self, rule: Rule, hint: str) -> None:
        super().__init__()
        self.rule = rule
        self.directory = QLabel("尚未选择目录", objectName="muted", wordWrap=True)
        self.choose = QPushButton(icon("folder"), "  选择目录")
        self.output = QPlainTextEdit(readOnly=True)
        self.output.setPlaceholderText("选择目录后，这里会列出原文件名和新文件名。")
        self.apply_button = QPushButton("执行改名", objectName="primary")
        self.apply_button.setEnabled(False)
        self.summary = QLabel("等待选择目录", objectName="summary")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(14)
        folder = QHBoxLayout()
        folder.addWidget(self.choose)
        folder.addSpacing(6)
        folder.addWidget(self.directory, 1)
        layout.addLayout(folder)
        layout.addSpacing(4)
        header = QHBoxLayout()
        header.addWidget(QLabel("改名预览", objectName="section"))
        header.addStretch()
        header.addWidget(QLabel(hint, objectName="muted"))
        layout.addLayout(header)
        layout.addWidget(self.output, 1)
        footer = QHBoxLayout()
        footer.addWidget(self.summary, 1)
        footer.addWidget(self.apply_button)
        layout.addLayout(footer)

        self.choose.clicked.connect(self.select_directory)
        self.apply_button.clicked.connect(self.confirm)

        # 后台线程处理文件，界面线程只读取已完成的结果。
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.show_result)

    def select_directory(self) -> None:
        folder = QFileDialog.getExistingDirectory(self, "选择目录")
        if folder:
            self.directory.setText(folder)
            self.future = workers.submit(preview, Path(folder), self.rule)
            self.wait_for_result(executing=False)

    def confirm(self) -> None:
        answer = QMessageBox.question(
            self,
            "确认改名",
            f"将修改 {len(self.changes)} 个文件名，是否继续？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if answer == QMessageBox.Yes:
            self.future = workers.submit(execute, self.changes)
            self.wait_for_result(executing=True)

    def wait_for_result(self, executing: bool) -> None:
        self.executing = executing
        self.choose.setEnabled(False)
        self.apply_button.setEnabled(False)
        self.output.setPlainText("正在改名…" if executing else "正在预览…")
        self.summary.setText("处理中…")
        self.timer.start(80)

    def show_result(self) -> None:
        if not self.future.done():
            return
        self.timer.stop()
        self.choose.setEnabled(True)
        try:
            result = self.future.result()
        except OSError as error:
            self.summary.setText("操作失败")
            self.output.setPlainText(f"操作失败：{error}")
            return

        if self.executing:
            count = len(self.changes)
            self.summary.setText("改名完成")
            self.output.setPlainText(
                f"成功 {count - len(result)} 个，失败 {len(result)} 个\n"
                + "\n".join(result)
            )
        else:
            self.changes = [item for item in result if not item.reason]
            self.output.setPlainText(
                "\n".join(item.describe() for item in result) or "没有需要改名的文件"
            )
            self.summary.setText(
                f"可改名 {len(self.changes)} 个   |   跳过 {len(result) - len(self.changes)} 个"
            )
            self.apply_button.setEnabled(bool(self.changes))
