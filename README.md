<h1 align="center">FofaMap 2.0.3<br>证据驱动的 AI 资产测绘与安全研判</h1>

<p align="center">
  <strong>用一句话或一条查询，完成授权资产发现、证据整理与报告交付。</strong>
</p>

<p align="center">
  <a href="https://github.com/asaotomo/FofaMap/releases/tag/v2.0.3"><img src="https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@0a3c8fdfb7956d37b40c0f59b4a9a88e695870a3/docs/assets/readme/brand/badge-version.svg" alt="版本 2.0.3"></a>
  <img src="https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@0a3c8fdfb7956d37b40c0f59b4a9a88e695870a3/docs/assets/readme/brand/badge-platforms.svg" alt="Windows、macOS、Linux">
  <a href="#mcp"><img src="https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@0a3c8fdfb7956d37b40c0f59b4a9a88e695870a3/docs/assets/readme/brand/badge-mcp.svg" alt="37 个 MCP 工具"></a>
  <a href="LICENSE"><img src="https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@0a3c8fdfb7956d37b40c0f59b4a9a88e695870a3/docs/assets/readme/brand/badge-license.svg" alt="Apache 2.0"></a>
</p>

<p align="center">
  <strong>简体中文</strong> · <a href="README_EN.md">English</a> &nbsp; · &nbsp;
  <a href="https://github.com/asaotomo/FofaMap/releases/download/v2.0.3/FofaMap-2.0.3-source.zip"><strong>下载 2.0.3</strong></a> ·
  <a href="https://github.com/asaotomo/FofaMap/releases/download/v2.0.3/FofaMap-2.0.3-offline-demo.zip"><strong>离线示例 ZIP</strong></a> ·
  <a href="#organization-map">组织全景</a> ·
  <a href="#install">快速开始</a> ·
  <a href="#agent-install">接入 AI 助手</a> ·
  <a href="docs/USER_GUIDE.md">完整手册</a> ·
  <a href="https://github.com/asaotomo/FofaMap/releases/tag/v2.0.3">发布说明</a>
</p>

<p align="center">
  <img src="https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@99f793911f98e186924a494b8e0eb30638f25680/docs/assets/readme/2.0.3/zh/poster.png" width="100%" alt="FofaMap 2.0.3 · 证据驱动的 AI 资产测绘与安全研判 · 组织与资产关系图谱">
</p>

**FofaMap** 是一款面向安全团队的工具，专注于**证据驱动的 AI 资产测绘与安全研判**。它将网络空间搜索引擎 FOFA 的索引记录整理成可核对的资产台账。已有查询条件，可以直接用终端向导或命令行。需要拆解多步任务，可以让 AI 规划，再按执行记录检查范围、用量和遗漏。交付的 HTML 报告用浏览器就能打开。

<a id="whats-new"></a>
<a id="organization-map"></a>

## 先试新版图谱，无需安装或账号

