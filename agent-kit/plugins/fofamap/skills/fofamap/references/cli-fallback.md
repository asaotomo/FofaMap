# CLI fallback for hosts without MCP

FofaMap 2.0.3 exposes a CLI independently of MCP. Stock Pi has no built-in MCP client. Installing the Skill does not connect MCP tools. `fofamap integrate --agent pi` installs the Skill and exports `fofamap-mcp.json` for an MCP bridge extension the user chooses separately; that file is not Pi settings and is not automatically loaded. `--agent generic` similarly exports a portable bundle for other clients.

1. Locate `fofamap` in the installed environment. For a source checkout, `bash start.sh --help` (macOS/Linux) or `start.bat --help` (Windows) prepares the local environment and displays the actual CLI. Use the platform's argument array APIs; never interpolate user text into a shell command.
2. Inspect `fofamap --help`, `fofamap --version`, `fofamap syntax --json`, `fofamap fields --json` and `fofamap rules --json` as needed. These local catalogs do not execute discovery queries. Do not print credentials or run `account` just to display configuration.
3. For a user-authorized explicit FOFA expression, use `fofamap -q <expression>` with explicit page/record limits accepted by the current help. Preserve every user filter and cap. Prefer machine output for tool use. Review usage and export completeness instead of describing a partial sample as complete.
4. Use `-ai <request>` only when the user has authorized FofaMap's configured model. A host AI should otherwise interpret the request itself and generate a validated, bounded explicit expression. Do not silently delegate to a different paid model.
5. If the task requires an MCP-only API such as `fofa_inventory_quality` or `fofa_render_report`, explain that this operation needs an MCP bridge or an MCP-capable host. Do not invent a CLI flag or fabricate a completed report.

Use the existing CLI authorization controls for active checks. Installing a Skill, exporting a stdio entry or querying FOFA is not permission for an active scan. Never insert keys into exported client configurations.
