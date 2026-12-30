<h1 align="center">FofaMap 2.0.3<br>AI Asset Discovery &amp; Security Analysis</h1>

<p align="center">
  <strong>Turn a request or a query into authorized asset discovery, organized evidence and a report your team can review.</strong>
</p>

<p align="center">
  <a href="https://github.com/asaotomo/FofaMap/releases/tag/v2.0.3"><img src="https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@0a3c8fdfb7956d37b40c0f59b4a9a88e695870a3/docs/assets/readme/brand/badge-version.svg" alt="Version 2.0.3"></a>
  <img src="https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@0a3c8fdfb7956d37b40c0f59b4a9a88e695870a3/docs/assets/readme/brand/badge-platforms.svg" alt="Windows, macOS and Linux">
  <a href="#mcp"><img src="https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@0a3c8fdfb7956d37b40c0f59b4a9a88e695870a3/docs/assets/readme/brand/badge-mcp.svg" alt="37 MCP tools"></a>
  <a href="LICENSE"><img src="https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@0a3c8fdfb7956d37b40c0f59b4a9a88e695870a3/docs/assets/readme/brand/badge-license.svg" alt="Apache 2.0"></a>
</p>

<p align="center">
  <a href="README.md">Simplified Chinese</a> · <strong>English</strong> &nbsp; · &nbsp;
  <a href="https://github.com/asaotomo/FofaMap/releases/download/v2.0.3/FofaMap-2.0.3-source.zip"><strong>Download 2.0.3</strong></a> ·
  <a href="https://github.com/asaotomo/FofaMap/releases/download/v2.0.3/FofaMap-2.0.3-offline-demo.zip"><strong>Offline demo ZIP</strong></a> ·
  <a href="#organization-map">Map</a> ·
  <a href="#install">Quick start</a> ·
  <a href="#agent-install">MCP &amp; Skill</a> ·
  <a href="docs/USER_GUIDE_EN.md">User guide</a> ·
  <a href="https://github.com/asaotomo/FofaMap/releases/tag/v2.0.3">Release notes</a>
</p>

<p align="center">
  <img src="https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@99f793911f98e186924a494b8e0eb30638f25680/docs/assets/readme/2.0.3/en/poster.png" width="100%" alt="FofaMap 2.0.3 · Evidence-Driven AI Asset Discovery and Security Analysis · Organization and Asset Map">
</p>

**FofaMap** supports evidence-driven AI asset discovery and security analysis. It helps security teams reconcile records from the FOFA search index with their own asset inventory. Use the terminal wizard or CLI for a known query. For a multi-step review, an optional AI assistant can plan the work and show which steps ran. Anyone on your team can open the resulting HTML report in a browser.

<a id="whats-new"></a>
<a id="organization-map"></a>

## Try the new map without an account

