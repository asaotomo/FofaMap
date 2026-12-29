# FofaMap tool catalog

## MCP tools

| Tool | Purpose | Side effect |
|---|---|---|
| `fofa_inventory_quality` | [Audit existing CMDB records](inventory-quality.md) for duplicates, conflicting owners and stale evidence | Local, no quota or file writes |
| `fofa_validate_query` | Validate FOFA syntax locally | None; no quota use |
| `fofa_mapping_plan` | Offline red/blue asset-mapping methodology: turn a seed (domain/url/ip/cidr/asn/org/cert/icon_hash/rule) plus scenario, depth, scope_query and vip_level into staged validated queries, preview caps, fields, enrichment options and pivot templates. Omit seed for a scenario playbook. No network or FOFA quota | Local, no quota |
| `fofa_run_plan` | Build the mapping plan for a seed and execute all its stages under one shared page/record budget. Pages split deterministically in plan order; duplicate endpoints merge with `matched_stage_orders`; returns per-stage queries/totals/status/usage plus `evidence` and local triage. Defaults to one page per stage at depth preview cap and evidence fields including `cert.subject.org`; compact=true trims triage; stops on errors/budget stop and reports coverage gaps | FOFA quota/read |
| `fofa_surface_triage` | Offline triage from exactly one source: inline rows (≤200), a completed `fofa_export` job_id, or an `artifact_path` under the output directory (JSONL/CSV). Artifact mode streams every exported record (up to 1,000,000), returns compact signals/top values/evidence examples/pivot candidates and the full `artifact.path` for on-demand reading. Never confirms vulnerabilities | Local, no network or quota |
| `fofa_fields` | Read field tiers and membership capabilities. Use `section="selection"` for local validation of host AI column and page choices | Local, no model or FOFA calls |
| `fofa_account` | Read current account tier, permissions and quota | FOFA quota/read |
| `fofa_search` | Fetch one exact query. Omitting both caps returns one page of `size`; read `total`. Caps are 1000 records and 20 pages | FOFA quota/read |
| `fofa_search_next` | Prefer `compact=true`. Continue immediately with the same `size` and opaque cursor. An expired cursor (`40070`; legacy alias `40870`) starts a new search | FOFA quota/read |
| `fofa_icon_search` | Fetch a public favicon, calculate its FOFA hash and search exact-hash candidates; optional scope_query preserves all result filters | Public HTTP + FOFA quota/read |
| `fofa_icon_hash_search` | Search equal-hash candidates from a manually supplied signed 32-bit icon_hash or a local icon_file (≤4 MiB); supply exactly one input; scope_query preserves all result filters and is validated before any local read/search | Local/FOFA quota/read |
| `fofa_host_profile` | Load one host aggregation. Official limit is one request per second | FOFA quota/read; requires Host API membership |
| `fofa_stats` | Aggregate the 12 official dimensions. Published result is the top 5. `product` is rejected locally. Wait 5 seconds between calls | FOFA quota/read; requires stats API membership |
| `fofa_syntax` | Official query operators and fields | None |
| `fofa_rules` | Search bundled FOFA product rules and high-risk exposure rules by keyword/CVE/category with limit (default 50, max 200); category_summary includes groups and `高危漏洞`. Check verified/verified_at; legacy mappings are unverified. Call **before** `fofa_search` when the user names a product/OA/VPN or a vulnerability/CVE (for example `PHP2Shell`, `NemesIIS`, `category="高危漏洞"`). `kind=vulnerability` means exposure only. Inspect `min_tier`/`fallback_query`: below `min_tier` (e.g. PHP2Shell product.version needs Business) treat `fallback_query` as a broad inventory hint only. For precise vulnerability work derive official version intervals and use indexed header/banner evidence, or use a source-backed message hypothesis; stop if neither has distinguishing evidence. Use returned queries verbatim and request only the relevant slice. | None |
| `fofa_export` | Start a bounded background export. CSV prefixes formula-like untrusted text with `'`; JSONL keeps original values; XLSX writes text cells | Writes a local artifact |
| `fofa_export_resume` | Continue a completed partial export from its `resume_token` or `job_id` at the exact next page/row offset. Original query, fields and search mode stay fixed; omitted `max_pages`/`max_records` inherit the original ceilings; original `budget_id` is mandatory when used. Starts a new job/artifact; merge segments before claiming global unique assets | Writes a local artifact; same FOFA/shared-budget quota |
| `fofa_job_cancel` | Cancel an active Agent, Nuclei or export job owned by the current server; already incurred charges are not refunded | Local cancellation |
| `fofa_job_status` | Read export, agent, or scan job state | None |
| `fofa_render_report` | Write Markdown and HTML locally using the host briefing and up to 10,000 supplied rows. A disclosed subset needs `sampled=true`, `sample_stop_reason` and consistent totals. Optional `public_research` supplies existing cited entities for the [organization and asset map](report-map.md). Returns `relationships_anchor` when present. | Local file |
| `fofa_agent_run` | Optional. Uses FofaMap's configured model only with `use_fofamap_model=true`. Add `ai_fields=true` for AI field and page selection. Returns a background job immediately. Poll status or cancel. Never scans | FOFA/model quota/read |
| `fofa_exposure_review` | Product plus place and update-time window. Full result, port distribution and every default-port target unless `sample` is true. Simulated scan log. Never runs Nuclei | FOFA quota/read |
| `fofa_schedule_create` | Save one-time/recurring mapping with optional liveness, show next time and worker status | Writes schedule metadata |
| `fofa_schedule_list` | Read schedules and scheduler heartbeat | Local read |
| `fofa_schedule_update` | Edit a future task's spec while retaining history | Local write |
| `fofa_schedule_set_enabled` | Pause/resume future executions | Local write |
| `fofa_schedule_stop` | Stop future runs and request active-run cancellation; retain history | Local write |
| `fofa_schedule_delete` | Remove from task management, cancel execution; retain report archive | Destructive task metadata change |
| `fofa_schedule_history` | Read counts, snapshot deltas and MD/HTML/JSON paths | Local read |
| `nuclei_capabilities` | Inspect executable/version, supported target formats and scan enablement | Local read |
| `nuclei_templates` | List installed IDs, protocols, severity and declared network ports | Local read; no target |
| `nuclei_guide` | Read/refresh installed-version help snapshot after updates | Local help/cache |
| `nuclei_select_targets` | Prepare numbered candidates or validate host-AI decisions; no model calls/probing/execution. Show the audit before approval | Local read |
| `nuclei_recommend` | Up to 3 reasoned service-specific commands and typed draft plans | No scan/approval |
| `nuclei_customize` | Convert supported custom parameters to a typed draft | No shell execution |
| `nuclei_plan` | Create an expiring, exact active-scan plan | Requires scanning enabled and authorization |
| `nuclei_execute` | Consume one approval token and start an exact background scan; optional install_if_missing defaults false and requires separate download consent; poll fofa_job_status | Destructive/open-world |