[下载两份示例报告（约 132 KB）](https://github.com/asaotomo/FofaMap/releases/download/v2.0.3/FofaMap-2.0.3-offline-demo.zip)，解压后用浏览器打开 `security-review.html`。已下载完整包的用户可直接打开 `examples/reports/` 里的同名文件。单个文件就能离线使用，两份放在一起可以切换语言。

报告截图来自发布包内的虚构台账，终端截图来自 macOS 上实际运行的 FofaMap 2.0.3。

### 组织全景

打开 **关系图谱**，默认显示 **组织全景**。图中央是星汐航运集团，周围是同一份报告中的子公司、分支机构和关联机构。点任一主体，就能在右侧查看域名和匹配依据。

![组织全景以星汐航运集团为中心，虚线连接另外 5 个主体，右侧列出总部的两个域名和 6 条记录](https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@4816ab60a9ded9ba17dd66b398880553e006612a/docs/assets/readme/2.0.3/zh/organization-overview.png)

选中集团总部时，`tidearc.test` 和 `fleet.test` 各有 3 条记录。点 **查看 6 条资产记录**，可核对原表第 1 至 6 行。虚线表示报告分组，不能据此判断控股关系或资产归属。

### 资产关系图谱

1. **核对总数。** 在 **关系图谱** 中点 **全屏**，进入 **全局资产**。整份报告共 26 条记录，24 条已关联。点 **待归类 · 2**，可以看到 `berth.test` 同时出现在两家机构的资料中，`unlisted.test` 没有匹配到主体。共享记录只计一次。
2. **看归类依据。** 切换到 **资产关系图谱**，展开 `quaynest.test`。右侧显示 6 条记录按组织名匹配到「远屿物流科技」，可以继续查看主机、端口和协议。
3. **回到原表。** 点 **查看原表 · 6 条记录**，应看到第 7 至 12 行。筛选 `site-09`，只剩一行。点 **清除筛选** 恢复全部 26 行。

![资产关系图谱中展开 quaynest.test，右侧显示组织名匹配和查看原表入口](https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@0a3c8fdfb7956d37b40c0f59b4a9a88e695870a3/docs/assets/readme/2.0.3/zh/branch.png)

<details>
<summary>查看全屏的全局资产图和 quaynest.test 的 6 条原始记录</summary>

![全局资产图中的 6 个主体、24 条已关联记录与 2 条待归类记录](https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@0a3c8fdfb7956d37b40c0f59b4a9a88e695870a3/docs/assets/readme/2.0.3/zh/map.png)

![从域名节点回到原表，保留第 7 至 12 行的原始编号](https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@0a3c8fdfb7956d37b40c0f59b4a9a88e695870a3/docs/assets/readme/2.0.3/zh/rows.png)

</details>

**为什么[报告概览](#reports)有 6 条待复核，图谱却只有 2 条待归类？** 前者按证据强弱统计，包含 4 条待验证和 2 条候选。后者统计无法唯一分给某个主体的记录。置信度看文字标签，连线看分组依据。确认资产归属还要核对内部台账和责任人，确认漏洞需要独立证据。

<a id="choose"></a>

## 从 2.0.2 升级，哪些工作有变化？

| 工作 | 2.0.3 可以怎么用 |
| --- | --- |
| [核对跨组织台账](#organization-map) | 在全局图搜索主体或域名，切换域名、主机、记录视角，保留共享、冲突和未匹配的线索。 |
| [复查 AI 任务](#agent) | 对照原始条件，检查计划和已执行策略、页数、去重前条数，以及公开资料的引用和未覆盖部分。 |
| [交付主机与统计报告](#reports) | 开启保存和报告后，无需模型也能生成 Markdown、HTML 和 Excel。 |
| [查台账质量](#quality) | 从已有记录定位重复 ID、责任人冲突、过期或缺失的证据，返回数量和示例行号。 |
| [核对导出完整性](docs/USER_GUIDE.md#pagination) | MCP 导出可查看停止原因和剩余量估计。符合条件的分页任务可分段续导，按原预算继续。 |
| [在 AI 客户端使用](#mcp) | MCP 工具从 31 个增加到 37 个。可预览配置变更、核对服务版本、检查已安装的 Skill 内容。 |

<a id="install"></a>
<a id="windows-install"></a>

## 第一次启动

**下载 [FofaMap-2.0.3-source.zip](https://github.com/asaotomo/FofaMap/releases/download/v2.0.3/FofaMap-2.0.3-source.zip)**，完整解压到可写的本地文件夹。首次启动保持联网，程序会准备独立 Python 环境。以后仍用同一个启动器。只体验报告可以跳过安装。

| 系统 | 启动向导 | 在解压目录检查版本 | 可选的安装管理器 |
| --- | --- | --- | --- |
| [Windows 10/11 x64、Windows 11 ARM](docs/INSTALL_WINDOWS.md) | 双击 `start.bat` | PowerShell 中运行 `.\start.bat --version` | `install.bat` |
| [macOS](docs/INSTALL_MANUAL.md) | 双击 `start.command` | `bash start.sh --version` | `install.command` |
| [Linux](docs/INSTALL_MANUAL.md) | `bash start.sh` | `bash start.sh --version` | `bash install.sh` |

看到 `FofaMap, version 2.0.3` 即可。快捷启动只安装在本目录。要在任意目录输入 `fofamap`，运行右栏的管理器，再打开新终端。请保留安装目录。

<details>
<summary>不填密钥也能检查安装和 MCP 服务</summary>

首次启动完成后，回到解压目录执行。自检会启动本地 MCP 服务并核对版本、源码和工具列表，不消耗 FOFA 或模型额度。

- Windows PowerShell 用 `.\.venv\Scripts\python.exe .\scripts\check_installation.py`
- macOS / Linux 用 `.venv/bin/python scripts/check_installation.py`

![macOS 安装自检，版本 2.0.3，MCP 37 个工具，Installation check PASS](https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@0a3c8fdfb7956d37b40c0f59b4a9a88e695870a3/docs/assets/readme/2.0.3/check.png)

</details>

<a id="configure"></a>
<a id="configuration"></a>
<a id="first-query"></a>
<a id="query-language"></a>

### 第一次只查 FOFA 索引

1. **配置账号。** 在本机向导输入自己的 [FOFA](https://fofa.info/) API Key，邮箱可留空，模型配置选 **N**。按 **Esc** 可跳过账号设置，稍后从 **8 → 2** 补填。**8 → 5** 可切换界面语言。
2. **检查默认值。** 每选一个菜单数字都按 **Enter** 确认。进入 **8 → 7 → 1**，依次填最多 **1** 页、每页 **3** 条、历史数据选 **N**。设置会保留到下次。再到 **8 → 7 → 3** 关闭主动连接，完成后续提示以保存。
3. **回主菜单选 2 · 资产搜索。** 输入你有权复核的 FOFA 表达式，选「使用默认固定字段」。询问是否调整本次页数、历史数据和导出选项时选 **N**，沿用刚才的设置。若提示存活检测和 Nuclei 扫描，两项分别选 **N**。
4. **核对结果。** 比较匹配总量和实际取回条数。选择保存时按终端输出路径找文件，默认目录可在 **8 → 7 → 2** 查看。普通搜索导出的是明细，体验图谱请用上方示例。

![macOS 终端中的 FofaMap 主菜单，当前选中 2 资产搜索](https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@0a3c8fdfb7956d37b40c0f59b4a9a88e695870a3/docs/assets/readme/2.0.3/zh/menu.png)

> **保护密钥。** 向导优先使用系统钥匙串。若提示把 Key 明文写入 YAML，不接受明文存储时请明确选 **N**，改用安全注入的 `FOFA_API_KEY`。不要将密钥写入聊天、命令参数、截图或 Issue。

[首次操作详解](docs/USER_GUIDE.md#first-query) · [字段与账号权限](docs/USER_GUIDE.md#smart-fields) · [分页和额度](docs/USER_GUIDE.md#pagination)

<a id="agent"></a>
<a id="deep-search"></a>
<a id="smart-fields"></a>
<a id="recipes"></a>
<a id="scan"></a>

## 什么时候需要 AI？

| 任务 | 从哪里开始 | 数据会去哪里 |
| --- | --- | --- |
| 明确的 FOFA 表达式与固定字段 | **2 资产搜索** 或 CLI `-q` | 条件发给 FOFA，受账号权限与额度限制，无需模型。 |
| 盘点主机、看分布、处理多条表达式 | **3 主机详情**、**4 分布统计**、**5 更多查询方式** | 索引数据来自 FOFA。下载网站图标会另行访问来源站点。 |
| 按自然语言规划任务或让 AI 选列 | **1 AI 任务助手** 或 CLI `-ai`，在 **8 → 4** 配置模型 | 模型服务可能收到需求、字段说明和部分结果。可选的公开资料检索会访问外部服务，可能另行计费。 |
| 在现有 AI 客户端里整理台账 | [MCP 与 Skill](#mcp) | 使用客户端的模型时无需另配 FofaMap 模型。客户端和远程服务仍可能收到提交的数据。 |

字段菜单中的「智能选择」按账号和任务在本地挑选字段，无需模型。「AI 选择」会由配置的模型选择字段和页数。

**给 AI 的任务要写清范围和上限。** 例如「只处理我提供的授权清单，不扩展范围。所有步骤合计最多 1 页、3 条记录。不要直连目标或检索公开资料。请把已完成、未执行和需要我确认的事项分开列出。」

AI 依据完整需求选择工具和字段，本地校验语法、账号能力、条件和预算。机构名称里的地名与地域限制分开处理。复核时先看原始约束，再查实际执行和失败步骤。启用公开资料检索时，逐条核对引用日期和原文，单独标出推断。关闭检索后，模型和 FOFA 仍可能联网。

定期盘点时，记录数据来源和观测时间。仅凭 FOFA 的更新时间，无法判断服务今天是否仍然可访问。

**仅有索引查询授权时，保持存活检测、网站图标下载和 Nuclei 扫描关闭。** 这三项都可能直接访问站点。存活检测中的 `200*` 表示证书校验失败后重试获得了响应，服务端身份仍需核实。

<a id="reports"></a>
<a id="exports"></a>
<a id="pagination"></a>
<a id="evidence"></a>

## 交付前核对三件事

![中文离线报告概览，最大可见量 100，取回 26 条，高置信 12 条，待复核 6 条](https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@0a3c8fdfb7956d37b40c0f59b4a9a88e695870a3/docs/assets/readme/2.0.3/zh/overview.png)

**一条查询匹配了 100 条，能交付多少条？** 这份示例只取回了 26 条。收件人可以逐条核对这 26 条，剩下的 74 条没有进入报告。

| 要核对的内容 | 去哪里看 |
| --- | --- |
| 覆盖了多少 | 摘要分别列出已执行和计划策略、页数、去重前条数。达到上限、权限不足、失败或跳过都可能留下缺口。不能把缺口写成「没有资产」。 |
| 为什么归到这里 | 有已记录的主体资料或有效 `org` 值时，资产报告可生成关系图谱。缺少可比字段表示依据不足，有字段但对不上才是未匹配。纯统计和主机画像报告不展示组织图谱。 |
| 接收人能看到什么 | HTML 适合离线审阅、排序与打印，Markdown 用于归档，XLSX / CSV / JSONL 用于对账。**筛选后发送 HTML 仍会带上全部嵌入记录。** 只分享子集时，导出可见行 CSV 或单列去重 TXT，再检查文件。 |

`--report-lang both` 在同一次任务中生成中文 Markdown 和中英文 HTML。界面文案随语言变化，原始字段、来源标题和模型原文保留原语言。`--no-save` 控制自动保存明细，报告另有 `--no-report` 开关，还要检查是否指定了 `--report-file`。

[报告与图谱](docs/USER_GUIDE.md#reports) · [导出格式](docs/USER_GUIDE.md#exports) · [计划任务与历史快照](docs/USER_GUIDE.md#schedule)

<a id="integrations"></a>
<a id="mcp"></a>
<a id="mcp-tools"></a>
<a id="agent-install"></a>

## 接入现有 AI 助手

MCP 让客户端调用工具，Skill 说明如何选择工具、控制用量和整理报告。只导入 `.skill` 不会启动 MCP 服务。先看[兼容矩阵](docs/AGENT_INTEGRATIONS.md)。Pi 需单独的 MCP 桥接扩展，LM Studio 需额外的 Skill 加载器。下面以 Codex 为例，在解压目录预览安装。

```bash
bash start.sh integrate --list
bash start.sh integrate --agent codex --dry-run
```

Windows PowerShell 把 `bash start.sh` 换成 `.\start.bat`。将 `codex` 换成列表中自己的客户端 ID。确认预览后去掉 `--dry-run` 运行第二条命令。重启或刷新客户端，检查工具列表，再用 `bash start.sh integrate --agent codex --check-stale` 核对 Skill。服务自检通过后，仍要验证客户端确实能调用工具。

<details>
<summary>复制给有本机终端和配置权限的 AI 助手</summary>

```text
请从 https://github.com/asaotomo/FofaMap/releases/tag/v2.0.3 安装 FofaMap 2.0.3。
先检查现有安装，用 SHA256SUMS 核对完整用户包，只配置当前客户端。
在独立环境运行启动器和本地安装自检。先预览集成变更，备份并保留现有配置。
检查客户端实际加载的工具、已安装的 Skill 版本和文件内容。
由我在本机向导输入密钥。不要读取或输出密钥，不执行在线查询、直连或扫描。
请分别报告已验证、失败和需要手动完成的步骤。
```

[完整安装提示词](docs/AI_INSTALL.md) · [兼容矩阵](docs/AGENT_INTEGRATIONS.md) · [下载通用 Skill](https://github.com/asaotomo/FofaMap/releases/download/v2.0.3/fofamap.skill)

</details>

<a id="quality"></a>

### 用三行虚构台账验证连接

让客户端调用 `fofa_inventory_quality`，使用[示例里的三行数据](agent-kit/skills/fofamap/references/inventory-quality.md)，按 `2026-12-26` 和 90 天检查。预期得到 **2 个不同 ID**。第 2 行暴露出重复 ID 和责任人冲突，第 3 行缺少责任人且证据已过期。工具只返回计数和示例行号，无需 FOFA 或模型调用。真实台账请先脱敏。

<details>
<summary>复制 fofa_inventory_quality 的测试输入</summary>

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

质检只检查提供的记录。合并前请让台账负责人核对两条记录中的责任人和来源。

</details>

<a id="transports"></a>
<a id="rest-api"></a>
<a id="schedule"></a>
<a id="cli-reference"></a>

本机默认使用 stdio。远程部署请核对[传输与认证](docs/USER_GUIDE.md#transports)。团队系统可通过 [REST API / OpenAPI](docs/USER_GUIDE.md#rest-api) 或 [CLI](docs/USER_GUIDE.md#cli-reference) 接入。定期盘点还需运行[调度进程](docs/USER_GUIDE.md#schedule)，比较历史快照前先核对范围、字段和时间。

[37 个 MCP 工具](docs/USER_GUIDE.md#mcp-tools) · [客户端支持范围](docs/AGENT_INTEGRATIONS.md) · [用已有资料生成图谱](agent-kit/skills/fofamap/references/report-map.md)

<a id="troubleshooting"></a>
<a id="upgrade"></a>
<a id="安装修复与卸载"></a>

## 升级与排错

- **启动中断或命令找不到**　重新打开本地启动器，检查解压目录写权限和 `results/install/` 日志。全局命令注册后要新开终端。
- **返回空表**　先区分语法、认证、账号权限、额度和网络错误。只有请求成功且返回零条，才能说明这次条件下没有命中。
- **升级或修复**　退出其他 FofaMap 和 MCP 进程，备份配置与结果。管理器安装的版本可用 `fofamap --update` 升到最新正式版，手动 pip 安装沿用原方式。升级后刷新客户端，核对版本与 Skill。
- **卸载**　重开安装管理器。源码、密钥、配置、数据库和报告会保留。客户端集成需另行移除，具体步骤见[维护手册](docs/USER_GUIDE.md#upgrade)。

<a id="community"></a>

仅在授权范围内使用。反馈问题请附版本、系统和脱敏后的复现步骤。不要上传 `config/settings.yaml`、`.env`、数据库或原始报告。泄露过的密钥应立即撤销并轮换。安全问题请按[安全政策](docs/SECURITY.md)私下报告。

**[Hx0 Studio](https://hx0studio.com)** · [常见问题](docs/USER_GUIDE.md#troubleshooting) · [反馈问题](https://github.com/asaotomo/FofaMap/issues) · [社区与致谢](docs/USER_GUIDE.md#community) · [Apache 2.0](LICENSE)
