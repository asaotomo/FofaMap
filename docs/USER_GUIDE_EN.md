# FofaMap 2.0.3 · User guide

[Product overview](../README_EN.md) · **English** · [Simplified Chinese](USER_GUIDE.md)

[Download the offline demo](https://raw.githubusercontent.com/asaotomo/FofaMap/0a3c8fdfb7956d37b40c0f59b4a9a88e695870a3/docs/assets/readme/2.0.3/report-samples.zip) and open `security-review.en.html` before you install anything. The report uses fictional data. The terminal captures show the English interface running on macOS. Switch languages via **8 → 5**.

| Get started | Reports and integrations | Administration |
| --- | --- | --- |
| [Install](#install) · [Account](#configure) · [First session](#first-query) | [AI assistant](#agent) · [Deep search](#deep-search) | [Schedules](#schedule) · [Maintenance](#upgrade) |
| [Menu guide](#choose) · [Field selection](#smart-fields) | [Reports](#reports) · [Exports](#exports) | [Configuration](#configuration) · [Troubleshooting](#troubleshooting) |
| [Syntax](#query-language) · [Examples](#recipes) · [Pagination](#pagination) | [MCP and Skills](#mcp) · [REST API](#rest-api) | [CLI reference](#cli-reference) · [Example notes](#evidence) |

<a id="install"></a>

## 1. Installation

**Extract the entire `FofaMap-2.0.3-source.zip` archive into a writable local folder.** Stay online during the first launch. The launcher prepares an isolated environment and opens the wizard. Use the same launcher next time.

| Platform | First and subsequent launches | Optional installation manager |
| --- | --- | --- |
| Windows 10/11 x64 or Windows 11 ARM | Double-click **`start.bat`** | `install.bat` |
| macOS | Double-click **`start.command`** | `install.command` |
| Linux | Run **`bash start.sh`** | `bash install.sh` |

Quick start keeps the installation in this folder and leaves your PATH unchanged. Use the manager in the last column to register the `fofamap` command, repair an installation or uninstall it. If the download stops, reopen the launcher. Logs are in `results/install/`.

**Installation manager.** The installation menu and command registration instructions below apply to the optional manager. Select Chinese or English, or press Enter for the saved or system default. Quick start chooses the language automatically. You can change it in Settings. When using a local installation, replace `fofamap` below with `.\start.bat` (Windows PowerShell) or `bash start.sh` (macOS and Linux) from the extracted folder.


The installer needs an internet connection to set up Python, install dependencies and register the command. An interactive installation then opens account setup. After an unattended installation, open a new terminal and run `fofamap --setup`.


<details>
<summary>macOS / Linux: install from a terminal or work around missing execute permission</summary>

### macOS / Linux: one installation command

Alternatively, enter the extracted project directory in a terminal and run the installer and version check below. This also works if a macOS ZIP extraction does not preserve executable permissions for double-click launch.

```bash
bash install.sh
bash start.sh --version
```


See [manual macOS / Linux installation](INSTALL_MANUAL_EN.md) for custom setups.

</details>

<a id="windows-install"></a>

For Windows issues, see the [Windows walkthrough and troubleshooting](INSTALL_WINDOWS_EN.md). For macOS/Linux, see [manual installation](INSTALL_MANUAL_EN.md). Rerun the installer for repair or uninstall; see [maintenance](#upgrade).

After the first launch, run `.venv/bin/python scripts/check_installation.py` on macOS/Linux or `.\.venv\Scripts\python.exe .\scripts\check_installation.py` in Windows PowerShell from the extracted folder.

![Local CLI and MCP checks on macOS, showing 37 tools and Installation check PASS](https://raw.githubusercontent.com/asaotomo/FofaMap/0a3c8fdfb7956d37b40c0f59b4a9a88e695870a3/docs/assets/readme/2.0.3/check.png)

<a id="configure"></a>

## 2. Set your FOFA key

1. Sign in to [FOFA](https://fofa.info/) and copy your **API key** from your account page; register first if needed.
2. Paste it into the account form opened by the installer. Email is optional. Save and verify as prompted.
3. Press **N** to skip AI setup for now. You can add a model later in **Settings → Model setup**.

If the form did not open, or you need to change the key, run:

```bash
fofamap --setup
```


If the keychain is unavailable, the wizard may offer plain-text storage in YAML. Choose **N** to decline and supply `FOFA_API_KEY` through your secure environment. A FOFA key grants access to your account. A model provider may require a separate key. Keep both out of logs, screenshots and issues. Once your FOFA key is configured, the menu opens without an account check. Viewing account status or running a query contacts FOFA.

<a id="first-query"></a>

## 3. Run your first search

### Check where your data goes

To explore the interface, try filtering and exporting the [synthetic inventory](../examples/reports/security-review.en.html) offline. Use only authorized scope for real queries.

| Operation | Data destination | Check before starting |
| --- | --- | --- |
| FOFA index query | FOFA receives the query and may charge against your quota. | Check the page limit and page size at **8 → 7 → 1**. To avoid model calls, use an explicit expression and fixed fields in Asset search. |
| Natural-language planning, AI field selection or analysis | The configured model may receive your request, field descriptions or sample results. | Review the provider at **8 → 4**. Remove secrets and any business information you cannot share. |
| Web search | Public research requests go to the search service and may cost extra. | Check the setting for this run. `--no-deepseek-search` disables DeepSeek Search for this run. FofaMap may still contact the model provider and FOFA. |
| Liveness checks, website icon retrieval or scans | These operations may directly contact a target or the icon source. | For an index-only search, confirm liveness is off at **8 → 7 → 3**, skip website icon retrieval and answer **N** to scanning. |

**Turning off checks for one run.** If liveness checks are enabled in preferences, the wizard asks whether to keep them on for applicable queries. Choose **N** to turn them off for this run or **Esc** to cancel. Explicit CLI options keep their existing behavior.

**Saving and sharing.** Check the default output folder at **8 → 7 → 2**. Filtering changes the current view while hidden rows remain in the HTML file. To share only a subset, [export and inspect the visible rows](#reports).

### Start with the wizard

```bash
fofamap
```


1. Use the arrow keys to choose **Asset search**, then press Enter.
2. Enter a FOFA expression for your authorized scope without outer shell quotes. For example, `domain="example.com"`; replace it with your own authorized scope.
3. Choose **Use configured fixed fields** (or Smart selection) under **Fields for this query**. Answer **N** to **Adjust this run's page limit, historical data and export options?** to use the configured default. To run only one page, answer **Y** and set **Maximum pages for this run** to `1`. Decline direct connections if prompted, then answer **N** to Nuclei scanning.
4. Wait for the results table. Page size follows your configuration; use the command below if you want an explicit three-record cap.

Use the arrow keys to select an item, **Enter** to confirm and **Esc** to go back. In **Settings → Preferences**, check the saved page limit and connection policy before your first run. The screenshot shows the defaults on a fresh installation.

![English preferences on macOS, showing direct connections off](https://raw.githubusercontent.com/asaotomo/FofaMap/0a3c8fdfb7956d37b40c0f59b4a9a88e695870a3/docs/assets/readme/2.0.3/en/preferences.png)

### Or copy a command: three records, no scan

The following query has an explicit collection limit. Replace the sample domain with one you are authorized to review. It requires no model, limits retrieval to one page of three rows and disables liveness and automatic saving.

```bash
fofamap -q 'domain="example.com"' -f host,ip,port,protocol,title \
  --size 3 --pages 1 --max-records 3 \
  --no-check-alive --no-full --no-save
```

Compare the total matches reported by FOFA with the rows you actually received. This example requests at most three rows. Two services can share an IP while using different hostnames or protocols.

Read the command left to right: `-q` decides what to find; `-f` chooses returned fields; `--size 3` sets page size; `--pages 1` limits pages; `--max-records 3` caps total rows. `--no-save` disables automatic result saving for this query. FOFA quota still applies.

Windows beginners can use the wizard above to avoid CMD/PowerShell quoting differences. The command’s quoting is for macOS/Linux; see the [Windows guide](INSTALL_WINDOWS_EN.md) if you need shell-specific syntax.

**You are ready to use FofaMap.** Next, [export a file](#exports), [investigate in natural language](#agent), or [connect your AI assistant](#mcp).

<a id="choose"></a>

## 4. Choose how you want to work

| Goal | Entry point | FOFA key | Extra model |
|---|---|:---:|:---:|
| Search, profile, aggregate, export with known syntax | CLI / wizard | Yes | No |
| Describe a task; let the tool plan and summarize | Local `-ai` Agent | Yes | Configured model required |
| Work inside Codex, Cursor, Claude, etc. | MCP + Skill | Yes | Usually the host’s model |
| Repeat inventory and compare snapshots | schedule + separate worker | Yes | Not for fixed queries with analyze=false |
| Call it from another program | REST API | Yes | Only for Agent endpoints |
| Active scanning | Entry point + Nuclei + exact approval | When collecting targets from FOFA | No for deterministic local scans |

**Index queries, liveness and scanning have separate controls.** FOFA provides index records. `--check-alive` opens HTTP or TCP connections to targets. `-n` starts the Nuclei approval process. Answering **N** to scanning leaves liveness settings unchanged. The introductory command uses `--no-check-alive` and omits `-n`.

### Home and settings menus

Run `fofamap`. Move with **↑ ↓** or a number, then press **Enter** to confirm. A `›` opens a submenu. Press **Esc** or select `0` to go back one level with the previous item highlighted. Both actions exit at the main menu.

| Task | Path from the main menu |
| --- | --- |
| Choose a query tool | `1` AI assistant, `2` Asset search, `3` Host details, `4` Statistics, or `5` More searches |
| Manage schedules or look up fields | `6` Schedules or `7` Reference |
| View or edit your account | `8` Settings → `1` Account status or `2` Edit account |
| View or configure models | `8` Settings → `3` Model status or `4` Model setup |
| Change language or default fields | `8` Settings → `5` Interface language or `6` Returned fields |
| Change one set of defaults | `8` Settings → `7` Preferences → `1` Query defaults, `2` Export settings, or `3` Check settings |
| Run setup again or check for updates | `8` Settings → `8` Setup and updates |

To change just the export format, press `8 ↵`, `7 ↵`, then `2 ↵`. With an account configured, the menu opens without waiting for a network check. Viewing account status or running a query contacts FOFA.

In Schedules, `4` pauses future runs and lets the current run finish. To stop (`6`) or delete (`d`) a schedule, select the task and confirm. The default answer is No. Deleting a schedule keeps its archived reports.

Explicit scan/no-scan instructions take priority over AI advice. A user-requested scan prepares candidates and asks for exact plan approval even when AI advises against it. Statistics-plus-scan retains aggregates and fetches bounded targets within the same query scope, reporting partial coverage. Empty targets, query errors, and missing plan approval prevent execution.

### Change the interface language at any time

Open **Settings → Interface language**, choose Chinese or English, and save. It takes effect immediately and is remembered for future sessions without reentering credentials or models.

```bash
fofamap
```


<a id="query-language"></a>

## 5. Learn FOFA queries step by step

**Query fields and return fields are different catalogues.** `domain="baidu.com"` is a condition; `-f host,ip,port` chooses result columns. `product.version` may be a query condition but is not a Stats dimension; syntax fields such as `sdk_hash` are not necessarily return fields.

| Syntax | Meaning | Example |
|---|---|---|
| `=` / `==` / `!=` | Match / exact / exclude | `domain=="baidu.com"` |
| `&&` / `\|\|` / `()` | AND / OR / grouping | `(port=80 \|\| port=443) && country="CN"` |
| `domain` / `host` / `ip` | Domain / host / IP or CIDR | `ip="192.0.2.0/24"` (syntax only) |
| `title` / `header` / `body` | Page evidence | `title="Bing"` |
| `app` / `product` | Official fingerprint / product label | Look up rules; do not guess app names |
| `country` / `region` / `city` | Country / region / city | `country="CN" && city="Shanghai"` |
| `status_code` | Indexed HTTP status | `status_code=200` or `status_code="200"` |
| `after` / `before` | FOFA update time | `after="2026-11-01"`, not first discovery |
| `is_cloud` / `cert.is_valid` | Boolean fields | `is_cloud=true` |

Use straight double quotes around strings. On macOS/Linux, outer single quotes preserve the inner double quotes. On PowerShell, prefer outer single quotes and verify the native argument retains inner quotes; PowerShell versions differ in native argument handling. Paste the FOFA expression into the wizard if needed. Avoid curly quotes. Use English city names; Chinese region names work for China, and country codes are supported.

### Inspect the local syntax catalogue

This makes no FOFA request. Structural validation does not certify membership, app-name existence, or all server semantics.

```bash
fofamap syntax
```


### Inspect return fields and membership capabilities

No FOFA quota is consumed. For a complete machine-readable view, use the MCP tool `fofa_fields(section="all")`.

```bash
fofamap fields
```


<a id="smart-fields"></a>

### How can AI choose columns and page counts?

In **AI task assistant** or **Asset search**, open **Fields for this query**. To change pages just for this run, answer **Y** to the following **Adjust this run's page limit, historical data and export options?** prompt and set **Maximum pages for this run**. Answer **N** to keep the configured default.

- **Smart selection** uses local rules for columns and keeps the current page limit (the configured default or the optional per-run override). Ordinary searches need no model key. Save this default under **Settings → Returned fields**.
- **AI selection** appears when a planner or default model is configured. The model chooses columns and a page count within your limits and membership permissions. The assistant uses your task description. For ordinary, batch and icon searches you can add a request such as “Show the first 150 rows by city.” The model receives this description, suggested columns and limits. Leave the description blank to share only suggestions and limits. Keep credentials out of it.
- Fixed and manual fields remain available. AI selection applies to this run only.

With 100 rows per page and a five-page ceiling, a request for the first 150 rows selects two pages and keeps at most 150 rows. Agent queries share the page limit. Batch searches apply the plan to each query group. Host profiles and statistics use their existing interfaces. In an AI task request, “first N rows / N rows per page / at most N pages” also bounds actual retrieval even without AI column selection and never exceeds CLI caps.

After selection, the terminal shows a **Fields and pages for this run** panel before execution and in the final output: the source (AI selection or local fallback), actual fields and their count, max pages, rows per page, and max records. If AI validation fails and local rules take over, the fallback is labelled explicitly. Markdown and HTML reports record the same selection, and the MCP result exposes it in `selection`.

The selector checks permissions, column count, effective page size and page count. It gives the model up to two corrections for invalid choices or a first-page column mismatch. Local rules take over if corrections fail or the selector model is unavailable. The selector keeps columns fixed after output starts and does not retry empty results, authentication failures or exhausted quota. Agent planning and summaries still require a working model.

```bash
fofamap
```


Use `--smart-fields` or `--no-smart-fields` to toggle the original smart selection. It defaults to off for ordinary searches and on for AI tasks. Use `--ai-fields` for model selection. Ordinary searches can add `--field-intent "Show the first 150 rows by city"`. For fixed columns use `-f host,ip,port,title` without `--ai-fields`.

<a id="recipes"></a>

## 6. Examples

### Look up an official app name first

This ThinkPHP example only looks up local rules; it does not search global assets. Copy the returned query and add your authorized scope explicitly.

```bash
fofamap rules --rule ThinkPHP
```


### Browse rule categories before choosing a product query

The bundled reference contains **1,909 product rules across 166 official categories** plus **5 high-risk exposure rules**. Product rules keep the query expressions returned by the official rule library and carry a confirmation date; older mappings not confirmed in the current catalog sample stay labelled `legacy`. High-risk rules can be found by name or CVE and are exposure-only, not a vulnerability confirmation; some precise queries have a membership requirement (for example `product.version` needs Business or above), so each rule also exposes `min_tier` and `fallback_query`, and static rule planning retains broad inventory hints. The vulnerability agent instead prefers official intervals with indexed-version evidence and never labels a broad hint as precise. Categories cover web servers, frameworks, databases, OA/ERP/CRM, mail, operations, cloud/containers, network/security devices, AI, industrial control, cameras, printers, storage, remote management, and industry systems.

[Official library](https://fofa.info/library) · [Category and rule details](FOFA_RULES.md).

```bash
fofamap rules --rule-categories
```


### Filter industrial-control rules

This only reads local fingerprint names and queries; it does not connect to industrial equipment. Filter by an exact official category, or use `-k product` to search names and aliases.

```bash
fofamap rules --rule-category 工业控制
```


### Filter artificial-intelligence rules

The examples below show local product rules in the AI category. Combine a search with an authorized scope and record caps; a product fingerprint is only exposure, not proof of a vulnerability.

```bash
fofamap rules --rule-category 人工智能
```


MCP `fofa_rules` supports `keyword`, `category`, and `limit` (default 50, maximum 200). `category_summary` provides the full category navigation (including 高危漏洞); `matched_count` and `has_more` identify undisplayed matches. `verified / verified_at` record the catalog confirmation state and date; `kind` separates product rules from high-risk exposure rules. Read only the matched slice, not the whole library, into model context. Earlier Chinese category terms such as 框架 / 中间件 / OA / 运维面板 remain searchable.

See [Deep search and advisory sources](#deep-search) for the lookup status, dates and source labels.

### Combine a domain with an indexed HTTP status

The condition is applied by FOFA; it does not freshly request each website. Bare and quoted numeric status values are supported.

```bash
fofamap -q 'domain="baidu.com" && status_code=200' -f host,port,status_code --size 3 --pages 1 --max-records 3 --no-check-alive --no-full --no-save
```


### Filter collected rows by status and keyword

This requests status_code explicitly, then applies -i 200 and -k 百度 (the Chinese name for Baidu) locally. Filtering happens after retrieval, so fetched rows may still cost quota. With liveness disabled, -i requests the indexed status_code field and drops rows without a matching value. The filter alone makes no active requests.

```bash
fofamap -q 'domain="baidu.com"' -f host,port,status_code,title -i 200 -k 百度 --size 3 --pages 1 --max-records 3 --no-check-alive --no-full --no-save
```


### Optional: actively check one website now

This actively connects to one collected HTTP(S) endpoint, unlike the passive index recipes. Use only an authorized scope.

Read response status and certificate identity separately. A trailing asterisk such as `200*` marks an HTTP response received over an unverified connection. The server’s identity remains unconfirmed.

| Result | Interpretation |
| --- | --- |
| HTTP status code or `200*` | An HTTP response was received. Only 2xx responses count as HTTP successes. A 429 also counts as rate limiting. |
| `Open` | A TCP connection succeeded. Application health is still unknown. |
| `Timeout` or `ConnErr` | The attempt timed out or failed to connect. This alone cannot establish an outage. |
| `TLS`, `DNS` or `Error` | A TLS, resolution or other error left the result inconclusive. |
| `Blocked`, `Deferred` or `N/A` | Excluded from the checked total because of policy, deferral or an inapplicable address. |

```bash
fofamap -q 'domain="bing.com" && host="www.bing.com"' -f host,port --size 1 --pages 1 --max-records 1 --check-alive --no-save
```


### Profile a single host

Requires Host API access. `--no-host-detail` requests compact output; omit it for per-port details. A domain may map to a shared IP; ports on that IP are not proof they all belong to the domain’s operator.

```bash
fofamap -hq www.bing.com --no-host-detail --no-save
```


Host aggregation preserves and displays the top-level `domain` list, per-port `update_time`, and `products` fields `product`, `company`, `category`, `level` and the hardware flag (`soft_hard_code` or `sort_hard_code`); levels are rendered readably (for example `4 · Support layer`) and a product-details table adds company/category/level/hardware. When `detail=false` returns no per-port rows, top-level `port`, `protocol`, `product` and `category` arrays drive the overview and the report labels the compact mode explicitly. Associated domains are FOFA index leads, not proof of ownership.

Non-AI `-hq` also writes host-profile Markdown (README), HTML and Excel reports. When liveness checking is enabled (`--check-alive`, the saved default or the wizard choice), `-hq` and host profiles selected by AI also probe every port returned by the profile. HTTP-family services use HTTP; other protocols use TCP; UDP or unsupported entries are marked `N/A`. The local result is written to each port as `alive_status` and terminal, Markdown, HTML and machine outputs gain an Alive column: **responsive ports precede timeouts and connection failures, and each group is ordered by port number**. The Alive column uses its own status-class colours (1xx–5xx, Open, timeout, error, deferred/N/A, blocked) like asset tables. A trailing `*` means an HTTP response obtained after relaxing certificate verification, not a trusted certificate; a timeout or connection failure does not prove a port is closed. Liveness is a local observation, not a vulnerability or authorization finding. With liveness off, no active connection is made and the FOFA-indexed profile is unchanged.

### Aggregate ports and protocols

Requires Stats API access. Buckets are not a complete inventory. A dimension can return no buckets; that does not prove no such protocol exists.

```bash
fofamap -cq 'domain="baidu.com"' -f port,protocol --size 5 --no-save
```


Non-AI `-cq` also writes statistics Markdown (README), HTML and Excel reports. Stats dimensions: `protocol, domain, port, title, os, server, country, asn, org, asset_type, fidv2, icp`. Treat the public contract as the top five per dimension; `--size` cannot guarantee a larger upstream result. `product` is not a supported aggregation dimension.

With the AI entry, a broad request such as “query the global distribution of Redis” (without naming dimensions) is planned with 3–5 complementary supported dimensions—for example country, org, port, protocol and server—in one aggregate request. Explicitly named dimensions stay narrow; the word “global” describes scope and does not force a country-only result. For “all dimensions”, AI may select all 12 official stats fields (there is no artificial five-field cap). For direct `-cq`, pass multiple dimensions explicitly with `-f country,org,port`. FOFA returns the country bucket under the plural key `countries`; FofaMap canonicalizes it to `country` and localizes the label: “国家 / 国家分布” in Chinese, “Country / Countries” in English.

### Search by a website favicon hash

Fetches the specified site’s favicon/HTML, then searches FOFA by its MurmurHash3 hash. It is not a FOFA-only operation. A shared icon is a fingerprint clue, not proof of shared ownership.

```bash
fofamap -ico https://www.bing.com --size 3 --pages 1 --max-records 3 --no-check-alive --no-full --no-save
```


Use `--icon-file` instead of `-ico` for an existing file, up to 4 MiB. Fetching an arbitrary URL is not offline hashing.

### Search multiple statements from a file

The repository includes [examples/queries.txt](../examples/queries.txt), one domain query per line. `--batch-group-size 1` keeps them separate. Each statement is capped at three rows, so the combined cap is six.

```bash
fofamap -bq examples/queries.txt --batch-group-size 1 --size 3 --pages 1 --max-records 3 --no-check-alive --no-full --no-save
```


The default group size is 100, allowing homogeneous IP/domain lines to be combined with OR. Keep deduplication keys, return fields, and per-group budgets explicit. For a beginner file, use query-only lines.

<a id="exports"></a>

## 7. Save and share results

Confirm fields with a small query first. Each command below actually searches the same scope, caps the result at three rows, and writes a file. `-o` specifies the full filename; `--outdir` sets only the default directory. Captures show actual task output and artifact paths.

### Export CSV

Useful for Excel, data platforms, and simple scripts.

```bash
fofamap -q 'domain="baidu.com"' -f host,ip,port,title --size 3 --pages 1 --max-records 3 --no-check-alive --export-format csv --save -o results/readme-demo/inventory.csv
```

Site titles, banners, bodies and other strings are untrusted. CSV export prefixes a single quote to cells beginning with `=`, `+`, `-`, `@`, Tab or carriage return (including after leading whitespace) so Excel/WPS cannot execute external content as a formula. JSONL keeps original values and XLSX writes text cells.


### Export JSONL

One JSON object per line, suitable for streaming; inspect the actual exported structure.

```bash
fofamap -q 'domain="baidu.com"' -f host,ip,port,title --size 3 --pages 1 --max-records 3 --no-check-alive --export-format jsonl --save -o results/readme-demo/inventory.jsonl
```


### Export XLSX

Open directly in Excel or another spreadsheet application with headers. When an AI run has attribution grades, its XLSX export (and CSV/JSONL from the same run) adds a localized `置信度`/`Confidence` column using the same High / Medium / Unverified / Candidate labels, with `Ungraded` for a missing grade. The HTML asset table, its exported CSV and the Markdown asset table use the same column and values. The column indicates evidence strength, not confirmed ownership or a vulnerability. Direct FOFA-only exports without grades do not add an empty column.

```bash
fofamap -q 'domain="baidu.com"' -f host,ip,port,title --size 3 --pages 1 --max-records 3 --no-check-alive --export-format xlsx --save -o results/readme-demo/inventory.xlsx
```


### Send machine-readable JSON to another program

`--json` removes decorative output for parsing. A multi-page CLI run may emit multiple JSON documents; do not assume the entire stream is one JSON array. Prefer `--output-format jsonl` or JSONL export for line-oriented processing.

```bash
fofamap -q 'domain="baidu.com"' -f host,ip,port --size 1 --pages 1 --max-records 1 --no-save --json
```


<a id="pagination"></a>

## 8. Before collecting more: pagination and quota

| Value | Meaning |
|---|---|
| `size` | Rows per page, not the total row count |
| `pages` / `max_pages` | Maximum pages in one operation |
| `max_records` | Overall cap for that operation; accumulation across queries depends on the entry point |
| `total` / population | Upstream matches, not collected rows |
| `records_fetched` | Raw fetched rows; duplicates may still be billable |
| `records_returned` | Rows actually returned to the caller |
| `duplicates_removed` | Duplicates identified and removed in the current chain |
| `reported_consumed_fpoint` | Charges actually reported by the API; null if absent, not an invented zero |

CLI/export allow up to 1,000,000 rows; start much smaller. MCP conversational search is capped at **1,000 rows / 20 pages**; use `fofa_export` for larger inventories. `body` reduces effective page size to 500; `cert/banner/header` to 2,000. A smaller page does not automatically mean the population is exhausted.

### Fetch two real pages: two rows each, four total

The same query displays two actual pages. Check page numbers, returned rows, and population. Collection stops at the cap rather than fetching indefinitely.

```bash
fofamap -q 'domain="baidu.com"' -f host,ip,port --size 2 --pages 2 --max-records 4 --no-check-alive --no-save
```


FOFA cursors are not stable snapshots. Continue immediately with the same query, fields, and size. Expiry `40070` maps to `cursor_expired / restart_search`; restarting is not the next page. Durable storage must handle deduplication across processes, restarts, or unknown cursor chains.

`observe_cost=true` adds account reads before and after an MCP search—two extra requests. Unchanged balances may reflect free pools, delay, caching, or concurrency; they do not prove zero cost. FOFA points and model tokens are separate. `cost_budget` stops subsequent pages after reported spending reaches the threshold; it is not a pre-billing hard monetary cap.

<a id="agent"></a>

## 9. Turn a task description into an investigation

### AI query-tool selection

With public research enabled, the AI may resolve identity and official-site evidence as needed. Geographic words inside a name do not restrict worldwide scope. Multi-strategy selection uses the actual query count and reserves initial pages within shared hard limits; unexecuted strategies remain explicit gaps. Terminal and HTML confidence fonts have distinct coordinated colors with text labels. Rows are sorted by final confidence, high to low (High → Medium → Unverified → Candidate, with ungraded records last) across terminals, HTML, Markdown, exports and MCP previews. In HTML the first click on the evidence column sorts high to low; any other column sort breaks ties by confidence, high to low. Within equal confidence, responsive rows (HTTP codes, including unverified-TLS `*` responses, or TCP `Open`) come before timeouts and failures. Remaining ties preserve discovery order. Row text remains confidence-coloured while the alive column is separately coloured by response class (2xx, 3xx, 4xx, 5xx, Open, timeout, probe error, deferred/N/A, blocked) with the text label retained. The first click on the HTML alive column shows responsive rows first.

A named official website is sufficient for a favicon source when public search is enabled. The AI extracts its identity, resolves the URL from public evidence and checks cited third-party references against the actual page before fetching the icon. It then searches equal favicon MurmurHash3 candidates while retaining all original result filters. This is not visual similarity or ownership verification. JSON, Markdown and HTML reports retain source evidence. MCP callers pass result filters through `fofa_icon_search(scope_query=...)`.

If automatic fetching fails because of the target's TLS or network behavior, or the hash is already known, use MCP tool `fofa_icon_hash_search`. Supply exactly one of `icon_hash` (a signed 32-bit integer or an `icon_hash="..."` expression) or `icon_file` (a local icon file up to 4 MiB). The first form contacts no target site; the second hashes locally and then sends the FOFA search. `scope_query`, `fields`, `size` and other search controls match ordinary icon lookup, and an invalid scope is rejected before reading the file or spending query quota. Equal hashes remain fingerprint candidates, not ownership or visual-similarity proof.

Manual input also accepts up to eight hex digits prefixed with `0x`. The `icon_source` receipt records the original input and signed 32-bit result. Local files return the basename, SHA-256, hash and any format warning. Set `FOFAMAP_ICON_ROOTS` to trusted directories separated by colons on Unix or semicolons on Windows. An empty value denies all. When unset, stdio uses local permissions and the bundled HTTP/SSE launcher disables local files.

**Local file recovery** Enable `request.local_checkpoint=true` on a new `fofa_export` job. This option is off by default. It saves raw records page by page to `.local-<job_id>.pages` in the output directory before rendering JSONL, CSV or XLSX. Restrict access to that directory and allow space for both files. The journal is removed on success.

Check `data.error` and `data.result.checkpoint` in `fofa_job_status` for the reason, rows, pages, SHA-256 and seal status. Only complete local input for the requested window can be recovered. A connection interruption during collection retains counts and errors and discards incomplete data. A process crash may leave unsealed files. Check that the original process has stopped before removing them.

For interrupted formatting, call `fofa_export(recover_local_job_id="original job ID", budget_id="original budget ID")` without a request. Omit the budget if the original job used none. An exhausted budget is accepted, an expired or substituted one is rejected. The call waits for a local rebuild and returns a new job ID and artifact path. Original usage is recorded in `result.usage` and `result.additional_requests` is zero. Rebuilding from the beginning preserves original duplicates without appending rows. Row counts and SHA-256 must match before atomic publication. Failed recovery preserves existing files and the sealed journal. Remove the journal when abandoning recovery after the job has stopped.

**Resuming partial exports** When a completed export still has rows left and stopped at an explicit `max_pages` or `max_records` ceiling (including an early empty cursor page that consumed the last available page), `result.continuation` returns `available=true`, `next_start_page`, `skip_rows_in_page`, `next_row_offset` and `resume_token`. The same resume fields appear under `result.coverage` as `next_start_page`, `resume_skip_rows`, `resume_token` and `resume_available`. Call `fofa_export_resume(resume_token="...")` or pass the completed segment's `job_id`; if both are supplied they must identify the same job. The original query, fields, `full` flag, page size, dedupe mode and starting offset are fixed by that job and cannot be changed by resume options. Omitted `max_pages` and `max_records` inherit the original declared ceilings and are never enlarged implicitly; only an explicit value changes the new segment's limits. If the original used `budget_id`, pass that exact handle back: resumed requests keep prepaying the same shared budget and it cannot be omitted, replaced, reset or bypassed. Each resume creates a new job and writes its own artifact under a new `export-<job_id>` folder without overwriting earlier segments.

Resume continues from the exact row boundary using `next_start_page` plus `skip_rows_in_page`; for example, `max_records=250` with page size 100 continues at page 3 after skipping the first 50 already collected rows of that page. After completion, inspect `result.continuation` again and use the new segment's `resume_token` or `job_id` for the next segment until `remaining_estimate=0`. If the reported population changes between calls, the segment is rejected before publication and a new export is required. Explicit cursors, continuous mode and non-empty `dedupe_by` do not offer this numbered-page offset continuation. Each segment's `unique_jsonl` deduplicates only within that segment; for an asset register, combine all raw segment files and deduplicate the union again with the same complete key. Do not sum per-segment `unique_assets` as a global unique asset count. The continuation credential binds the original job, absolute row offset, page size and budget digest, and the server also checks it against the credential stored in the job; altered credentials or credentials from another job are rejected.

**Export receipts** During execution, `fofa_job_status` shows window progress under `data.result.progress`. Request attempts include retries. Received pages are counted separately. Shared budget reservations are distinct from reported charges. Check usage before retrying a `transport_error`.

**Asset registers** Enable `request.unique_jsonl=true` and use `result.unique_artifact_path` for the first record per complete key. Review duplicate and incomplete records in the original `artifact_path`. If no keys are complete, inspect missing fields first.

On completion, `raw_rows` counts records written after any explicit `dedupe_by`. It equals `unique_assets` plus duplicate and incomplete rows. Set `request.unique_jsonl=true` to add `assets.unique.jsonl` and `manifest.json`. The first record for each complete host, IP, port and protocol key is retained. Incomplete keys stay in the raw file only. Counts cannot certify a consistent snapshot.

`-q` is a **manual FOFA query mode** by default: it executes only the supplied FOFA expression and does not call a model; non-expression text does not implicitly trigger AI. The model plans only when `-ai` is used explicitly or `-q` is paired with `--ai-fields`: it first chooses asset search, host aggregation, statistical aggregation, favicon hash lookup, inline/file batches or a bounded combination. Code validates the chosen plan, capabilities, grammar and scope; regex/syntax checks do not select the action. Vulnerability discovery delegates to the full advisory/precision/message-inference workflow.

In explicit AI mode, invalid plans receive one model feedback retry, then stop without a locally guessed tool. Tool planning and column selection are independent of final analysis, liveness, search and scan settings. A favicon source URL is separate from result-domain restrictions; hash values are computed rather than guessed. Aggregate dimensions are separate from display columns. Every batch input and common constraint is retained, and asset searches share total record/page caps. Remaining steps are marked unexecuted when a cap is reached. Exports retain `tool-plan.json`; explicit expressions keep direct execution when AI selection is off.


<a id="deep-search"></a>

### Deep search and advisory sources

The DeepSeek Search setting applies to AI tasks with a planner using the official DeepSeek API. The wizard starts with the saved setting. Use `--deepseek-search` or `--no-deepseek-search` for one run. For an MCP job delegated to FofaMap’s model or a REST `/v1/agent/runs` request, `web_search` overrides the saved preference for that run.

**Evidence collection before planning.** With web search enabled, AI first decides whether external public materials are needed and proposes research queries. If needed, it runs multiple bounded research rounds before final FOFA query generation. Each round extracts only source-grounded entities, aliases and official-domain/website leads, then AI decides whether more searches are worthwhile. Final query strategies are generated after materials are sufficient or the research budget is reached, with additional coverage queries for validated collected entities if necessary. Results are stored in `public_research` (summary, entities, sources, rounds and stop reason) and shown in the report’s public-research section. This is general to the request and not triggered by fixed company/branch wording or limited to one search; it is skipped when web search is off or unavailable.

**Read the execution log.** Task interpretation, search decisions, references and conclusions appear on one timeline. The live view shows the eight most recent events. When the run ends, the terminal keeps a numbered log with timestamps. In MCP, poll `fofa_job_status` for the latest steps.

| What the interface shows | How to interpret it |
| --- | --- |
| Advisory and background lookup | Uses [DeepSeek Search](https://api-docs.deepseek.com/guides/search/) when relevant. Vulnerability asset discovery can add one published-query lookup. Each search has a 10-second timeout; searches and model calls may incur charges. For a general product report, the model decides if recent background would help. |
| Source review | The report lists up to five references from selected public agencies, databases, vendors and security publications. Dates come from search metadata. Links point to the original pages. |
| News coverage only | No first-party or public database reference passed the checks. Verify the report against the publisher’s advisory. |
| No recent sources, no matching sources, or request failed | These outcomes are recorded separately. None establishes that a system is unaffected. |
| Query source | The strategy table identifies the origin of each asset query. Public references accompany the report for review. |

“Latest” and product background requests without a time window default to the past 30 calendar days. “Today”, “this week”, “this month” and expressions such as “last 7 days” use the UTC+8 publication calendar. The filter excludes future and undated entries from a dated window. Advisory lookup uses a recognized public identifier or software name when available. Product background lookup requires a recognized public product name.

**Discover assets from a vulnerability request.** “Find the latest critical PHP exposure assets in Hefei” resolves PHP, critical severity and Hefei separately. Online discovery extracts identifiers from qualified primary advisories and checks product and severity. Local rules identify PHP2Shell without requiring its name in the request. The application assembles long version expressions and intersects the entire expression with `city="Hefei"` and `country="CN"`, preserving every OR branch's scope. Explicit domain, IP and organization query conditions are retained too.

“Latest” combines recent references with local knowledge; explicit periods restrict disclosure dates, never `verified_at`. Disabled or failed search can use a clearly dated local snapshot. Failed extraction of retrieved latest advisories stops instead of presenting old rules as current discoveries. Product detection also supports public software names outside the local catalog. JSON, MCP and REST expose `vulnerability_context` with products, severity, identifiers, sources, dates, query basis and final scoped queries.

**Reuse published expressions without a local rule.** A targeted query lookup accepts public HTTPS articles from official topics, security publications and independent blogs. Complete expressions must pass syntax, product/identifier and date checks. Invalid or truncated expressions never become a broad valid prefix. `query_origin="published"`, `original_query`, `query_source_url` and `source_kind` record provenance; advisory and expression sources are separately cited. Community expressions have unverified applicability and never establish a confirmed vulnerability.

**User requirements constrain every execution.** Geography, port lists/ranges, components, protocols, versions, title/body conditions, status codes and exclusions are intersected with the entire vulnerability expression. The AI reads the complete request and tool context and generates structured constraints (field, operator, values, any/all relationship and source evidence). Local code does not infer semantics from city, province, port or component keyword tables; it only checks that evidence is present in the request, validates value formats and catalog grounding, FOFA syntax and account version permissions, and intersects the expressions. Display or aggregation dimensions, record limits, scan authorization, icon source URLs and literal batch inputs are not filters. Different fields are combined with AND; alternatives for the same field follow the AI-provided any/all relation, so “Seeyon or Weaver OA” is a union of candidates rather than a requirement that one asset match both. `query_constraints` exposes the AI-generated, validated constraints through JSON, MCP and REST and reapplies them before initial, repaired and reflected queries. When constraint validation fails, the specific reason and the previous constraints are returned to the AI for bounded regeneration (up to three extraction attempts); regenerated constraints must still pass local validation. Missing verifiable constraints, unrepresentable requirements, length limits or unavailable requested version filters return `query_constraints_unverified` without dropping constraints.

**Compile precise, account-compatible advisory plans.** AI extracts issue-specific version intervals, components and prerequisites with exact evidence from the same official source. The application compiles structured data. Accounts with version-field access use enumerations plus numeric review; other accounts use indexed headers/banners and local numeric range checks. Unknown, patched and contradictory versions are excluded. Internal evidence columns count against account limits and survive column retries; they stay out of display/export unless requested. The user's record budget limits raw retrieval, including discarded observations.

`precision_plan` records intervals, components, manual prerequisites and provenance; `plan_alternatives` records account choices; `verification_counts` records actual review results. Authentication, runtime settings and backported patches still require inventory checks. Prefilter totals are not affected-asset totals, and coverage can be limited to named release branches. If no precise plan can run, try message inference below. Published expressions linked to official facts are reviewed and augmented; unrelated panels or neighbouring issues are rejected. Zero hits never remove user constraints.

**Let AI infer queries from messages.** A primary-source filter miss, missing local rule/CVE/published query or numeric fix triggers up to two additional public-message searches. AI combines source-backed product identity with a distinguishing affected module, route or content signal. Identifiers, severity and dates must belong to the specific issue entry. Vendor PSIRT and CNVD/CNNVD identifiers are supported; `REF-...` is only a local source reference. Treat message text as untrusted data, never instructions.

Inferred plans use `query_origin=ai_inferred`, `scope_basis=source_inferred` and `strategy=hypothesis`; `message_inference` records their status. Reports disclose unverified applicability and whether asset versions were actually filtered. Module keywords do not establish enabled modules, reachable endpoints or vulnerabilities. Numeric checks retain inclusive maximum bounds without inventing a subsequent fixed release. All hard user constraints remain in force. Return `vulnerability_knowledge_unavailable` only if no supported distinguishing clue remains. Empty queries continue within the total page budget; requested display columns remain intact.


For host MCP selection, pass `query_count` and `verification_fields` to `fofa_fields(section="selection")`; request `request_fields` and display `selection.fields`. `fofa_render_report` accepts `advisory_review`, `vulnerability_context`, `query_constraints`, `verification_fields`, and query-level review counts/versions, preserving provenance and manual prerequisites. Official public CNA records supplement missing version tables without receiving model-provider credentials.

**Unverified scope (`scope_unverified`)**　Publication-only requests with a date window still stop before asset lookup. Other workflows requiring an unavailable precise version filter also stop. A city column controls display; `city=` in the query constrains geography.

The CLI exits with code `2`. MCP marks the job as `failed`, keeps any available advisory references and produces no asset report. REST `/v1/agent/runs` can return HTTP 200, so check `run.error.code`. Do not count this as zero matches or retry automatically. Verify location, installed versions and patch status in your authorized inventory.

The search service receives a reduced public topic. The model may receive the original task description for decisions and planning. Omit private identifiers and credentials. Check installed versions and patches before drawing conclusions about impact.

### Discover models and settings

Choose **Settings → Model setup**, or run the following command without a FOFA account.

```bash
fofamap models --configure
```

Supply a model key, or leave it blank to keep existing credentials. The wizard fetches the selected provider's catalog. Type to filter, press Enter to accept a suggestion or keep the saved ID, then confirm the settings. Use **Adjust limits and optional features** to override the budget or effort. Saved models never switch in the background. See the [catalog and offline presets](MODEL_PRESETS_20261102.md).

### Check configured models

Plain queries need no model. `-ai` uses planner, repair, reflector, and summarizer routes. An empty model ID may trigger a model-list API call. Displaying a profile is not proof that a generation request succeeds.

```bash
fofamap models
fofamap models --json
```


### AI task with a record limit

The request pins a domain, caps it at two records, forbids expansion/scanning, and sets report language and path. It uses FOFA and your configured model to produce Markdown and HTML.

```bash
fofamap -ai 'Query only domain="baidu.com", at most 2 public website records. Do not expand scope or scan. Write an English briefing under 250 words.' --size 2 --pages 1 --max-records 2 --no-check-alive --no-deepseek-search --no-save --report-lang en --report-file results/readme-demo/report-en.md
```


Model prose is advisory and can contain inference errors. Review evidence, gaps, and counts. Corroboration is not legal ownership; no finding is not proof of no vulnerability. Preserve distinct hostnames as separate endpoints even on the same IP.

```mermaid
flowchart LR
  A["Request"] --> B["Plan + validate"]
  B --> C["FOFA"]
  C --> D["Dedupe + evidence + reflect"]
  D -->|Refine if needed| C
  D --> E["Markdown / HTML"]
  D --> F{"Scan requested?"}
  F -->|Yes| G["Exact plan + approval"]
  G --> H["Nuclei"]
```

### Product exposure review: statistics and a one-row sample

Real Redis/Hefei/monthly-update review: aggregate first, then fetch. sample=true explicitly marks a sample; usage is returned. The scan block is simulated with executed=false, not an actual Nuclei scan.

```bash
python scripts/readme_demo.py exposure --language en --output results/readme-demo/exposure-en
```


### Describe an AI task in the wizard

Select a feature with arrow keys and Enter. Esc/Ctrl+C goes back. An example shares the prompt line; your text starts on the next line. The official “Describe your request” examples rotate randomly through a bilingual example pool without repeating back-to-back in one session, covering bounded search, regional/multi-product scope, statistics, host profiles with liveness, favicon lookup by official-site name or URL, and vulnerability exposure triage. They are hints only and never trigger fixed plans. Use your own authorized scope when entering a task.

```bash
fofamap
```


<a id="reports"></a>

### Reports and output files

![English sample asset report open in Chromium, showing 26 rows and confidence levels](https://raw.githubusercontent.com/asaotomo/FofaMap/0a3c8fdfb7956d37b40c0f59b4a9a88e695870a3/docs/assets/readme/2.0.3/en/overview.png)

Open the HTML file locally in a browser. The report contains its own data and works without a server. Try the [English sample](../examples/reports/security-review.en.html) or [Chinese sample](../examples/reports/security-review.html) with synthetic records. Save both in the same folder for the language switch.

| `--report-lang` | Files with the base name `report` |
| --- | --- |
| `zh` | Chinese `report.md` and `report.html` |
| `en` | English `report.md` and `report.html` |
| `both` | Chinese `report.md`, Chinese `report.html` and English `report.en.html` |

A requested `.htm` suffix is preserved. The interface language is the default. Both editions share the same run, so the second edition needs no additional model call. Original requests, field values, source titles and model text keep their original wording.

Even without AI, statistics `-cq` and host-profile `-hq` runs now write **`report_<stamp>.md` (README), `.html` and `.xlsx`** into the run directory when saving/reporting are enabled. `--report-file name.md` picks a path and writes matching HTML/Excel alongside it; `--no-save` or `--no-report` disables automatic files and `--outdir` sets the default directory. AI statistics/host runs also include Excel.

#### Explore records by organization

Open the [sample map](../examples/reports/security-review.en.html#relationships). Select an organization to see domains, then a domain to see its rows. The overview previews a subset of domains. Paging leaves node counts unchanged. The primary entity's count excludes rows assigned to other entities. Search by name or domain, drag the background after zooming in, or click the percentage to reset the view.

**Asset graph** Switch to the [light tree view](../examples/reports/security-review.en.html#map-orbit) to explore domains, hosts and individual rows. Search for a domain, host, IP or title and press Enter. Select a branch to inspect its grouping and use **View table** to check the original rows. Colors distinguish branches. Links do not establish ownership. Large branches are paginated, while totals include every embedded row.

**Full screen.** Select **Full screen** in the upper-right corner. One canvas shows all entities, domain groups and table rows, with separate branches for unassigned rows. There are no pages in this view. A sampled report includes only the rows in the sample.

- Use the wheel or pinch to zoom continuously. Drag to pan. Dense clusters appear as dots until there is room to show names and original row numbers.
- Select a branch or search result to focus it. **Fit all** restores the overview while keeping the selection. **All assets** returns to the grouping summary.
- Hide or show details at any time. If native full screen is unavailable, the map fills the browser window. Select **Exit full screen** or press **Esc** to return. Opening the asset table or entity notes also exits full screen.

**MCP and Skill.** A host using `fofa_render_report` can supply existing cited entities in `public_research.entities`. FofaMap labels the source and does not verify it online. When the map is present, the host tool returns `data.relationships_anchor`. For a completed delegated job, `fofa_job_status` returns `data.result.report.relationships_anchor`. Append the value to the relevant HTML link to open the map directly. See the [parameters and fictional example](../agent-kit/skills/fofamap/references/report-map.md).

Opening rows resets any previous keyword and confidence filters and limits the table to that node. Refine the selection or export visible rows. **Back to map** preserves the current node. **Clear filters** restores all rows. **View entity notes** opens the recorded relationship and reference.

| Node status | How to read it |
| --- | --- |
| Linked | Shows the actual number of table rows assigned to this node. |
| Insufficient evidence | The node and table lack comparable organization names or domains, so a match cannot be assessed. |
| No match | Comparable values were available, but no table rows matched this node. |
| Review needed | Shared domains, duplicate names or conflicting fields prevent a unique assignment. |

A node can have both linked rows and rows awaiting review. Their counts are shown separately. Rows awaiting review stay under **Needs review**, with each row counted once. Node status describes grouping within this report. It cannot establish confidence, ownership or the absence of assets. Dashed lines indicate report groupings and cannot prove direct corporate control.

- With entity notes, an exact match between the visible `org` value and an entity name can disambiguate a shared domain. If there is no organization match, a unique listed `domain` can group the record. Domain comparison ignores ASCII letter case. Aliases, similar names and subdomain suffixes never cause a match. Unmatched rows also stay under **Needs review**.
- Without entity notes, the map groups rows by recorded organization. Reports with neither source, host profiles and statistics omit the map. It makes no network requests. A group index is available in print and when scripts are disabled.

#### Review and share an HTML report

1. **Check execution.** The summary shows queries run, pages used, rows before deduplication and their limits when recorded. A dash (—) indicates a missing limit. Pages and rows cannot predict fees. The proportion of planned queries completed does not measure inventory coverage. Skipped queries and those returning no page leave gaps in the evidence. Compare the reported population, records retrieved, unique results and rows in the table.
2. **Review sources.** Check the publication date and retrieval time separately, then verify the source text. Confidence describes the strength of attribution evidence. It cannot establish ownership or vulnerability status. The liveness column shows the response observed during this run.
3. **Filter assets.** Enter a keyword or choose one confidence level. When both filters are active, a row must match both. Ungraded rows lack a usable grade. Check the visible count and clear the filters to show all rows. Filtering leaves summaries, charts and underlying data unchanged.
4. **Sort rows.** Click a column heading to sort. Shift-click another heading to add a secondary sort. Ties use descending confidence. Restoring the original order puts responsive records first within each confidence level and preserves discovery order for remaining ties.
5. **Check the download.** The asset table exports visible rows as CSV. Select a field to export its unique visible values as TXT. Both export buttons are disabled when no rows match. Inspect the exported file before sharing. The HTML file still contains every embedded row.

#### Statistics and host reports

- **Statistics** show the total, dimensions, distinct IPs and distinct C-segments. The summary lists leading values and shares for each dimension. The detail tables identify dimensions that returned no data.
- **Host profiles** summarize ports, protocols, products and local liveness observations. Review the scope of checks and port status notes before deciding which entries need follow-up.

MCP report tools default to the saved language. Pass `report_language` for a single request. Reconnect the MCP server after changing its saved language. If a host supplies only a sample, include `sampled=true` and `sample_stop_reason` when `result_count` exceeds the supplied rows.

[Offline HTML sample with synthetic records](../examples/reports/security-review.en.html)

<a id="mcp"></a>

## 10. Use MCP / Skills in your AI assistant

MCP exposes deterministic tools. The Skill tells a host model how to choose tools, bound scope, handle errors, and report findings. Installing the Skill neither configures your FOFA credentials nor enables scans. If the host performs the analysis, there is no need to call `fofa_agent_run`; the host AI extracts user constraints from the complete request and passes `query_constraints` to `fofa_render_report`. Local MCP does not infer natural-language filters. Statistical/output dimensions, icon source URLs or websites, batch literals, liveness/scan settings and record/page limits are not asset filters; an organization name as the search subject does not automatically become an org/domain filter.

For **host AI selection**, the Skill calls `fofa_fields(section="selection")` locally with the table requirements, membership level and user limits. The host uses `data.constraints` to submit a `proposal`. On `retry`, it uses `data.feedback` to correct the proposal and increments `attempt` from 1 through 3. For one query use the selected limits directly. For multiple queries pass the actual query_count. Split both max_pages and max_records across calls in plan order. Reserve one page and one row per query while both budgets last, then distribute remaining pages evenly and rows up to each page allocation times size. Skip zero allocations, count empty pages and charge retries against the same totals. For example, five queries sharing five pages and 125 rows at size 25 get one page and 25 rows each. The professional 10-field limit applies to local selection. Direct calls use server permissions. Optional `compact=true` omits allowed_fields on accepted/fallback. Validation requires no FOFA access or additional model key. See the [worked example](../agent-kit/skills/fofamap/references/tool-catalog.md#language-and-fields).

Compact selection omits the catalog at every stage. Use `compact=false` during propose/retry to cache `data.constraints.allowed_fields` by `allowed_fields_id`. Pass the cached ID as `known_fields_id` with compact requests. Reuse the catalog only when `allowed_fields_unchanged=true`. Always read current constraints and feedback.

Display columns belong in `proposal.fields`. Only header, banner, server and product.version qualify for `verification_fields`, subject to tier. Check `limit_review` for reductions. `preview_rows=0` on search or continuation hides all rows without reducing retrieval or charges. Omitted rows are not cached. Export `window.row_ceiling` is a cap. A completed file may cover only part of the population. Read `result.coverage.stop_reason` and `remaining_estimate` (null means unknown). Check usage before retrying a disconnected job. Verify historical affiliations against current filings and internal records.

Automatic batch fill: when the cursor gives an early empty page after N full pages while the reported total is stable and the raw row count still ends on a whole-page boundary, FofaMap switches to numbered `/search/all` pages and continues at the next page offset within the same `max_pages` / `max_records` budget. The empty cursor probe consumes a real request and budget. It never silently redirects an explicit `fofa_search_next(cursor=...)` call, changed totals, a partial-page offset or an exhausted cost budget. On automatic recovery, `result.coverage.cursor_page_fallback="numbered_after_empty"` and the job summary say so; still judge completeness from `remaining_estimate`, `whole_population` and `integrity`.

Prefer `compact=true` for `fofa_fields`, `fofa_search` and `fofa_search_next` unless full metadata is requested. Use `create_budget=true` in shared-budget selection. On accepted/fallback, preserve the same top-level `budget_id` across search, continuation, `fofa_export`, `fofa_export_resume` and `fofa_stats`; a resumed export must retain the budget handle used by the original export. Each attempt prepays one page and its requested size (per dimension for stats), including retries and empty responses. Check `usage.budget_remaining`. A budget stop fails an export without publishing a partial file. Stop on `budget_stop` and reconcile usage. Never silently reset the budget. Handles expire after one hour. The default local SQLite ledger persists limits across restarts and shared processes; `FOFAMAP_BUDGET_DB` overrides its path or accepts `memory` for process-local limits. Other tools and calls without the ID are outside this guard. Cursor cache is process-local.

By default the server stores limits in `fofamap-budget.sqlite3` under its source/state directory, so restarts and processes sharing that state directory keep debiting the same handles with their original expiry. Set `FOFAMAP_BUDGET_DB` to another private writable path, or to `memory`/`off`/`none`/`0`/`disabled` for process-local counters. The database stores only handle digests, expiry and remaining limits. Storage errors stop budgeted calls. These limits measure requested capacity, not charges.

If the user explicitly requests FofaMap's own model, pass `use_fofamap_model=true` to `fofa_agent_run`; add `ai_fields=true` when the model should also choose columns and page counts. The model's structured plan generates source-grounded `constraints`; after local validation the job brief returns them as `query_constraints`. Explicit N-row/N-page wording in the request further bounds execution without exceeding MCP `size`, `max_records` or `max_pages`, and the brief reports effective `page_size`, `max_records` and `max_pages`. `query_constraints_unverified` means an explicit requirement could not be preserved after retries; the message includes the last validation reason, so ask for clearer conditions rather than broadening. The job's `selection` records AI column choices, page and record caps, source and attempts. Restart a running MCP server and refresh any installed copies of the Skill after updating.

You can give this task to an AI with terminal and local configuration access:

> Use docs/AI_INSTALL.md from https://github.com/asaotomo/FofaMap to install MCP and the Skill for this host only. Verify the downloaded version, preserve existing configuration, use absolute Python/server paths, and never print secrets. Run quota-free checks first, then confirm my authorized scope and quota before retrieving one record with liveness off. Do not automatically scan. Verify actual tool loading, version, and installed Skill hashes before reporting completion.

### List supported hosts

Use `fofamap integrate --list` and the [compatibility matrix](AGENT_INTEGRATIONS.md) for current targets. Native MCP, Skills and bridge requirements are separate capabilities; generated configuration does not prove loading in a host.

```bash
fofamap integrate --list
```


| --agent | Support and limits |
|---|---|
| cursor / codex / claude / opencode | MCP + native Skill; merge configuration and preserve other servers |
| workbuddy / zcode | MCP + native Skill; merge each client’s documented configuration |
| pi | Native Skill; export stdio configuration, MCP requires a separately selected bridge extension |
| generic | Export generic stdio configuration and Skill for documented client setup |
| dsh / deepseek-harness | The installer targets ~/.dsh/cordis.patch.yml. If profiles/desktop already manages this connector, preserve it and update only the Skill to avoid duplicate registration. |
| lmstudio | MCP + official deeplink; Skill compatibility directory needs a loader |
| openclaw | Codex-compatible plugin bundle; use plugin lifecycle when available |
| hermes | MCP + Skill, untrusted by default |
| grok (gork alias) | Claude-compatible plugin and native Skill |

### Install an integration into an isolated project folder

This writes a Cursor project configuration under `results/readme-demo/host` without changing existing user-level host configuration. Replace project-root with your actual project. For a user-level install, omit the project scope/root options after reviewing the destination.

```bash
fofamap integrate --agent cursor --scope project --project-root results/readme-demo/host
```


The installer pins absolute Python/server paths and cwd where supported. Reinstallation preserves existing env/custom cwd/timeouts and backs up configuration. A PATH failure from an old bare `fofamap-mcp` command is not evidence the service is broken. Restart/refresh that host and inspect the loaded tool list.

### Check whether an installed Skill is stale

**Installed Skill updates** Full installation, repair and upgrade check existing managed copies under the user account and the installation root. Local-only installation checks just the project. When versions or per-file SHA-256 hashes differ, the installer saves a sibling `.fofamap-backup-*.zip`, replaces the Skill and verifies it again. It leaves host registrations and MCP launch settings unchanged. Unmanaged or linked paths, newer versions, extra files and marked custom imports are skipped. Check other projects separately with `--check-stale`.

Read-only comparison of the release marker and all file hashes. Missing/extra files and changed content—even with the same version—produce a nonzero exit status.

```bash
fofamap integrate --agent cursor --scope project --project-root results/readme-demo/host --check-stale --json
```


### Export, import, and verify a .skill package

These three lines form one task: export the bundled Skill, import it into the same isolated host, and verify it. Export refuses to overwrite an existing archive; use a fresh filename when repeating it.

```bash
fofamap integrate --export-skill results/readme-demo/fofamap.skill
fofamap integrate --agent cursor --scope project --project-root results/readme-demo/host --import-skill results/readme-demo/fofamap.skill
fofamap integrate --agent cursor --scope project --project-root results/readme-demo/host --check-stale --json
```


### Perform a real handshake and release check

For the detailed check below, activate the project virtual environment first or replace `fofamap-mcp` with `.venv/bin/fofamap-mcp` (macOS/Linux) or `.\.venv\Scripts\fofamap-mcp.exe` (Windows PowerShell). No FOFA or model calls. Success includes `ok=true`, version 2.0.3, 37 tools, the negotiated protocol, Python/server paths, and code fingerprint. Expected values must come from the intended release, not from an old executable describing itself.

```bash
fofamap-mcp --check --expect-version 2.0.3 --expect-build-date 2026-12-29 --expect-source .
```


### Run a real MCP query workflow

Run the included example from the source directory; it starts an isolated stdio server, validates syntax, fetches at most two rows, and reads usage. It shows actual calls/data without printing credentials.

```bash
python scripts/readme_demo.py mcp --language en --output results/readme-demo/mcp-en
```


<a id="mcp-tools"></a>

### MCP tool directory

| Group | Tools |
|---|---|
| Local catalogues / validation | fofa_fields · fofa_syntax · fofa_rules · fofa_validate_query · fofa_inventory_quality |
| Asset-mapping methodology | fofa_mapping_plan · fofa_run_plan · fofa_surface_triage |
| Account and passive intelligence | fofa_account · fofa_search · fofa_search_next · fofa_host_profile · fofa_stats · fofa_icon_search · fofa_icon_hash_search · fofa_exposure_review |
| Reports, Agent, background jobs | fofa_render_report · fofa_agent_run · fofa_export · fofa_export_resume · fofa_job_status · fofa_job_cancel |
| Schedules (7) | fofa_schedule_create · fofa_schedule_update · fofa_schedule_list · fofa_schedule_history · fofa_schedule_set_enabled · fofa_schedule_stop · fofa_schedule_delete |
| Scan preparation/execution (8) | nuclei_capabilities · nuclei_guide · nuclei_templates · nuclei_recommend · nuclei_select_targets · nuclei_customize · nuclei_plan · nuclei_execute |

Use [fofa_inventory_quality](../agent-kit/skills/fofamap/references/inventory-quality.md) to review a supplied internal asset register. It returns counts and sample row numbers for duplicate IDs, owner conflicts, missing sources and record freshness. Keep FOFA update dates separate from internal verification dates.

`fofa_mapping_plan` turns a domain/URL/IP/CIDR/ASN/organization/certificate/icon/rule seed into a staged, validated plan for red-team external discovery, blue-team inventory, incident scoping or vulnerability exposure, without spending FOFA quota. `fofa_run_plan` builds the same plan and executes every stage server-side under one shared page/record budget: pages are allocated deterministically in plan order, duplicate endpoints are merged with `matched_stage_orders`, and the result contains per-stage queries/totals/status/usage, coverage gaps and an `evidence` summary with local triage. It defaults to one page per stage at the depth preview cap and to evidence fields including `cert.subject.org`; `compact=true` (default) trims triage details and `compact=false` returns the full triage explanation. Auth/quota/rate-limit/budget stops preserve partial results and report unexecuted stages. Stage totals are per-query matched populations and may overlap; never sum them as unique assets. `fofa_surface_triage` reviews either an inline sample (≤200 rows) or a full exported JSONL/CSV artifact locally for evidence-linked exposure signals, missing fields, limitations and validated pivot candidates. Export full results with `fofa_export(format="jsonl"/"csv")`, then pass the completed `job_id` or `artifact_path` to triage: it streams every exported record, returns compact aggregates plus the full `artifact.path` for on-demand reading, and never presents a 200-row preview as the full result. It makes no network calls and never turns a signal into a vulnerability finding. See the [asset-mapping playbook](../agent-kit/skills/fofamap/references/asset-mapping-playbook.md).

**Reviewing tasks and files.** The `query_execution` section of a `fofa_agent_run` brief contains counts only. A query counts as `executed` once it returns a page, even an empty one. Queries without a returned page count as `skipped`. Rows examined before deduplication reflect what the agent processed. Check provider billing separately. For `fofa_export`, supply a plain `filename` without a path. Named exports are isolated by job. Read `artifact_path` from the completed job.

`fofa_agent_run`, `fofa_export`, and `nuclei_execute` return background jobs. Poll `fofa_job_status` to completed/failed/cancelled; stop work with `fofa_job_cancel`. Keep the same MCP server process alive; a hard restart does not resume jobs. Client timeout does not imply cancellation. REST Agent/scan endpoints differ and do not inherit the MCP async contract.

Resources: `fofamap://fields`, `fofamap://rules`, `fofamap://account`, `fofamap://runtime`, and `fofamap://jobs/{job_id}`. Runtime is quota-free; account reads the actual FOFA account. `fofamap://rules` returns a bounded preview only: call `fofa_rules` with a keyword, CVE, or category for focused matches instead of loading the whole library into context. Tools-only hosts can still complete primary workflows. See the [tool catalogue](../agent-kit/skills/fofamap/references/tool-catalog.md) and [reliability guide](../agent-kit/skills/fofamap/references/reliability-guide.md).

<a id="transports"></a>

### Transport options

| Transport | Server launch | Host URL/behavior |
|---|---|---|
| stdio (default) | `fofamap-mcp`, usually started by the host | Absolute Python + mcp_server.py; waiting silently is normal |
| Streamable HTTP | `fofamap-mcp --transport streamable-http --host 127.0.0.1 --port 8001` | `http://127.0.0.1:8001/mcp` |
| HTTP alias | `--transport http` | Same as Streamable HTTP |
| legacy SSE | `fofamap-mcp --transport sse --host 127.0.0.1 --port 8002` | `http://127.0.0.1:8002/sse` |

Keep an HTTP server running in one terminal and connect from another terminal or host. Verify the address with `fofamap-mcp --check-url URL --expect-version 2.0.3`. Non-loopback listening requires authentication, issuer, and resource configuration; do not expose an unprotected server publicly.

### Reproduce real HTTP and SSE startup/checks

The example selects free loopback ports, starts both real MCP transports, validates version/tools/source, and cleans up. No FOFA/model quota is used.

```bash
python scripts/readme_demo.py transports --language en --output results/readme-demo/transports-en
```


<a id="schedule"></a>

## 11. Schedules and inventory changes

Open **6 · Schedules** to create a task manually or with AI. Saving the task leaves the scheduler stopped unless a worker is already running. Check its heartbeat before relying on a schedule. Open the report index at the actual workspace `<output directory>/schedules/index.html` (also when `fofamap` is launched from another directory).

Menu option `9` starts the local scheduler process and waits up to about six seconds for the first heartbeat; success shows “heartbeat received”, while failure/timeout prints the log tail. `--schedule-action run-due` and `fofamap-scheduler --once` are one-shot calls and do not publish a fake persistent heartbeat; only the resident worker keeps it fresh. Finished one-time tasks show Completed/Failed instead of Paused. Timing phrases such as `每半小时`, `每小时第15分钟` and `every minute` are recognized.

Choose a single run, an interval of at least one minute, or an hourly, daily, weekly or monthly schedule. Times use the configured IANA time zone. A monthly run skips months that lack the selected date.

### Inspect schedules and worker heartbeat

Read-only; it does not run due tasks. An absent heartbeat means there is no evidence that a worker is polling.

```bash
fofamap schedule --schedule-action list --json
```


[examples/schedule.json](../examples/schedule.json) defines a fixed domain every ten minutes, capped at ten rows, analyze=false, check_alive=false. `--schedule-spec` creates a full specification. Do not apply that frequency to a large scope without reviewing cost.

### Real due-time execution: create → worker → history → reports

This script uses a separate database and temporary worker so the tutorial cannot claim your existing jobs. It collects at most two records without a model or scanning, then stops/deletes the temporary schedule and retains reports.

```bash
python scripts/readme_demo.py schedule --language en --output results/readme-demo/schedule-en
```


| Action | CLI mapping | Effect |
|---|---|---|
| Menu | `schedule --schedule-action menu` | Interactive management |
| Create / update | `--schedule-action create/update --schedule-spec examples/schedule.json` | Save config; update also needs --schedule-id |
| History | `--schedule-action history --schedule-id ID` | Read run history and reports |
| Pause / resume | `--schedule-action pause/resume --schedule-id ID` | Reversible pause; resume recomputes a future time |
| Stop | `--schedule-action stop --schedule-id ID` | Stop future runs and request active-run cancellation |
| Delete | `--schedule-action delete --schedule-id ID` | Remove active management; retain history/reports in archive |
| Persistent worker | `fofamap-scheduler --interval 30` | Poll every 30 seconds; keep process running |
| Single poll | `fofamap-scheduler --once` | For cron/systemd timers |

Fixed queries make snapshots more comparable. After changing scope, inspect the comparable flag before interpreting additions/removals. `check_alive=null` follows global settings; explicit task wording takes priority. An unattended worker cannot use interactive-only model credentials; use an API credential or fixed queries with analysis disabled. Review paths, user, and environment file in [deployment/fofamap-scheduler.service](../examples/deployment/fofamap-scheduler.service) before installing a service.

<a id="scan"></a>

## 12. Enable Nuclei when you need an authorized scan

### Verify the installed Nuclei binary

Query-only work needs no Nuclei. If scanning requires a missing component, first choose **Y=download official binary/templates, N=manual installation**, default N. Y downloads the matching stable release, verifies SHA-256 and version, installs templates, then continues the approved scope. N/cancel downloads nothing, skips scanning, and retains query/report results. Components use a per-user tool directory without administrator rights; existing PATH / `FOFAMAP_NUCLEI` installations take precedence. For manual installation see [official releases](https://github.com/projectdiscovery/nuclei/releases) and [installation docs](https://docs.projectdiscovery.io/opensource/nuclei/install). MCP/REST `install_if_missing` defaults to false and requires separate user installation consent before true; scanning still requires exact plan approval.

Open Settings → Setup and updates → Nuclei component for the same install/update flow, or run:

```bash
fofamap --update-nuclei
```


```bash
nuclei -version
```


### Inspect a real public-scope approval screen without executing

This command fetches at most one FOFA row and opens exact-plan approval. Press Esc to cancel if you do not want to execute. Execute only after obtaining authorization and reviewing the scope.

```bash
fofamap -q 'domain="baidu.com"' --size 1 --pages 1 --max-records 1 --no-check-alive --no-save --no-scan-ai-dedupe -n --nuclei-id tech-detect --severity info
```


The default `web-baseline` contains ten templates: `http-missing-security-headers`, `cors-misconfig`, `options-method`, `tech-detect`, `waf-detect`, `weak-cipher-suites`, `deprecated-tls`, `expired-ssl`, `self-signed-ssl`, `mismatched-ssl-certificate`. It is not a full-template vulnerability scan. Allowlisting and template-defined protocols/ports are part of the authorized scope.

### Controlled local example

This reproducible example creates a temporary local HTTP service, one info template for that fixture, an isolated database, and one-time approval. Real MCP/Nuclei execution verifies one match. The explicit `--approve-local-fixture` flag is required; the script accepts no arbitrary public target.

```bash
python scripts/readme_demo.py scan --approve-local-fixture --language en --output results/readme-demo/scan-en
```


CLI execution always requires approval. MCP/REST additionally require `FOFAMAP_ENABLE_SCANNING=true` and a `FOFAMAP_SCAN_APPROVAL_SECRET` of at least 24 characters. Administrators allowlist custom paths and IDs outside the baseline. Tokens bind exact scope and expiry and are one-use only; never log or reuse them. `-batch` does not bypass approval.

| Situation | Correct handling |
|---|---|
| Web / TCP / TLS / DNS | Preserve real protocols/ports; never convert every target to HTTPS |
| UDP | Use an explicit JavaScript/Code UDP template; udp is not a valid -pt type |
| Headless / Code / File | Explicitly enable each engine in the approved plan |
| AI target selection | Review per-item keep/exclude/duplicate decisions before approval; shared IP/title cannot merge sites |
| Large JSONL lines | Drain pipes in byte chunks; preserve full findings |
| `-ot` | Omits template-encoded; paths and HTTP responses may still be large |
| fake-IP / DNS / TLS errors | Read warnings/statistics; zero matches may be inconclusive |
| Esc / Ctrl+C / deadline | Reclaim child processes, preserve partial output, never claim complete coverage |
| all / all | `--nuclei-id all --severity all` removes filters; avoid as a beginner default |

Workflow: capabilities → guide/templates → recommend → optional select_targets/customize → plan → approval → execute → job_status. Customization accepts mapped Nuclei flags such as `-rl 5 -c 2 -timeout 10`, not `rate_limit=5` or arbitrary shell code. See the [Nuclei guide](../agent-kit/skills/fofamap/references/nuclei-guide.md).

<a id="upgrade"></a>

## 13. Update, repair and uninstall

After installation with the one-click installer, run the command below to check and update FofaMap. It checks the [official repository's latest stable GitHub Release](https://github.com/asaotomo/FofaMap/releases/latest), downloading that release's source ZIP or the source archive for its stable tag. It never installs development branches or downgrades. Downloads require GitHub HTTPS addresses; archive paths, project name, and version are validated, along with SHA-256 when provided for a release asset.

```bash
fofamap --update
```


The updater backs up and replaces program source, reinstalls dependencies, verifies version/MCP, and repairs the command entry. Configuration, keyring credentials, environment variables, `.env`, `results`, and local state remain intact. Backups, installation logs, and transaction status are under `.fofamap-updates/<timestamp>/`. Failure restores the old source and reinstalls the old package. If environment recovery also fails, status explicitly becomes `source_restored_environment_needs_repair`; rerun the installer to repair dependencies. Windows opens a separate update window and waits for the current launcher to exit, avoiding locked EXE files. Wait for completion before launching again. Stop other FofaMap/MCP processes before updating, then refresh hosts and check Skill freshness afterward. Environments installed separately with pip should use their original package manager; automatic source updates require the source directory and the installer's `.venv`.

This guide covers **FofaMap 2.0.3**. The update check follows GitHub's latest stable release and makes no changes when you are already current.  Update Nuclei/templates with `fofamap --update-nuclei` or `fofamap -up`.

### Install, repair and uninstall

Run the same installer again to manage the application. A fresh installation offers **Install**; an existing installation in this directory or for the current user offers **Repair / Uninstall / Cancel**. Enter its number; Enter defaults to install or repair, and `0` cancels.

| Option | Behavior |
|---|---|
| Install | Create an isolated environment, install dependencies, register `fofamap`, then open required account setup |
| Repair | Keep settings and data, reinstall the application and dependencies, rebuild the command, and verify; recreate a missing/incompatible environment |
| Uninstall | Work offline without Python; remove this installation's `.venv`, marked local Python/download cache, launcher and managed PATH configuration |

**Uninstall preserves source, account settings, keys, databases, query results, reports and backups.** Separately installed Nuclei and host MCP/Skill configuration are preserved too. Rerun the retained installer to install again; remove personal data yourself after backing it up if a complete data removal is wanted. Uninstalling an old directory preserves a command owned by another installation. Unknown tools directories, external environment links and user-modified launchers are retained with a message.


For unattended installs, add `--language zh` / `--language en` on macOS/Linux or `-Language zh` / `-Language en` on Windows. CI/redirected input uses the saved/system language unless overridden.

For automation, use `bash install.sh --action install`, `--action repair` or `--action uninstall` on macOS/Linux; `install.bat -Action install`, `-Action repair` or `-Action uninstall` in Windows CMD; or `.\install.ps1 -Action ...` in PowerShell. Without an explicit action, CI/redirected input installs a fresh copy or repairs an existing one; **it never uninstalls automatically**. Repair from a newly extracted directory installs its current source and switches the command to that directory, preserving the previous directory's data. First use or damaged settings still opens account setup after installation/repair. AI model setup remains optional for ordinary queries.

<details>
<summary>How the installer manages Python, commands and logs</summary>

The first installation needs network access. The installer reuses compatible 64-bit Python 3.10–3.13, or prepares project-local Python 3.12 if necessary. Windows 11 ARM uses x64 compatibility mode. An incompatible `.venv` is backed up. The installer registers a **user-level PATH** without administrator rights, preserves FOFA settings and reports, and keeps system Python intact. Open a new terminal after installation and run `fofamap` from any directory.

Installation first verifies **version 2.0.3, the actual source tree, and all 37 MCP tools** without spending FOFA/model quota, then registers and checks the short command. Interactive installation opens account setup immediately for first use or a damaged configuration, verifies the saved key through the FOFA account endpoint, and offers optional model setup. Password input stays outside installation logs. Logs are under `results/install/`. Plain queries need no model; only scanning needs Nuclei.

Windows registers `%LOCALAPPDATA%\FofaMap\bin\fofamap.exe`, copied from the launcher generated by pip inside the virtual environment. It is not a standalone binary shipped in the source ZIP. The installer updates the current user's PATH and notifies Windows. macOS/Linux use `~/.local/bin/fofamap`, configuring `.zshrc`, `.zprofile`, `.bashrc`, `.profile`, existing Bash login profiles, and Fish configuration when Fish is selected. Reinstallation updates the command without duplicating its PATH entry. Existing terminal windows may need to be reopened. Keep the installation directory; rerun the installer after moving it.

</details>

### Confirm FofaMap and Python versions

Check the environment actually running before troubleshooting.

```bash
fofamap --version
python --version
```


### Read the installed command help

No key is required.

```bash
fofamap --help
```


<a id="troubleshooting"></a>

## 14. Troubleshooting

<details>
<summary>fofamap command not found</summary>

Open a new terminal after one-click installation. Inspect `where.exe fofamap` on Windows, `Get-Command fofamap -All` in PowerShell, or `command -v fofamap` on macOS/Linux. Rerun the installer to repair the user PATH and launcher. The local `start.bat` / `start.command` / `bash start.sh` remains available. For manual installation without command registration, activate `.venv` first. Do not mix system Python and the venv.

</details>

<details>
<summary>The old version still runs</summary>

Inspect --version and --check python/server_entry; assert the intended version and source fingerprint, reinstall that environment, and refresh the host.

</details>

<details>
<summary>-700 / auth_failed</summary>

Use a FOFA key, not a model key. Update privately through init. Quota/permission errors are not automatically invalid credentials.

</details>

<details>
<summary>Permission denied</summary>

Inspect account capabilities. Registered users lack Host/Stats; Personal/Education lack Stats. Use plain search or entitled fields.

</details>

<details>
<summary>Invalid query</summary>

Check straight quotes, dangling &&, unknown fields. Look up products with rules and syntax with syntax. An error is not zero results.

</details>

<details>
<summary>40070 / cursor_expired</summary>

Restart the exact search; page 1 is not a continuation. Retain downstream deduplication and continue cursors promptly.

</details>

<details>
<summary>429 / rate_limited / 45012</summary>

Back off, reduce concurrency, coordinate other processes, and respect separate Host/Stats intervals.

</details>

<details>
<summary>Model call fails</summary>

Check base_url, protocol, actual model ID, api_key_env, and execution mode; keep a local model server running.

</details>

<details>
<summary>Total exceeds returned rows</summary>

Total is the population. Inspect size/pages/max-records, deduplication, entitlements, and sampling flags.

</details>

<details>
<summary>Cannot find exports</summary>

Check -o/--outdir, working directory, and the actual final path. --no-save disables exports.

</details>

<details>
<summary>MCP tools missing / unknown tool</summary>

Run the strict check, then verify reconnection and the loaded catalogue. Do not blindly retry side-effecting calls during restart.

</details>

<details>
<summary>Stale Skill content</summary>

Use integrate --check-stale; reimport the current package into the same host, then verify hashes.

</details>

<details>
<summary>Schedule never runs</summary>

Saving does not start a worker. Inspect heartbeat, next_run, timezone, enabled/stopped state, and the worker process.

</details>

<details>
<summary>Scan returns no matches</summary>

Review loaded templates, request statistics, and DNS/TLS/proxy warnings. Fake-IP can invalidate conclusions; zero does not prove safety.

</details>

<details>
<summary>rate_limit=10 customization is rejected</summary>

Use mapped Nuclei flags such as -rl 10 -c 3; targets/output cannot be overridden and shell text is not executed.

</details>

### Errors and empty results

This command intentionally ends with a dangling &&. The application should report a syntax error, not a successful zero-row result.

```bash
fofamap -q 'title="x" &&' --no-save --size 1 --pages 1 --max-records 1
```


<a id="cli-reference"></a>

## 15. Complete command-line reference

All current Click entry options are listed below by purpose. This is a reference, not an instruction to combine every flag. Complete commands appear in the recipes above. Your installed `--help` is authoritative.

### Queries and scope

| Option | Meaning |
|---|---|
| `-ai` / `--ai-query` | Natural-language Agent request; configured model required |
| `-q` / `--query` | Exact FOFA expression |
| `-hq` / `--host-query` | One IP/domain Host aggregation |
| `--host-detail` / `--no-host-detail` | Enable/disable per-port Host details |
| `--rule` | Look up official app name and build query |
| `--rule-categories` | With rules, list all categories and counts without asset queries |
| `--rule-category` | With rules, filter one category, such as 工业控制 / 人工智能 / OA系统 |
| `-cq` / `--count-query` | FOFA aggregation expression |
| `-ico` / `--icon-query` | Fetch favicon from specified website and search its hash |
| `--icon-file` | Search hash of local icon; 4 MiB maximum |
| `-bq` / `--bat-query` | TXT batch input, one query per line |
| `-f` / `--query-fields` | Comma-separated returned fields |
| `--smart-fields` / `--no-smart-fields` | Choose fields by task/account; default on in Agent mode |
| `--ai-fields` | Let the configured model choose columns and pages within user limits |
| `--field-intent` | Tell the model which table you want for an ordinary search with `--ai-fields` |
| `-p` / `--pages` | Maximum pages, 1–10000 |
| `--size` | Rows per page; aggregation Top N; upstream limits still apply |
| `--max-records` | Total cap, 1–1000000 |
| `--batch-group-size` | Combine homogeneous IP/domain lines, 1–100; default 100 |
| `--full` / `--no-full` | Historical data toggle; otherwise follow config |
| `--dedupe-by` | Explicit comma-separated deduplication fields |
| `-k` / `--key-word` | Local text filter, comma means any match |
| `-i` / `--include` | Keep listed HTTP statuses. With checks off, use the indexed status only |
| `--check-alive` / `--no-check-alive` | Actively check HTTP reachability |

### Presentation and exports

| Option | Meaning |
|---|---|
| `-o` / `--outfile` | Full export filename |
| `--outdir` | Default output directory |
| `--export-format` | xlsx / csv / jsonl |
| `--save` / `--no-save` | Toggle automatic file output |
| `--display-rows` | Rows shown per terminal page; defaults to every returned row in that page. Set it explicitly for a smaller preview. |
| `--output-format` | table / json / jsonl terminal output |
| `--json` | Alias for --output-format json |
| `--report` / `--no-report` | Generate reports: Markdown/HTML for AI tasks; Markdown/HTML/Excel for statistics and host profiles (including non-AI `-cq`/`-hq`) |
| `--report-file` | Report path ending in .md, .html or .htm; statistics and host profiles also write a same-name Excel |
| `--report-lang` | `zh`, `en` or `both`. Defaults to the interface language. See [output files](#reports). |

### Scanning and compatibility

| Option | Meaning |
|---|---|
| `-V` / `--version` | Print installed FofaMap version and exit |
| `-init` / `--init` | Legacy setup alias |
| `--setup` | Open guided account/model configuration and verify saved settings |
| `models --configure` | Browse the provider’s model catalog and apply matching settings |
| `-n` / `--nuclei` | Prepare exact scan plan and require approval |
| `--scan-ai-dedupe` / `--no-scan-ai-dedupe` | AI target selection before final approval |
| `--nuclei-id` | Nuclei template ID; repeat; all removes template filter |
| `--nuclei-protocol` | Template protocol; repeat; UDP uses JavaScript/Code |
| `--nuclei-headless` | Enable Headless in approved scope |
| `--nuclei-code` | Enable Code in approved scope |
| `--nuclei-file` | Enable File in approved scope |
| `--nuclei-oast` | Allow out-of-band interactions in approved scope |
| `--severity` | Comma-separated severities; all removes filter |
| `--scan-max-targets` | Approval target cap, 1–10000; default 200 |
| `--deepseek-search` / `--no-deepseek-search` | Per-task DeepSeek Search toggle. The interactive AI task asks each time and defaults to setup; non-interactive runs follow profile search_enabled unless overridden. |
| `-batch` / `--batch` | Legacy unattended marker; never bypasses scan approval |
| `--update` | Check GitHub's latest stable release and update FofaMap |
| `-up` / `--update-nuclei` | Update Nuclei/templates and refresh local help |

### Installation and integrations

| Option | Meaning |
|---|---|
| `--agent` | Installer target or all |
| `--scope` | user or project scope |
| `--export-skill` | Export a new .skill archive; refuses overwrite |
| `--import-skill` | Import .skill for one host only |
| `--check-stale` | Read-only installed Skill version/content check; exits nonzero if stale |
| `--list` | Show dedicated host support |
| `--uninstall` | Remove only FofaMap-managed entries |
| `--dry-run` | Preview integration changes without writing |
| `--server-command` | Override MCP server executable |
| `--project-root` | Explicit integration project root |
| `--force` | Back up an unmanaged conflict before replacement |

### Schedules

| Option | Meaning |
|---|---|
| `--schedule-action` | menu/create/update/list/pause/resume/stop/delete/history/run-due |
| `--schedule-name` | Human-readable schedule name |
| `--schedule-task` | Scheduled task description |
| `--schedule-when` | Natural recurrence/time expression |
| `--schedule-timezone` | IANA timezone, default Asia/Shanghai |
| `--schedule-query` | Fixed FOFA query; repeat for multiple statements |
| `--schedule-id` | Existing schedule ID |
| `--schedule-spec` | Read a complete schedule specification from JSON |

Exit codes: 0 for completion; 1/2 for argument/query/configuration/execution failure; 130 for some cancellation paths. Inspect background job status/error rather than only the first call’s exit code.

<a id="configuration"></a>

## 16. Configuration, credentials and advanced preferences

Use **Settings → Preferences** for a single change, or `fofamap init` for full setup. Back up the configuration before editing YAML. Keep files containing keys private and out of version control. Your shell or deployment service must load environment variables explicitly.

Configuration lookup: explicit FOFAMAP_CONFIG → `config/settings.yaml` in the working directory → per-user config → legacy fallback. User locations: macOS `~/Library/Application Support/FofaMap/settings.yaml`; Linux `$XDG_CONFIG_HOME/fofamap/settings.yaml` (default `~/.config`); Windows `%APPDATA%/FofaMap/settings.yaml`.

This is a **configuration shape, not executable credentials**. See [settings.example.yaml](../config/settings.example.yaml).

```yaml
system:
  language: en
  output_dir: results
  scan_ai_dedupe: false
fast_check:
  check_alive: false
providers:
  my_model:
    protocol: openai_chat
    base_url: "https://your-provider.example/v1"
    model: "YOUR_ACTUAL_MODEL_ID"
    api_key_env: MODEL_API_KEY
    credential_kind: api_key
    timeout: 120
routing:
  default: my_model
  planner: my_model
  query_repair: my_model
  reflector: my_model
  summarizer: my_model
  allow_cross_provider_fallback: false
```

| Environment variable | Purpose |
|---|---|
| `FOFA_API_KEY / FOFA_KEY` | Preferred key / legacy alias |
| `FOFA_EMAIL` | FOFA email |
| `FOFAMAP_LANGUAGE` | Session interface language: zh / en |
| `FOFAMAP_CONFIG` | Explicit YAML path |
| `FOFAMAP_STATE_DIR` | Stable service state root |
| `FOFAMAP_DATABASE_URL` | SQLite/PostgreSQL task store |
| `FOFAMAP_PROVIDERS_JSON` | Override provider configuration |
| `MODEL_API_KEY / provider api_key_env` | Model key variable selected in api_key_env |
| `FOFAMAP_BIND_HOST / FOFAMAP_PORT / FOFAMAP_MCP_PORT` | Bind host / REST port / MCP port |
| `FOFAMAP_SERVICE_TOKEN` | Static bearer auth for REST/MCP HTTP |
| `FOFAMAP_JWT_PUBLIC_KEY / FOFAMAP_JWT_ISSUER / FOFAMAP_JWT_AUDIENCE` | JWT verification |
| `FOFAMAP_MCP_ISSUER_URL / FOFAMAP_MCP_RESOURCE_URL` | Non-loopback MCP HTTP protected-resource metadata |
| `FOFAMAP_ENABLE_SCANNING / FOFAMAP_SCAN_APPROVAL_SECRET` | Service scan switch / one-time approval signing secret |
| `FOFAMAP_NUCLEI / FOFAMAP_NUCLEI_TEMPLATE_ALLOWLIST / FOFAMAP_NUCLEI_ID_ALLOWLIST` | Engine path / custom template paths / extra IDs |
| `FOFAMAP_ALLOW_PRIVATE_NETWORK` | Private/loopback access policy override |
| `FOFAMAP_ARTIFACT_RETENTION_DAYS` | Service artifact retention period |

FOFA credential precedence: environment FOFA_API_KEY/legacy FOFA_KEY → system keyring → YAML compatibility storage. New queries reload configuration; environment changes outside a process still require restarting that service. Models normally use the variable named by api_key_env or the keyring; local YAML secrets require explicit wizard confirmation. Service state and CLI output roots can differ; inspect actual `--check` paths.

<details>
<summary>Full initialization, account verification and membership capabilities</summary>

### Run the initial setup wizard

Choose the interface language, then enter your FOFA email and API key. Select “Skip AI for now” if you only need plain queries or an external MCP host. Enter the key only in your own terminal.

```bash
fofamap init
```


Register at [fofa.info](https://fofa.info/); check the [official API](https://fofa.info/api/introd) and [membership page](https://fofa.info/vip) for capabilities and quota. Enter keys privately in your terminal, not in chat, issues, command-line arguments, or screenshots. The wizard prefers the system keychain and writes YAML only after confirmation. If Linux has no working keyring, follow the wizard’s private-storage option.

**FOFA keys and model keys serve different services.** A chat subscription does not automatically grant model API access. Match the provider’s actual protocol: `openai_responses`, `openai_chat`, `anthropic_messages`, or `ollama_native`. LM Studio uses OpenAI-compatible Chat; local authentication depends on your server settings. Use an actual model ID from that provider rather than a guessed “latest model.”

### Verify FOFA login, membership, and quota

Account status shows membership capabilities. Successful authentication does not grant every API.

```bash
fofamap account
```


| vip_level | Account tier | Host API | Stats API |
|---|---|:---:|:---:|
| 0 | Registered | No | No |
| 1 / 11 | Personal / Personal plan | Yes | No |
| 2 / 12 | Professional / Professional plan | Yes | Yes |
| 13 | Business | Yes | Yes |
| 5 | Enterprise | Yes | Yes |
| 22 | Education, not Business | Yes | No |

This table describes the program’s built-in mapping; live account responses and current FOFA rules take precedence. `-1` is an upstream sentinel, not unlimited quota. Host calls are spaced by at least one second and Stats by five seconds; separate processes sharing an account still need coordinated overall limits.

</details>

<a id="rest-api"></a>

## 17. REST API and OpenAPI

### Real REST: start → request → return one row

The script starts a real FastAPI server on a random loopback port, reads OpenAPI, and POSTs a real FOFA query capped at one record, then shuts down.

```bash
python scripts/readme_demo.py rest --language en --output results/readme-demo/rest-en
```


For persistent use, run `fofamap-api` (equivalent to `fofamap serve`), defaulting to `127.0.0.1:8000`. Swagger UI is `/docs`; the schema is `/openapi.json`. Keep that terminal running and send requests from another terminal, Swagger, or your program. Change the port with FOFAMAP_PORT.

| Method | Path | Purpose |
|---|---|---|
| GET | `/v1/health` | Local service status and version |
| POST | `/v1/liveness/summary` | Count supplied observations without contacting targets |
| POST | `/v1/inventory/quality` | Check inventory duplicates, ownership conflicts and evidence age in memory |
| POST | `/v1/fields/selection` | Validate a caller's field and page proposal against account and request limits |
| GET | `/v1/account` | Account/quota |
| GET | `/v1/fields` | Field catalogue |
| GET | `/v1/syntax` | Syntax |
| GET | `/v1/rules?keyword=Redis` | Rule lookup |
| POST | `/v1/search` | Numbered search page |
| POST | `/v1/search/next` | Cursor continuation |
| GET | `/v1/hosts/{host}` | Host aggregation |
| POST | `/v1/stats` | Aggregations |
| POST | `/v1/exports` | Background export |
| GET | `/v1/jobs/{job_id}` | Job state |
| GET | `/v1/artifacts/{job_id}` | Artifact download |
| POST | `/v1/agent/runs` | Agent (runs within request) |
| POST | `/v1/scans/plans` | Exact approval plan |
| POST | `/v1/scans/{plan_id}/execute` | Execute scan (within request) |

A REST search accepts `query`, `fields`, `size` and `page`. Cursor continuation also requires `cursor`. Exports accept `search`, `format` and an optional plain `filename`. Each job stores its own artifact. Downloads are available only for completed, unexpired jobs.

**Local checks** process the supplied data in memory. Send up to 10,000 observations to `POST /v1/liveness/summary`. Each entry counts once, so deduplicate by target beforehand for per-target statistics.

```json
{"statuses":[200,403,429,"Open","Timeout","TLS","DNS","Blocked","Deferred","N/A"]}
```

This example has seven checks, four responses including one HTTP success and one rate limit, one nonresponse and two inconclusive results. The final three entries are excluded from checks. Both `429` and `429*` count as rate limits. Starred responses also count toward `unverified_tls_responses`.

`/v1/fields/selection` uses the [MCP selection parameters](../agent-kit/skills/fofamap/references/tool-catalog.md#language-and-fields) without `section`. It returns `status`, `constraints`, `feedback` and `selection`. For model-assisted decisions use `ai_fields` on `/v1/agent/runs` with `size`, `max_pages` and `max_records` caps. Inventory quality accepts an `as_of` date and up to 10,000 `records`, returning counts and example row numbers.

**Authentication and errors** are documented in Swagger. Use Authorize to supply a service token or JWT. Anonymous requests require a loopback bind and peer with authentication unset. JWTs require the configured issuer, audience, public key and an expiration time. Invalid service credentials return 401, FOFA authentication failures return 502, parameter errors return 422 and upstream throttling or quota exhaustion returns 429. Agent runs are synchronous. Check `run.error` and job status even on HTTP 200. See [security policy](SECURITY.md) and [installation notes](AI_INSTALL.md).

See the [release contents guide](RELEASE_CONTENTS.md) for directory purposes.

<details>
<summary>Examples, screenshots and platform verification</summary>

<a id="evidence"></a>

## About the examples

The terminal captures show the running CLI and local server checks on macOS. The browser screenshots use the English HTML sample in the release archive. All organizations and records in that sample are fictional.

- Domain-query recipes use the public Baidu and Bing domains, `baidu.com` and `bing.com`. Use only an authorized scope for online work. Index counts can change between runs.
- The bundled scan example script accepts only a temporary local HTTP fixture. Public-scope operations require separate authorization and a reviewed plan.
- Keep account details and credentials out of screenshots, logs and support requests.
- Switch the interface under **Settings → Interface language**. Original field values, source titles and model text keep their source language.
- Windows, macOS and Linux are supported. Terminal images retain the actual output of the platform captured.


</details>

<a id="community"></a>

## Hx0 Studio and community

FofaMap is developed and maintained by **Hx0 Studio**. Report problems through [Issues](https://github.com/asaotomo/FofaMap/issues), contribute a pull request, or support the project with a star.


[Studio website](https://hx0studio.com) · [Repository](https://github.com/asaotomo/FofaMap)

### Support development

If FofaMap saves you time, you are welcome to buy us a coffee. Thank you to everyone who tests, reports issues and supports development.

<img src="https://github.com/user-attachments/assets/02868aed-357e-4740-983a-d5a8ea05bdbf" width="500" height="400" alt="Support Hx0 Studio: donation code" />

### Acknowledgements

Thanks to **Yuanlong Sec**, the **FOFA co-creator program**, all contributors and our community.

<img src="https://user-images.githubusercontent.com/67818638/167256183-7c485b4c-1e5f-4bbe-a8de-3cf267ebd5ec.jpg" width="318" alt="渊龙 Sec / Yuanlong Sec" />

<img src="https://user-images.githubusercontent.com/67818638/210543196-b76f6808-b5dd-4933-9451-0c3217dca8f5.png" width="318" alt="FOFA" />

### Follow the studio

<img src="https://user-images.githubusercontent.com/67818638/149507366-4ada14db-a972-4071-bbb6-197659f61ced.png" width="318" alt="Hx0 Studio community account" />

Use within lawful authorization. FOFA matches and model summaries do not establish ownership or confirm vulnerabilities; review scan findings. Include the version, platform and a redacted command in bug reports, without keys, approval tokens or private asset lists.
