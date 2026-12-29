## Setup and user preferences

For model setup use `fofamap models --configure`. It reads the chosen service's catalog and suggests parameters. `fofamap models --json` lists metadata without saving changes. A catalog response alone does not verify generation access.

Installers first offer Chinese/English and save the choice for account setup and later CLI sessions. Automation can pass `--language en` to `install.sh` or `-Language en` to `install.bat`/`install.ps1`. In the wizard, Settings → Interface language changes it directly. Settings → Returned fields controls the ordinary-query default.

In the task wizard, the field selector offers local smart selection, fixed fields and manual entry; the page limit follows the configured default unless the user opens the optional run/page/history/export adjustment. With a configured planner or default model, AI selection can choose both fields and page count within that limit. The local option (`--smart-fields`) needs no model key. Explicit CLI fields or `--no-smart-fields` override the ordinary-query default. MCP handles these choices independently.

When `report_language` is omitted, `fofa_render_report` and `fofa_agent_run` follow the saved interface language. An explicit user's language takes precedence, so pass it when known. Reconnect an already running MCP server after changing its saved startup preferences; do not claim a host has reloaded without checking. Install/repair/uninstall are local setup operations, not MCP tools. Do not expose credentials in chat while guiding setup.