## MCP resources

- `fofamap://runtime` reports the local version, build and code identity without using account or model quota.
- `fofamap://fields`: versioned FOFA field catalogue and vip_level API matrix (`https://fofa.info/api`).
- `fofamap://rules`: bounded preview (first 50 items plus category summary) of bundled product and high-risk rules. Prefer `fofa_rules(keyword=..., category=...)` for focused lookup; do not load the whole library into model context.
- `fofamap://account`: account capabilities and usage.
- `fofamap://jobs/{job_id}`: job metadata and artifact path.

DeepSeek Harness 0.4 bridges MCP Tools and Resources; MCP prompt templates remain unsupported. Other hosts may expose resources through host-specific wrapper tools. Treat the connected host's actual capabilities as authoritative.

## Common query patterns

```text
domain="example.com"
cert="example.com"
app="nginx" && country="CN" && city="Hangzhou"
region="浙江"
product.version="1.6.10"
ip="203.0.113.10"
icon_hash="123456789"
after="2023-01-01"
```

`city` is English. `region` accepts English or Chinese inside China. `country` accepts a code or the Chinese name; prefer the code. `after` and `before` are FOFA update time. For named products, do not guess `app=` strings. Call `fofa_rules` (for example keyword `ThinkPHP` or `Nginx`) and paste the returned query. `fofa_agent_run` does this lookup automatically. With web search enabled, research notes are matched to local high-risk rules before the FOFA query is built. A version fingerprint is exposure, not a confirmed vulnerability.