[Download the sample reports (about 132 KB)](https://github.com/asaotomo/FofaMap/releases/download/v2.0.3/FofaMap-2.0.3-offline-demo.zip), extract the ZIP and open `security-review.en.html` in a browser. If you already have the full release, the file is in `examples/reports/`. Each report works offline on its own. Keep both files together to switch languages.

The report screenshots show the fictional inventory in the release package. The terminal screenshots show FofaMap 2.0.3 running on macOS.

### Organization overview

Open **Relationships**. The default **Overview** shows Tidearc Group at the center, surrounded by the subsidiaries, branch and affiliated organization in the report. Select an entity to see its domains and how the report matched them.

![Organization overview with Tidearc Group at the center, dashed lines to five other entities and two head office domains in the side panel](https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@4816ab60a9ded9ba17dd66b398880553e006612a/docs/assets/readme/2.0.3/en/organization-overview.png)

The head office has three rows each for `tidearc.test` and `fleet.test`. Select **View 6 rows** to check rows 1 through 6 in the source table. Dashed lines group entities in the report. They do not establish corporate control or asset ownership.

### Asset graph

1. **Reconcile the totals.** Under **Relationships**, select **Full screen** to open **All assets**. Of the 26 rows in the report, 24 are linked. Select **Needs review · 2**. Two organizations list `berth.test`, while none lists `unlisted.test`. The shared row counts once.
2. **Check the evidence.** Switch to **Asset graph** and expand `quaynest.test`. The side panel shows why six records were grouped under Quaynest. Their organization names match. You can also inspect each host, port and protocol.
3. **Verify the rows.** Select **View table · 6 rows**. You should see the original rows 7 through 12. Filter for `site-09` to narrow the table to one row. **Clear filters** restores all 26.

![English asset graph with the quaynest.test branch expanded, six hosts and a link to the source table](https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@0a3c8fdfb7956d37b40c0f59b4a9a88e695870a3/docs/assets/readme/2.0.3/en/branch.png)

<details>
<summary>See the All assets view and the six source rows for quaynest.test</summary>

![All assets view showing six entities, 24 linked rows and two rows needing review](https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@0a3c8fdfb7956d37b40c0f59b4a9a88e695870a3/docs/assets/readme/2.0.3/en/map.png)

![Filtered source table showing the original row numbers 7 through 12](https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@0a3c8fdfb7956d37b40c0f59b4a9a88e695870a3/docs/assets/readme/2.0.3/en/rows.png)

</details>

**Why does the [report overview](#reports) flag six rows for review when the map shows two?** The overview counts four unverified rows and two candidates by confidence level. The map counts rows that cannot be assigned to a single organization. Read the confidence labels alongside the grouping evidence. Confirm ownership with internal records and the responsible team. A link in the map cannot establish a vulnerability.

<a id="choose"></a>

## What changed since 2.0.2?

| Task | What you can do in 2.0.3 |
| --- | --- |
| [Review several organizations](#organization-map) | Search the full map, switch between domains, hosts and rows, and keep conflicting or unmatched records visible. |
| [Audit an AI task](#agent) | Compare planned and completed steps, pages used and rows before deduplication. Check citations and gaps against the original request. |
| [Share host profiles and statistics](#reports) | Generate Markdown, HTML and Excel together with saving and reporting enabled, even without a model. |
| [Check inventory quality](#quality) | Get counts and example row numbers for duplicate IDs, conflicting owners, stale evidence and missing fields. |
| [Review an export](docs/USER_GUIDE_EN.md#pagination) | Check why an MCP export stopped and how many rows may remain. Eligible paginated exports can resume in segments under the original shared budget. |
| [Work in an AI client](#mcp) | The MCP server now exposes 37 tools, up from 31. Preview configuration changes, verify the server version and check installed Skill files. |

<a id="install"></a>
<a id="windows-install"></a>

## Quick start

**Download [FofaMap-2.0.3-source.zip](https://github.com/asaotomo/FofaMap/releases/download/v2.0.3/FofaMap-2.0.3-source.zip)** and extract the entire archive to a writable local folder. Stay online for the first launch while the launcher sets up an isolated Python environment. Use the same launcher next time. Skip installation if you only want to explore the sample.

| Platform | Open the wizard | Check the version from the extracted folder | Optional manager |
| --- | --- | --- | --- |
| [Windows 10/11 x64 or Windows 11 ARM](docs/INSTALL_WINDOWS_EN.md) | Double-click `start.bat` | Run `.\start.bat --version` in PowerShell | `install.bat` |
| [macOS](docs/INSTALL_MANUAL_EN.md) | Double-click `start.command` | `bash start.sh --version` | `install.command` |
| [Linux](docs/INSTALL_MANUAL_EN.md) | `bash start.sh` | `bash start.sh --version` | `bash install.sh` |

Expect `FofaMap, version 2.0.3`. Quick start keeps the installation in this folder. To use `fofamap` from any directory, run the manager in the last column and open a new terminal. Keep the installation folder in place.

<details>
<summary>Verify the installation and local MCP server without credentials</summary>

After the first launch, run the command for your platform in the extracted folder. The check starts a local MCP server and verifies the version, source and tool list without using FOFA or model quota.

- Windows PowerShell — `.\.venv\Scripts\python.exe .\scripts\check_installation.py`
- macOS / Linux — `.venv/bin/python scripts/check_installation.py`

![Local macOS check showing version 2.0.3, 37 MCP tools and Installation check PASS](https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@0a3c8fdfb7956d37b40c0f59b4a9a88e695870a3/docs/assets/readme/2.0.3/check.png)

</details>

<a id="configure"></a>
<a id="configuration"></a>
<a id="first-query"></a>
<a id="query-language"></a>

### Run your first FOFA index query

1. **Set up your account.** Enter your own [FOFA](https://fofa.info/) API key in the local wizard. Email is optional. Choose **N** to skip model setup. You can press **Esc** to skip account setup and return via **8 → 2**. To switch the interface to English, use **8 → 5**.
2. **Check the defaults.** Press **Enter** after each menu number. Under **8 → 7 → 1**, enter a page limit of **1**, **3** rows per page and **N** for historical data. These settings persist. Under **8 → 7 → 3**, disable direct connections and finish the prompts to save.
3. **Return to the main menu and select 2 · Asset search.** Enter a FOFA expression within your authorized scope. Choose **Use configured fixed fields** and answer **N** to keep your page, history and export settings. If prompted about liveness checks and Nuclei scanning, answer **N** to each separately.
4. **Read the result.** Compare total matches with rows retrieved. If you saved the results, follow the path shown in the terminal. Check the default folder under **8 → 7 → 2**. An ordinary asset search exports rows. Use the sample above to try the interactive map.

![English main menu in a macOS terminal with Asset search selected](https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@0a3c8fdfb7956d37b40c0f59b4a9a88e695870a3/docs/assets/readme/2.0.3/en/menu.png)

> **Protect your keys.** The wizard tries the system keychain first. If it offers to save a key as plain text in YAML, choose **N** to decline and supply `FOFA_API_KEY` through a secure environment instead. Keep credentials out of chat, command arguments, screenshots and issues.

[First session](docs/USER_GUIDE_EN.md#first-query) · [Fields and account permissions](docs/USER_GUIDE_EN.md#smart-fields) · [Pagination and quota](docs/USER_GUIDE_EN.md#pagination)

<a id="agent"></a>
<a id="deep-search"></a>
<a id="smart-fields"></a>
<a id="recipes"></a>
<a id="scan"></a>

## When do you need AI?

| Task | Where to start | Where the data goes |
| --- | --- | --- |
| Use an exact FOFA expression and fixed fields | **2 Asset search** or CLI `-q` | FOFA receives the query. Account permissions and quota apply. No model is required. |
| Review a host, summarize distributions or process several expressions | **3 Host details**, **4 Statistics** or **5 More searches** | FOFA supplies index data. Downloading a website icon also contacts its source. |
| Plan from a description or let AI select fields | **1 AI assistant** or CLI `-ai`. Set up a model under **8 → 4**. | The model provider may receive instructions, field descriptions and sample rows. Optional public research contacts an external service and may cost extra. |
| Work in your current AI client | [MCP and Skill](#mcp) | The client's model can do the analysis without a second model key. Your client and any remote server may receive submitted data. |

**Smart selection** picks fields locally without a model. **AI selection** can ask a configured model to choose fields and page counts.

**Specify scope and limits together.** For example, “Use only the authorized list I provided. Limit the whole task to one page and three records. Skip public research and direct connections. List completed steps, skipped steps and questions for the owner separately.”

The model selects tools and fields from the full request. Local checks cover syntax, account capabilities, constraints and budget. A place name in an organization name stays separate from any geographic filter. Review failed and skipped steps against the original scope. When public research is enabled, check the dates and wording of cited sources and distinguish them from inferences. Disabling research still allows FOFA and model calls.

For recurring reviews, record the source and observation date. A FOFA update timestamp alone cannot tell you whether a service is still reachable today.

**If authorization covers only index lookups, keep liveness checks, website icon downloads and Nuclei scans off.** Each can contact a site directly. In an existing report, `200*` means a retry returned a response after certificate verification failed. The server's identity remains unverified.

<a id="reports"></a>
<a id="exports"></a>
<a id="pagination"></a>
<a id="evidence"></a>

## Three checks before sharing

![English report overview showing 100 matches, 26 sample records, 12 high-confidence rows and 6 needing review](https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@0a3c8fdfb7956d37b40c0f59b4a9a88e695870a3/docs/assets/readme/2.0.3/en/overview.png)

**If a query matches 100 records, how many can you review?** The report contains 26 rows. It gives you no basis for assessing the other 74.

| Check | What to look for |
| --- | --- |
| Coverage | Compare completed and planned queries, pages and rows before deduplication. Limits, permissions, failures and skipped steps can leave gaps. Record them as unknowns. |
| Attribution | Recorded entities or usable `org` values can produce a map in an asset report. Missing comparable fields mean insufficient evidence. A failed comparison means no match. Statistics and host profiles omit the organization map. |
| Recipient access | HTML supports offline review, sorting and printing. Archive Markdown or reconcile XLSX, CSV and JSONL records. **Filtered HTML still contains all embedded rows.** For a subset, export visible rows to CSV or distinct values from one column to TXT, then inspect the file. |

`--report-lang both` produces Chinese Markdown plus English and Chinese HTML from the same run. Interface labels change language. Original field values, source titles and model text retain their wording. `--no-save` controls automatic result saving. Check the separate `--no-report` option and any explicit `--report-file` path too.

[Reports and maps](docs/USER_GUIDE_EN.md#reports) · [Export formats](docs/USER_GUIDE_EN.md#exports) · [Schedules and snapshots](docs/USER_GUIDE_EN.md#schedule)

<a id="integrations"></a>
<a id="mcp"></a>
<a id="mcp-tools"></a>
<a id="agent-install"></a>

## Connect your AI assistant

MCP lets the client call tools. The Skill explains when to use them, how to respect limits and how to report findings. Importing a `.skill` file alone leaves the server disconnected. This example previews the changes for Codex from the extracted folder. [Check client support](docs/USER_GUIDE_EN.md#mcp) first. Pi requires a separate MCP bridge, and LM Studio needs a compatible loader for Skills.

```bash
bash start.sh integrate --list
bash start.sh integrate --agent codex --dry-run
```

In Windows PowerShell, use `.\start.bat` in place of `bash start.sh`. Replace `codex` with your client ID. Review the paths, then repeat the second command without `--dry-run` to install. Refresh or restart the client, inspect its tool list and run `bash start.sh integrate --agent codex --check-stale` to check the Skill. The local server check and a successful call inside the client verify different things.

<details>
<summary>Copy these instructions to an assistant with terminal and configuration access</summary>

```text
Install FofaMap 2.0.3 from https://github.com/asaotomo/FofaMap/releases/tag/v2.0.3.
Check for existing installations and verify the full ZIP against SHA256SUMS.
Use the launcher in an isolated environment. Run the local installation check.
Preview changes, back up existing settings and configure only this client.
Verify the tools loaded in the client and check the installed Skill version and files.
Leave credential entry to me in the local wizard. Do not read or print secrets.
Skip online queries, direct connections and scans.
Report verified steps, failures and any remaining manual work separately.
```

[Client compatibility](docs/USER_GUIDE_EN.md#mcp) · [Download the portable Skill](https://github.com/asaotomo/FofaMap/releases/download/v2.0.3/fofamap.skill)

</details>

<a id="quality"></a>

### Test the connection with three fictional rows

Ask the client to call `fofa_inventory_quality` on the [three sample rows](agent-kit/skills/fofamap/references/inventory-quality.md) as of `2026-12-26` with a 90-day threshold. Expect **two distinct IDs**. Row 2 reveals a duplicate ID and conflicting owners. Row 3 has no owner and its evidence is stale. The tool itself returns counts and example row numbers without calling FOFA or a model. Redact real inventory data before submitting it.

<details>
<summary>Copy the test input for fofa_inventory_quality</summary>

```json
{
  "records": [
    {"asset_id":"A-07","owner":"Ops","source":"CMDB","observed_at":"2026-11-01"},
    {"asset_id":"A-07","owner":"IT","source":"change log","observed_at":"2026-12-01"},
    {"asset_id":"B-03","source":"CMDB","observed_at":"2026-02-01"}
  ],
  "as_of":"2026-12-26",
  "stale_after_days":90
}
```

This checks the supplied records only. Ask the inventory owner to reconcile the conflicting entries before merging them.

</details>

<a id="transports"></a>
<a id="rest-api"></a>
<a id="schedule"></a>
<a id="cli-reference"></a>

Local connections use stdio by default. Review [transports and authentication](docs/USER_GUIDE_EN.md#transports) before remote deployment. Internal systems can use the [REST API / OpenAPI](docs/USER_GUIDE_EN.md#rest-api) or [CLI](docs/USER_GUIDE_EN.md#cli-reference). Recurring reviews need a [scheduler worker](docs/USER_GUIDE_EN.md#schedule). Check scope, fields and dates before comparing snapshots.

[All 37 MCP tools](docs/USER_GUIDE_EN.md#mcp-tools) · [Supported clients](docs/USER_GUIDE_EN.md#mcp) · [Report settings](docs/USER_GUIDE_EN.md#reports)

<a id="troubleshooting"></a>
<a id="upgrade"></a>
<a id="install-repair-and-uninstall"></a>

## Updates and troubleshooting

- **Setup stopped or command missing** — Reopen the local launcher, check folder permissions and inspect `results/install/`. Open a new terminal after registering a command.
- **Empty results** — Check syntax, authentication, permissions, quota and network errors. Only a successful request returning zero matches supports a statement about that query.
- **Upgrade or repair** — Close other FofaMap and MCP processes and back up settings and results. For a manager installation, `fofamap --update` fetches the latest stable release. For a manual pip installation, use the original installation method. Refresh your client and check the version and Skill afterward.
- **Uninstall** — Reopen the manager. Source, credentials, settings, databases and reports remain on disk. Remove client integrations separately using the [maintenance guide](docs/USER_GUIDE_EN.md#upgrade).

<a id="community"></a>

Use FofaMap only within your authorized scope. When reporting an issue, include the version, OS and redacted steps to reproduce it. Keep `config/settings.yaml`, `.env`, databases and original reports private. Revoke and rotate exposed keys. Report security concerns privately under the [security policy](docs/SECURITY.md).

**[Hx0 Studio](https://hx0studio.com)** · [FAQ](docs/USER_GUIDE_EN.md#troubleshooting) · [Issues](https://github.com/asaotomo/FofaMap/issues) · [Community and credits](docs/USER_GUIDE_EN.md#community) · [Apache 2.0](LICENSE)
