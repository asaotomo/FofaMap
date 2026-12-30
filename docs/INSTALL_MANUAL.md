# macOS / Linux 手动安装

**快捷启动。** 完整解压后，在 macOS 双击 `start.command`，或在 macOS 和 Linux 终端运行 `bash start.sh`。首次使用需要联网，无需管理员权限。以后用同一入口打开。快捷启动保留原有 PATH。要注册 `fofamap` 命令或修复、卸载，请打开 `install.command` 或运行 `bash install.sh`。

安装第一步选择简体中文 / English；之后的账号引导与日常界面沿用所选语言。需要切换时：设置与维护 → 界面语言，无需手改 YAML。自动安装可传 `-Language en`（Windows）或 `--language en`（macOS/Linux）。

安装器现支持安装、修复、卸载：首次运行选安装；已有安装选修复或卸载，`0` 取消。修复会重装依赖并恢复命令入口；卸载不需要 Python 或网络，保留源码、配置、密钥、结果、报告、数据库及备份。无人值守可用 `install.bat -Action install|repair|uninstall`（Windows）或 `bash install.sh --action install|repair|uninstall`（macOS/Linux），竖线表示三选一，不是命令的一部分。详见 [安装管理说明](../README.md#安装修复与卸载)。

推荐使用 [README 的一键安装](../README.md#install)。本文用于自定义环境和排错。

### macOS / Linux：四步安装

在解压目录逐行执行，使用兼容的 64 位 Python 3.10–3.13。

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
fofamap --version
```

安装后可运行 `.venv/bin/python scripts/check_installation.py` 验证版本与本地 MCP 服务，无需消耗账号额度。

![macOS 上安装自检通过](https://raw.githubusercontent.com/asaotomo/FofaMap/0a3c8fdfb7956d37b40c0f59b4a9a88e695870a3/docs/assets/readme/2.0.3/check.png)

最后看到 `FofaMap, version 2.0.3` 才表示版本对了。每次新开终端，要在项目目录重新激活 `.venv`；也可直接运行 `.venv/bin/fofamap`。如果版本号不符，请核对源码目录和 Python 环境。