## Official capability checks

Verified 2026-11-01 against [query field appendix](https://fofa.info/api), [API limits](https://fofa.info/api/limit), [stats API](https://fofa.info/api/stats/statistical), and [membership plans](https://fofa.info/vip). Use `fofa_fields` for the versioned catalog, source URLs and effective page limits. The client enforces host (1/s) and stats (1/5s) limits across short-lived clients in the same process and event loop; separate processes still need coordination.

The VIP sales page now lists 44/60/62 query syntaxes for registered/personal/professional plans; old snapshots list 45/57/59. Export counts remain 34/37/41/48/51. `asset_type` is a stats dimension and a legacy compatibility return field, not one of the 51 official search-return appendix fields.

## Offline report conveniences

Read [Organization and asset map](report-map.md) for report inputs, field matching, group status and full-screen navigation. Both `fofa_render_report` and completed `fofa_agent_run` reports can include the same interactive HTML section.

Report tables support click sorting, Shift multi-column sorting, and restoring original order. The asset table can export a selected displayed field as a deduplicated TXT of currently visible rows. These controls never query FOFA or start scanners; they export only the data already in the report. The icon tool keeps the root-favicon fast path and, on a missing root icon, checks at most three static HTML `rel=icon` candidates. It does not execute JavaScript; a dynamically inserted favicon needs its explicit image URL.

For full scanning workflow and limits, read [nuclei-guide.md](nuclei-guide.md). A completed scan job can be attached to `fofa_render_report(scan_job_id=...)` for an integrated host-AI report.

For recurring mapping, timezone parsing, worker installation and report indexes, read [schedules-guide.md](schedules-guide.md).

Read [reliability-guide.md](reliability-guide.md) for portable error envelopes, measured costs, async jobs and paging limits. The current server exposes 37 tools.

## Language and fields

`fofa_render_report` and `fofa_agent_run` accept `report_language=zh|en|both`. An omitted/null value follows the configured interface language. A report-language override does not change the UI preference. MCP keeps the user's manual field and page choices independent of the CLI defaults.

For host AI selection, ask `fofa_fields` for constraints before proposing a table layout. For example, a user wants the first 150 rows with city and country, at most 100 rows per page and at most five pages. For a registered user, the initial arguments are

```json
{
  "section": "selection",
  "compact": true,
  "vip_level": 0,
  "intent": "Show city and country for the first 150 rows",
  "size": 100,
  "max_records": 150,
  "max_pages": 5
}
```

Display columns belong in `proposal.fields`. Only header, banner, server and product.version qualify for `verification_fields`, subject to tier. Check `limit_review` for reductions. `preview_rows=0` on search or continuation hides all rows without reducing retrieval or charges. Omitted rows are not cached. Export `window.row_ceiling` is a cap. A completed file may cover only part of the population. Read `result.coverage.stop_reason` and `remaining_estimate` (null means unknown). Check usage before retrying a disconnected job. Verify historical affiliations against current filings and internal records.

Prefer `compact=true` for `fofa_fields`, `fofa_search` and `fofa_search_next` unless full metadata is requested. Use `create_budget=true` in shared-budget selection. On accepted/fallback, preserve the same top-level `budget_id` across search, continuation, `fofa_export` and `fofa_stats`. Each attempt prepays one page and its requested size (per dimension for stats), including retries and empty responses. Check `usage.budget_remaining`. A budget stop fails an export without publishing a partial file. Stop on `budget_stop` and reconcile usage. Never silently reset the budget. Handles expire after one hour. The default local SQLite ledger persists limits across restarts and shared processes; `FOFAMAP_BUDGET_DB` overrides its path or accepts `memory` for process-local limits. Other tools and calls without the ID are outside this guard. Cursor cache is process-local.

Compact selection omits the catalog at every stage. Use `compact=false` during propose/retry to cache `data.constraints.allowed_fields` by `allowed_fields_id`. Pass the cached ID as `known_fields_id` with compact requests. Reuse the catalog only when `allowed_fields_unchanged=true`. Always read current constraints and feedback.

Compact accepted/fallback always omit the list. In `fofa_search` and `fofa_search_next`, compact mode omits billing_note, null usage entries and fields when no continuation cursor is returned. Both default to false. A null consumed value means unknown cost.

Read `data.constraints` and the local default in `data.selection`. Two pages suffice for 150 rows at that page size. Repeat the local check with the same arguments plus `"attempt": 1` and `"proposal": {"fields": ["city", "country"], "max_pages": 2}`. On `retry`, use `data.feedback` to revise the proposal, keeping the same limits for attempts 2 and 3. For this single query at `accepted` or `fallback`, take `fields`, `size`, `max_records` and `max_pages` directly from `data.selection`. Report the effective limits and any fallback. The host path requires no FofaMap model key.

Precision workflow: fofa_fields(section="selection") accepts query_count and verification_fields. Use request_fields for FOFA and selection.fields for display. fofa_render_report accepts advisory_review, vulnerability_context, query_constraints, verification_fields, and per-query verification counts/versions; retain manual prerequisites and source provenance. Official CVE CNA records supplement issue-specific advisory searches; affected and fixed bounds can cite separate exact snippets from the same source.

Message inference: no executable local/published/version plan triggers two bounded public-message searches. Generate source-backed product-plus-module/content hypotheses without requiring CVE/fixed version/published syntax; preserve identifiers, publication provenance, manual conditions and all user constraints. Record message_inference, query_origin=ai_inferred, scope_basis=source_inferred and strategy=hypothesis; a REF is only a local source key. Empty results do not permit wider geography or deleted conditions.

AI tool routing: the model understands intent and selects the query tool or combination, and extracts source-grounded user constraints. Validation code checks provenance, formats, catalog apps, account capabilities, supported statistical dimensions, source targets, expressions and complete constraints; it does not choose a tool by regex or infer constraints from keyword tables. The favicon source URL is separate from result scope. Batch inputs and the shared record/page caps must survive planning. Tool/column selection does not switch on final analysis, liveness or scanning.

Constraint ownership and limits: in host-driven MCP, the host AI extracts constraints from the complete request and passes `query_constraints` to `fofa_render_report`; local tools do not parse prose into filters. With `fofa_agent_run(use_fofamap_model=true)`, the configured model returns a top-level `constraints` object in its planner output; local validation checks `source_text` grounding, value formats, catalog apps, syntax and version tier. The job brief exposes `query_constraints` and effective `page_size`/`max_records`/`max_pages`. Explicit N-row/N-page wording in `intent` further bounds the job without raising the MCP arguments. Constraint validation failures are fed back to the configured model for bounded regeneration (up to three attempts) with the specific local reason and previous output; if validation still fails, `query_constraints_unverified` is a stop: report the last reason and ask for clearer explicit field conditions; never broaden. Statistical/output dimensions, icon source URLs or websites, batch literal inputs, liveness/scan settings and record/page limits are not asset filters; named organizations/schools/websites are identity, not automatic org/domain filters. When web search is enabled for a delegated run, the planner can run multiple bounded public-research rounds before finalizing queries. AI decides whether another round is needed, collects only source-grounded entities/aliases/domains, and returns the materials, rounds, stop reason and sources in `public_research`; final FOFA strategies and any local coverage queries are built after that collection. This applies generally to the request, not only to a company + subsidiary phrase. In host-driven MCP, the host performs that research itself.

Named official-site icon sources: the AI resolves the website from permitted public search evidence; no fixed brand/domain map or literal-URL requirement. A cited third-party URL requires a safe page fetch and AI identity check. Keep source identity separate from result scope, cite sources/excerpts, and pass all region/port/protocol/domain/exclusion filters through `fofa_icon_search(scope_query=...)`. The existing tool computes the real MurmurHash3 and returns exact-hash candidates, not visual-similarity or ownership claims. If automatic favicon fetching fails because of target TLS/network behavior, or a known hash/local icon is supplied, use `fofa_icon_hash_search(icon_hash=...)` or `fofa_icon_hash_search(icon_file=...)` with exactly one input and the same `scope_query`. The numeric form makes no target-site fetch; the file form reads only the local icon up to 4 MiB. Neither form upgrades a fingerprint candidate into ownership proof. CLI and configured-model Agent runs preserve `source_resolution`/`source_resolutions` metadata and reports.

Generalization: AI declares identity and research dependencies; examples never override planning. Geographic words inside names do not constrain worldwide results. Public evidence enriches the existing workflow and must not discard positive observations. Use exact domain/hostname boundaries to exclude lookalikes. Pass actual query_count for all multi-strategy selection, share page caps including empty pages, and disclose unexecuted strategies. Confidence fonts use coordinated teal/cyan/amber/slate with text labels, not alternating dim rows; color alone never establishes attribution.

Confidence ordering: sort results by the final displayed attribution-confidence grade, high to low (precision, balanced, hypothesis, recall), after any evidence alignment or local filtering and keep the parallel confidence list aligned and stable within a grade. Terminal, HTML, Markdown, exports and MCP previews use the same order; HTML column sorts break ties by confidence high to low and the first sort of the evidence column is high to low. Agent XLSX/CSV/JSONL exports, the HTML asset table, its exported CSV and the Markdown asset table retain grades as a localized `置信度`/`Confidence` column whenever the run has them; direct FOFA-only exports without grades do not add an empty column.

Alive-first ordering and status colours: within equal attribution confidence, rows with an HTTP response code (including unverified-TLS `*` responses) or TCP `Open` come before timeouts and connection/probe failures. Confidence colours still apply to the row; the alive column has distinct 2xx/3xx/4xx/5xx/Open/timeout/error/deferred/blocked tones with labels retained. Do not treat a liveness observation as ownership or vulnerability evidence.

Host-profile liveness: when enabled (`--check-alive` / check_alive), probe each port returned by the host profile (HTTP-family via HTTP, others via TCP, UDP -> N/A), write `alive_status`, show an Alive column in terminal/Markdown/HTML, and order responsive ports before timeouts/errors then by port number; response-class colours stay independent of confidence colours. `*` responses mean HTTP after relaxed certificate verification; timeouts do not prove closure and liveness is not vulnerability evidence.

Statistics dimensions: a broad distribution request with no named dimension gets several (typically 3-5) complementary supported stats fields in one request—not just one bucket; global/worldwide is scope, not a country-only restriction. Explicitly named dimensions stay narrow. FOFA returns the country bucket under `countries`; canonicalize it to `country` for localized labels (国家/国家分布 or Country/Countries).

Official field coverage: stats accepts protocol, domain, port, title, os, server, country, asn, org, asset_type, fidv2, icp (use fidv2, not fid, for stats). Host detail=true returns per-port product/company/category/level/soft_hard_code or sort_hard_code/update_time plus top-level domain list; detail=false exposes top-level port/protocol/product/category/domain arrays. Preserve, display and explain these fields; domains are association leads, not ownership.

Non-AI reporting: `-cq` and `-hq` write Markdown (README), HTML and Excel bundles (`report_<stamp>.md/.html/.xlsx`) when saving is enabled; `--report-file` customizes the path and `--no-save`/`--no-report` disables them. Statistics Excel has overview + one sheet per dimension; host Excel has overview/ports/product details/liveness where available.
