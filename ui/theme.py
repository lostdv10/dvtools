"""桌面主题和工具图标，使用 Qt 自带的 SVG 支持。"""

from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer

ICONS = {
    "logo": "M4 5h6v6H4z M14 5h6v6h-6z M4 15h6v5H4z M17 14v7 M13.5 17.5h7",
    "text": "M4 7V4h16v3 M12 4v16 M8 20h8",
    "music": "M9 17V5l11-2v12 M9 17a3 3 0 1 1-6 0 3 3 0 1 1 6 0 M20 15a3 3 0 1 1-6 0 3 3 0 1 1 6 0",
    "dash": "M3 5v14 M21 5v14 M7 12h10 M10 9l-3 3 3 3 M14 9l3 3-3 3",
    "folder": "M3 6q0-2 2-2h5l2 3h7q2 0 2 2v9q0 2-2 2H5q-2 0-2-2z M3 10h18",
}


def icon(name: str, color: str = "#16766c") -> QIcon:
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 24 24">
    <path d="{ICONS[name]}" fill="none" stroke="{color}" stroke-width="1.8"
    stroke-linejoin="round" stroke-linecap="round"/></svg>"""
    pixmap = QPixmap(48, 48)
    pixmap.fill(Qt.transparent)
    renderer = QSvgRenderer(svg.encode())
    with QPainter(pixmap) as painter:
        renderer.render(painter)
    return QIcon(pixmap)


STYLE = """
QWidget { font-family: "Microsoft YaHei UI"; font-size: 14px; color: #203337; }
#window { background: #f7f9fa; }
#sidebar { background: white; border-right: 1px solid #dfe7e8; }
#brand { font: bold 24px "Segoe UI"; color: #153638; }
#title { font-size: 24px; font-weight: bold; }
#muted { font-size: 13px; color: #60757c; }
#section { font-weight: bold; }
#summary { color: #0b6a60; font-weight: bold; }
QPushButton { background: white; border: 1px solid #ccdada; border-radius: 7px; padding: 8px 16px; }
QPushButton:hover { background: #eef6f5; border-color: #68a69c; }
QPushButton:focus { border-color: #168679; }
QPushButton#nav { text-align: left; padding: 12px 14px; border: none; color: #43595f; }
QPushButton#nav:checked { background: #dcf4ee; color: #08685c; font-weight: bold; }
QPushButton#primary { background: #09786b; border: none; color: white; font-weight: bold; padding: 10px 20px; }
QPushButton#primary:hover { background: #056258; }
QPushButton:disabled, QPushButton#primary:disabled { background: #e6eced; color: #78898e; border: none; }
QPlainTextEdit { background: white; color: #1c3034; border: 1px solid #d5e0e1; border-radius: 10px;
padding: 14px; font-size: 15px; selection-background-color: #157f72; selection-color: white; }
QPlainTextEdit:focus { border-color: #209986; }
"""
