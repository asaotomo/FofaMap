<h1 align="center">FofaMap 2.0.3</h1>

<p align="center">
  <strong>Evidence-driven AI asset discovery and security analysis</strong>
</p>

<p align="center">
  <a href="README.md">简体中文</a> &nbsp;·&nbsp; <strong>English</strong>
</p>

<p align="center">
  <img src="https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@v2.0.3/docs/assets/readme/2.0.3/brand/poster.png" width="100%" alt="FofaMap 2.0.3 · From asset discovery to reviewable reports">
</p>

<p align="center">
  <a href="https://github.com/asaotomo/FofaMap/releases/latest"><img src="https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@v2.0.3/docs/assets/readme/brand/badge-version.svg" alt="Version 2.0.3"></a>
  <img src="https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@v2.0.3/docs/assets/readme/brand/badge-platforms.svg" alt="Windows, macOS and Linux">
  <a href="docs/USER_GUIDE_EN.md#mcp-tools"><img src="https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@v2.0.3/docs/assets/readme/brand/badge-mcp.svg" alt="37 MCP tools"></a>
  <a href="LICENSE"><img src="https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@v2.0.3/docs/assets/readme/brand/badge-license.svg" alt="Apache License 2.0"></a>
</p>

<p align="center">
  <a href="#install"><strong>Quick start</strong></a> &nbsp;·&nbsp;
  <a href="#organization-map">Organization &amp; asset map</a> &nbsp;·&nbsp;
  <a href="#agent-install">Install with your Agent</a> &nbsp;·&nbsp;
  <a href="#reports">Reports and screenshots</a> &nbsp;·&nbsp;
  <a href="docs/USER_GUIDE_EN.md">Full guide</a> &nbsp;·&nbsp;
  <a href="docs/releases/v2.0.3.md">2.0.3 release notes</a>
</p>

**Turn a request or a query into authorized asset discovery, organized evidence and a report your team can review.**

FofaMap brings FOFA search, host profiles, statistics, AI task planning and asset reporting into one workflow. Start with the terminal wizard, then use MCP from your existing AI assistant or connect CLI, REST API and schedules to your systems.

| Your goal | How FofaMap helps |
| --- | --- |
| Find assets within scope | Explicit queries, batch search and favicon hashes, with page and record limits |
| See organization and asset relationships | Explore entity, domain and host groups, inspect their grouping basis and return to source rows |
| Understand assets and changes | Host profiles, distribution statistics, scheduled tasks and historical snapshots |
| Start with natural language | AI tool and field selection, with scope, budgets, public sources and execution records |
| Deliver reviewable results | Markdown / HTML reports, relationship maps and XLSX / CSV / JSONL records |
| Work in your own Agent | 37 MCP tools, a companion Skill, host installers and connection checks |

**Preview before installing:** download the [English sample report](examples/reports/security-review.en.html) and [Chinese edition](examples/reports/security-review.html) into the same folder, then open either in a browser. These synthetic examples support offline filtering, maps and language switching.

<a id="organization-map"></a>

## A core 2.0.3 update · Organization & asset map

**Start with the organization overview, then follow the graph to individual records.** For inventories spanning several entities, review organization and domain groups first, then inspect hosts and services. This helps reconcile inventories, review the grouping basis and explain findings to your team.

- **Organization overview** puts the report's entities, domains and asset rows on one canvas, with explicit labels for linked records, review needed, no match and insufficient evidence.
- **Asset graph** offers domain, host and row views. Expand a branch, inspect its node details and use **View table** to return to the matching records.
- **Readable at scale**: full screen, search, continuous zoom and pan. Unassigned records stay separate, and each row is counted once. The HTML works offline; reports generated through MCP / Skill use the same graph.

![Organization overview in the running application, with fictional demo data](https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@8bb77886a386788b7c565e8a0a3935c12d2ebe4a/docs/assets/readme/2.0.3/zh/organization-map.png)

*Organization overview: review entity and domain groups, then locate a node for inspection.*

![Asset graph and node details in the running application, with fictional demo data](https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@8bb77886a386788b7c565e8a0a3935c12d2ebe4a/docs/assets/readme/2.0.3/zh/organization-detail.png)

