# dvtools

本机复用 Anaconda base 的 Python 3.13、Typer、PySide6 和 pytest。uv 和两个应用入口位于用户 PATH 中的 `~\.local\bin`。系统默认 Python 保持不变。

```powershell
dvtools stats "你好"
dvtools-gui
$py = 'H:\ProgramData\anaconda3\python.exe'
& $py -m pytest -q
```

## 安装和维护

在项目根目录用全局 uv 预览依赖变动。共享环境复用已安装的兼容版本，无需锁文件。

```powershell
$py = 'H:\ProgramData\anaconda3\python.exe'
uv pip install --python $py -e . --group dev --dry-run
```

若只缺 dvtools 且 base 只读，用以下方式安装到用户目录并复制命令入口。修改源码立即生效，移动项目或更换解释器后需重新安装并更新入口。

```powershell
& $py -m pip install --user --no-deps -e .
Copy-Item "$env:APPDATA\Python\Python313\Scripts\dvtools*.exe" "$HOME\.local\bin\"
```

若目标环境可写，可直接用 `uv pip install --python $py -e . --group dev`。避免在共享环境执行同步清理。默认的 uv run 和 uv sync 会创建项目虚拟环境。

## 开发

根目录的 `cli.py` 和 `gui.py` 分别是命令行和桌面入口。用 `& $py cli.py --help` 或 `& $py gui.py` 可直接运行。共享逻辑和独立脚本放在 `scripts/`，如 `text_stats.py` 和 `rename.py`。界面组件放在 `ui/`，如 `rename_panel.py`。文本统计示例的字符数包含换行符，末尾换行不会额外增加一行。测试位于 `tests/`，GUI 测试使用 Qt 离屏模式。

## 批量改名

运行 `dvtools-gui`，选择「音乐改名」或「连字符加空格」，选择目录预览，检查后点击「执行改名」并确认。

```powershell
dvtools rename-music "D:\Music" --dry-run
dvtools dash-spaces "D:\Files" --dry-run
```

省略目录使用当前目录。去掉 `--dry-run` 后会在预览结束时询问是否执行，默认取消。只处理当前层普通文件，跳过符号链接、目标已存在和目标重名的项目。失败不会回滚已成功的改名。

- 音乐改名支持 MP3、FLAC、WAV、M4A、OGG、AAC，保留扩展名大小写。按第一个半角连字符拆分，例如 `作者-歌名-Live.FLAC` → `歌名-Live - 作者.FLAC`。无法判断原顺序，作者名有连字符或重复运行时请仔细检查。
- 连字符加空格适用于所有文件，例如 `A-B-C.txt` → `A - B - C.txt`。只要一侧已有空白就保留原样。

## 书架清单导出

独立脚本只需 Python 标准库。在项目目录执行以下命令。

```powershell
python scripts/export_bookshelf.py "D:\资料\bookshelf.json"
python scripts/export_bookshelf.py "D:\资料\bookshelf.json" -o "本月书单.txt"
```

省略输入路径时读取当前目录的 bookshelf.json。默认在备份旁生成同名 TXT，不覆盖已有文件。输入应为 JSON 数组，每项包含 name，可选 author。按原顺序保留重复记录，作者缺失时留空，每行格式为 `书名 - 作者 : `。
