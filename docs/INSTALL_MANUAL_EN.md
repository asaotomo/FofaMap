# Manual macOS / Linux installation

**Quick start.** Extract the full archive. Double-click `start.command` on macOS or run `bash start.sh` on macOS or Linux. The first launch needs internet access. Use the same entry next time. This leaves your PATH intact. Open `install.command` or run `bash install.sh` for command registration, repair or removal.

Choose Chinese / English as the first installer step. The account guide and future sessions use this language. Change it later under Settings → Interface language; no YAML editing is required. Automation accepts `-Language en` (Windows) or `--language en` (macOS/Linux).

The installer supports install, repair and uninstall: first use offers Install; existing installations offer Repair or Uninstall; `0` cancels. Repair reinstalls dependencies and restores the command. Offline uninstall needs no Python and retains source, settings, keys, results, reports, databases and backups. Automation: `install.bat -Action install|repair|uninstall` (Windows) or `bash install.sh --action install|repair|uninstall` (macOS/Linux); the pipe denotes alternatives and is not part of the command. See [installation management](../README_EN.md#install-repair-and-uninstall).

Use the [one-click installer](../README_EN.md#install) for the recommended setup. These steps are for custom environments and troubleshooting.

### macOS / Linux: four installation steps

Run one command at a time in the extracted folder with a compatible 64-bit Python 3.10–3.13.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
fofamap --version
```

After installation, run `.venv/bin/python scripts/check_installation.py` to verify the version and local MCP service without using account quota.

![Local installation check on macOS](https://raw.githubusercontent.com/asaotomo/FofaMap/0a3c8fdfb7956d37b40c0f59b4a9a88e695870a3/docs/assets/readme/2.0.3/check.png)

The final line should say `FofaMap, version 2.0.3`. Activate `.venv` again in each new terminal, or call `.venv/bin/fofamap` directly. If the version differs, check the source directory and the active Python environment.