*Expand branches to inspect hosts, services and matching rows. These screenshots show the actual Chinese application interface. All organizations, domains, IP addresses and relationships shown here are fictional; no real user assets are included.*

Download the [offline sample report](examples/reports/security-review.en.html#relationships), open it locally in a browser and select **Relationships** to try the overview, asset views and node details. No FOFA account or model is required.

**Reading the graph:** links and exact organization / domain matches explain groups within this report. They do not establish corporate control, asset ownership or vulnerabilities. Colors retain text labels; shared evidence, conflicts and missing information still need human review.

<a id="install"></a>
<a id="windows-install"></a>

## Start in three steps

**1. Download and launch.** Get `FofaMap-2.0.3-source.zip` from [Releases](https://github.com/asaotomo/FofaMap/releases/latest) and extract the entire archive into a writable local folder. Stay online on the first launch while the launcher prepares an isolated environment and opens the wizard.

| Platform | First and subsequent launches | Optional: command registration, repair and removal |
| --- | --- | --- |
| Windows 10/11 x64 or Windows 11 ARM | Double-click **`start.bat`** | `install.bat` |
| macOS | Double-click **`start.command`** | `install.command` |
| Linux | Run **`bash start.sh`** | `bash install.sh` |

Quick start installs within this folder. Run the manager in the last column to use `fofamap` from any directory. Keep the installation folder; rerun the manager to repair the entry point after moving it.

<a id="configure"></a>

**2. Configure FOFA.** Enter your FOFA API Key in your own terminal; email is optional. Standard queries need no model key. Configure a model later if needed, or press **Esc** to explore the interface first. Keep keys out of chat and screenshots.

<a id="first-query"></a>

**3. Run your first query.** Select **2 · Asset search**, enter a FOFA expression for your authorized scope, choose fixed fields and a small page limit, and answer **N** to scanning. Move with **↑ ↓** or numbers, confirm with **Enter**, and return with **Esc / 0**.

![FofaMap 2.0.3 version and installation checks, captured from actual Chinese output](https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@v2.0.3/docs/assets/readme/2.0.3/zh/quick-start.png)

The new release screenshots show actual runs using the Chinese interface. You can switch the application to English in Settings.

[Windows troubleshooting](docs/INSTALL_WINDOWS_EN.md) · [macOS / Linux installation](docs/INSTALL_MANUAL_EN.md) · [First query tutorial](docs/USER_GUIDE_EN.md#first-query)

<a id="choose"></a>
<a id="configuration"></a>
<a id="smart-fields"></a>

## From a query to an AI task

### Start with an explicit scope

The command below uses macOS / Linux shell quoting. Replace `example.com` with your authorized domain; Windows beginners can use the wizard. Without a registered command, replace `fofamap` with `bash start.sh` or `.\start.bat` in PowerShell.

```bash
fofamap -q 'domain="example.com"' -f host,ip,port,protocol,title \
  --size 3 --pages 1 --max-records 3 \
  --no-check-alive --no-full --no-save
```

This requests at most one page and three records from the FOFA index, without a model, liveness checks or saved files. **Total matches differ from records retrieved in this run.** FOFA determines account permissions and remaining quota.

![Actual FofaMap 2.0.3 query output with account details redacted](https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@v2.0.3/docs/assets/readme/2.0.3/zh/query.png)

Screenshots show real output; index results and counts change over time. Example domains illustrate syntax and do not grant authorization.

<a id="whats-new"></a>
<a id="agent"></a>
<a id="deep-search"></a>

### Let AI plan a multi-step task

Describe your goal in **1 · AI assistant**, or use the CLI. Check the provider and model at **8 → 4 · Model setup** first, then replace the example scope with your own:

```bash
fofamap -ai 'Query only domain="example.com", at most 3 website records. Do not expand scope or scan. Write an English briefing.' \
  --size 3 --pages 1 --max-records 3 --no-check-alive \
  --no-deepseek-search --report-lang en --report-file results/brief.md
```

AI selects search, host profiles, statistics, favicon or batch tools from the full request. Local code validates syntax, capabilities, scope and hard limits. A place name inside an organization name does not automatically become a geographic filter. Public research is a separate option, with sources and inferences retained. Review the execution steps and compare the final report with your original request.

| Workflow | Services needed | Good fit |
| --- | --- | --- |
| Manual `-q` with fixed fields | FOFA | You have a precise expression and want to control each request |
| Built-in `-ai` / AI field selection | FOFA + your configured model provider | You want to start with a natural-language task |
| Host Agent + MCP / Skill | FOFA + the host's model | You want queries, analysis and reports in your existing assistant |

Your model provider may receive the request and selected results; web search may incur separate charges. Liveness checks, icon retrieval and Nuclei scanning connect directly to relevant sites and require authorization. Disabling web search does not make model or FOFA calls offline.

<details>
<summary>Next: host profiles, statistics, icons, batch queries and schedules</summary>

- **Host profiles**: `-hq` aggregates ports, protocols and products; responses describe the current check.
- **Statistics**: `-cq` groups results by dimensions and cannot replace an itemized inventory.
- **Favicon and batch queries**: reuse hashes or batches of expressions; a matching hash alone cannot establish ownership.
- **Schedules**: run tasks periodically and keep historical reports; check dates, scope and comparability before interpreting changes.
- **Optional Nuclei**: enable only with authorization; MCP scanning uses a precise plan and approval mechanism.

[Common tasks](docs/USER_GUIDE_EN.md#recipes) · [AI and source review](docs/USER_GUIDE_EN.md#agent) · [Schedules](docs/USER_GUIDE_EN.md#schedule)

</details>

<a id="reports"></a>
<a id="exports"></a>
<a id="pagination"></a>

## Deliver results to your team

![FofaMap 2.0.3 distribution statistics HTML report in a browser](https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@v2.0.3/docs/assets/readme/2.0.3/zh/report.png)

<details>
<summary>View distribution details from the same report</summary>

![Actual distribution details, Chinese interface](https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@v2.0.3/docs/assets/readme/2.0.3/zh/report-stats.png)

</details>

The image shows a distribution report generated from a real query. HTML reports with asset records also support offline filtering, sorting, printing and an organization–asset relationship map. Expand the map, zoom and inspect node details. Confidence includes text labels to show evidence strength; **leads and map groupings alone cannot confirm ownership or a vulnerability.**

| Audience | Recommended format | Purpose |
| --- | --- | --- |
| Reviewers | HTML | Read offline, inspect sources, filter records and explore maps |
| Project maintainers | Markdown | Archive conclusions, evidence gaps and follow-up actions |
| Data analysts | XLSX, CSV, JSONL | Review records or import them into an inventory system |

Use `--report-lang both` to create Chinese Markdown and Chinese / English HTML editions from one task. Host and statistics modes also generate reports when saving and reporting are enabled, without a model.

**Before sharing:** filtering changes the visible HTML view; the file still contains every embedded record. To share a subset, export and review visible CSV rows or a single-column TXT file. Preserve skipped strategies, unresolved conditions and failed queries as evidence gaps rather than calling them “no assets.”

[Reports and maps](docs/USER_GUIDE_EN.md#reports) · [Export formats](docs/USER_GUIDE_EN.md#exports) · [Pagination and quota](docs/USER_GUIDE_EN.md#pagination)

<a id="integrations"></a>
<a id="mcp"></a>
<a id="mcp-tools"></a>
<a id="transports"></a>
<a id="agent-install"></a>

## Use FofaMap in your Agent

**MCP provides tools; the Skill provides the workflow.** Your host model can understand the request and write reports without a separate FofaMap model key. Only delegation to the built-in FofaMap Agent needs its own model configuration. Installation does not supply a FOFA account or authorize scanning.

After installing the application, run:

```bash
fofamap integrate --list
fofamap integrate --agent codex --dry-run
fofamap integrate --agent codex
```

Replace `codex` with your host ID and install only the host you need. The installer merges configuration, keeps backups and uses absolute Python and server paths. Restart or refresh the host's MCP / Skill list afterward.

The [compatibility matrix](docs/AGENT_INTEGRATIONS.md) covers Codex, Cursor, Claude Code, OpenCode, LM Studio, WorkBuddy, ZCode, Pi, DeepSeek Harness and more. **Use the matrix and `integrate --list` for actual support boundaries**: some hosts need a bridge or manual loading. Generated configuration alone does not prove a working connection. Pi requires a separately selected MCP bridge; LM Studio has no native Skill loader.

<details open>
<summary>Copy to your Agent: download and install the application, MCP and Skill</summary>

Give this prompt to an Agent with terminal and local configuration access. Clients without those permissions will need your assistance.

```text
Install FofaMap 2.0.3, its MCP server and companion Skill for my current host.
Official repository: https://github.com/asaotomo/FofaMap
Read the official README, docs/AI_INSTALL.md and docs/AGENT_INTEGRATIONS.md first.
Identify my OS, exact client and installation location; ask if unclear.
Check existing installations. Download the complete source from the official
2.0.3 Release and install in an isolated environment.
Preserve and back up existing settings; modify only the current host.
Choose its installer from integrate --list. For unsupported clients, consult
official MCP/Skill documentation rather than guessing paths or claiming success.
Let me enter the FOFA Key locally in the wizard, never in chat, command arguments
or public files. Do not require a FofaMap model key when using the host's model.
Check the version and quota-free MCP handshake. Then list tools inside the host,
call fofa_validate_query and fofa_fields, and verify Skill version and content.
Before an online query, confirm my authorized scope and quota; retrieve at most
one record with liveness off. Do not automatically scan or expose ports.
Report completed steps, required user actions and failed checks separately.
```

[Full installation prompt and checks](docs/AI_INSTALL.md) · [Download the generic .skill package](agent-kit/fofamap.skill)

</details>

Run a local MCP handshake without consuming FOFA or model quota:

```bash
fofamap --version
fofamap-mcp --check --expect-version 2.0.3
fofamap integrate --agent codex --check-stale
```

This checks the server process; verify loading inside the host separately. Local stdio is the default, with Streamable HTTP and legacy SSE available. See [transports and authentication](docs/USER_GUIDE_EN.md#transports) for service deployment.

<a id="rest-api"></a>
<a id="schedule"></a>

For internal systems, use [REST API / OpenAPI](docs/USER_GUIDE_EN.md#rest-api), [CLI parameters](docs/USER_GUIDE_EN.md#cli-reference) or [scheduled tasks](docs/USER_GUIDE_EN.md#schedule).

<a id="query-language"></a>
<a id="recipes"></a>
<a id="cli-reference"></a>
<a id="troubleshooting"></a>
<a id="upgrade"></a>
<a id="install-repair-and-uninstall"></a>

## Updates, maintenance and help

- **Check the version**: run `bash start.sh --version` in the extracted folder, or `.\start.bat --version` in Windows PowerShell. Expect `FofaMap, version 2.0.3`.
- **Update**: installations made with the manager can use `fofamap --update` for the latest official stable Release. Use your original package manager for manual pip installations. Refresh your host and check the Skill afterward.
- **Repair or remove**: reopen the installation manager. Removal preserves source, configuration and results. Remove host MCP / Skill entries separately with `fofamap integrate --agent <host> --uninstall`.
- **No account / command not found**: explore the offline report first; real queries need a FOFA Key. Open a new terminal or use the local launcher. Run `fofamap --setup` to configure your account.
- **Errors or empty results**: distinguish syntax, permission, quota and network errors from empty results. Host details and statistics depend on membership capabilities. Authentication failure is not zero assets.
- **Configuration and keys**: keep them in your own environment. Do not upload `config/settings.yaml`, `.env`, databases, logs or unredacted reports.

[Full FAQ](docs/USER_GUIDE_EN.md#troubleshooting) · [Update and removal details](docs/USER_GUIDE_EN.md#upgrade) · [Configuration](docs/USER_GUIDE_EN.md#configuration)

<a id="scan"></a>
<a id="evidence"></a>
<a id="community"></a>

Use FofaMap within your authorized scope. Review confidence, responses and sources against the actual environment. Include the version, OS and redacted reproduction details when reporting problems. Follow the [security policy](docs/SECURITY.md) for private disclosures.

**[Hx0 Studio](https://hx0studio.com)** · [Issue tracker](https://github.com/asaotomo/FofaMap/issues) · [Community and acknowledgements](docs/USER_GUIDE_EN.md#community) · [Apache 2.0](LICENSE)
