# dvtools

本机复用 Anaconda base 的 Python 3.13、Typer、PySide6 和 pytest。uv 和两个应用入口位于用户 PATH 中的 `~\.local\bin`。系统默认 Python 保持不变。

```powershell
dvtools stats "你好"
dvtools-gui
$py = 'H:\ProgramData\anaconda3\python.exe'
& $py -m pytest -q
```

## 安装和维护

在项目根目录用全局 uv 预览依赖变动。共享环境使用已安装的兼容版本，uv.lock 记录独立解析的版本。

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

在 `src/dvtools/core/` 中编写独立的 Python 逻辑，在 `cli.py` 和 `gui.py` 中分别处理输入和显示。文本统计示例的字符数包含换行符，末尾换行不会额外增加一行。测试位于 `tests/`，GUI 测试使用 Qt 离屏模式。
