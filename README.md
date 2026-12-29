<h1 align="center">FofaMap 2.0.3</h1>

<p align="center">
  <strong>证据驱动的 AI 资产测绘与安全研判</strong>
</p>

<p align="center">
  <strong>简体中文</strong> &nbsp;·&nbsp; <a href="README_EN.md">English</a>
</p>

<p align="center">
  <img src="https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@v2.0.3/docs/assets/readme/2.0.3/brand/poster.png" width="100%" alt="FofaMap 2.0.3 · 从资产发现到可复核报告">
</p>

<p align="center">
  <a href="https://github.com/asaotomo/FofaMap/releases/latest"><img src="https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@v2.0.3/docs/assets/readme/brand/badge-version.svg" alt="版本 2.0.3"></a>
  <img src="https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@v2.0.3/docs/assets/readme/brand/badge-platforms.svg" alt="Windows、macOS 与 Linux">
  <a href="docs/USER_GUIDE.md#mcp-tools"><img src="https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@v2.0.3/docs/assets/readme/brand/badge-mcp.svg" alt="37 个 MCP 工具"></a>
  <a href="LICENSE"><img src="https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@v2.0.3/docs/assets/readme/brand/badge-license.svg" alt="Apache 2.0 许可证"></a>
</p>

<p align="center">
  <a href="#install"><strong>快速开始</strong></a> &nbsp;·&nbsp;
  <a href="#organization-map">组织与资产图谱</a> &nbsp;·&nbsp;
  <a href="#agent-install">让 Agent 帮你安装</a> &nbsp;·&nbsp;
  <a href="#reports">报告与截图</a> &nbsp;·&nbsp;
  <a href="docs/USER_GUIDE.md">完整手册</a> &nbsp;·&nbsp;
  <a href="docs/releases/v2.0.3.md">2.0.3 发布说明</a>
</p>

**用一句话或一条查询，完成授权资产发现、证据整理与报告交付。**

FofaMap 将 FOFA 查询、主机画像、分布统计、AI 任务规划和资产报告放进同一套工作流。新用户可以从终端向导开始；熟悉工具后，可以在自己的 AI 助手中调用 MCP，或把 CLI、REST API 和计划任务接入现有系统。

| 你想完成的事 | FofaMap 如何帮忙 |
| --- | --- |
| 找到范围内的资产 | 明确表达式查询、批量查询、图标哈希反查，按页数和总条数控制采集 |
| 看清组织与资产关系 | 组织全景与资产图谱联动，沿主体、域名、主机定位表内记录，复核关联依据 |
| 读懂资产与变化 | 主机画像、按维度统计、周期任务与历史快照 |
| 把自然语言变成任务 | AI 规划工具与字段，保留范围、预算、公开资料来源和执行记录 |
| 交付可复核成果 | Markdown / HTML 报告、组织关系图谱，以及 XLSX / CSV / JSONL 明细 |
| 在自己的 Agent 中使用 | 37 个 MCP 工具、配套 Skill，多宿主安装与连接自检 |

**先看成果，无需安装：** 下载[中文示例报告](examples/reports/security-review.html)和[英文示例报告](examples/reports/security-review.en.html)，放在同一文件夹并用浏览器打开。示例采用虚构数据，支持离线筛选、图谱和语言切换。

<a id="organization-map"></a>

## 2.0.3 核心更新 · 组织与资产关系图谱

**从一张资产表，看到组织全景，再追到具体记录。** 多主体盘点时，先看各组织与域名的分组，再沿节点查看主机和服务，便于梳理台账、复核关联依据，也更容易向团队讲清楚结果。

- **组织全景**：将报告已有的主体、域名和表内记录放在同一张画布中，区分已关联、待人工复核、未匹配与关联依据不足。
- **资产关系图谱**：切换到域名、主机或记录视角，展开分支，在节点详情中查看对应数据，并用“查看原表”回到记录。
- **适合大图阅读**：支持全屏、搜索定位、连续缩放和拖动平移；待归类记录单独保留，每条记录只计一次。HTML 报告可离线打开，MCP / Skill 生成的报告也使用同一套图谱。

![组织全景：真实功能界面，使用虚构演示数据](https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@8bb77886a386788b7c565e8a0a3935c12d2ebe4a/docs/assets/readme/2.0.3/zh/organization-map.png)

*组织全景：先看主体与域名分组，再定位需要复核的节点。*

![资产图谱与节点详情：真实功能界面，使用虚构演示数据](https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@8bb77886a386788b7c565e8a0a3935c12d2ebe4a/docs/assets/readme/2.0.3/zh/organization-detail.png)

*展开分支，查看主机、服务与对应记录。以上为程序实际交互截图；机构、域名、IP 和关系均为虚构演示数据，不包含真实用户资产。*

下载[离线示例报告](examples/reports/security-review.html#relationships)，在浏览器中打开“关系图谱”，即可体验组织全景、资产视角与节点明细，无需 FOFA 账号或模型。

**如何读图：** 连线和组织名 / 域名匹配表示本报告中的分组依据，不能单独证明控股关系、资产所有权或漏洞。颜色保留文字标签；共享线索、冲突和缺少依据的记录仍需人工复核。

<a id="install"></a>
<a id="windows-install"></a>

## 三步开始

**1. 下载并启动。** 从 [Releases](https://github.com/asaotomo/FofaMap/releases/latest) 下载 `FofaMap-2.0.3-source.zip`，完整解压到可写的本地文件夹。首次保持联网，启动器会准备独立环境并打开向导。

| 系统 | 首次和日常启动 | 可选：注册命令、修复与卸载 |
| --- | --- | --- |
| Windows 10/11 x64、Windows 11 ARM | 双击 **`start.bat`** | `install.bat` |
| macOS | 双击 **`start.command`** | `install.command` |
| Linux | 运行 **`bash start.sh`** | `bash install.sh` |

快捷启动在当前文件夹内安装。想在任意目录输入 `fofamap`，再运行右栏的安装管理器。请保留安装文件夹；移动后可重新运行管理器修复入口。

<a id="configure"></a>

**2. 配置 FOFA。** 在自己的终端按提示输入 FOFA API Key；邮箱可选。普通查询不要求模型 Key，AI 模型可以稍后配置。按 **Esc** 可跳过配置，先熟悉界面。密钥不要贴入聊天或截图。

<a id="first-query"></a>

**3. 完成第一次查询。** 选择 **2 · 资产搜索**，输入自己有权复核的 FOFA 表达式，选择固定字段、较小页数，扫描选 **N**。用 **↑ ↓** 或数字定位，按 **Enter** 确认，**Esc / 0** 返回。

![FofaMap 2.0.3 版本与本地安装自检输出](https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@v2.0.3/docs/assets/readme/2.0.3/zh/quick-start.png)

[Windows 安装排错](docs/INSTALL_WINDOWS.md) · [macOS / Linux 安装](docs/INSTALL_MANUAL.md) · [首次查询教程](docs/USER_GUIDE.md#first-query)

<a id="choose"></a>
<a id="configuration"></a>
<a id="smart-fields"></a>

## 从查询到 AI 任务

### 先用明确查询掌握范围

以下命令适用于 macOS / Linux。将 `example.com` 替换为自己的授权域名；Windows 新用户可直接使用向导。未注册短命令时，将 `fofamap` 替换为 `bash start.sh` 或 PowerShell 中的 `.\start.bat`。

```bash
fofamap -q 'domain="example.com"' -f host,ip,port,protocol,title \
  --size 3 --pages 1 --max-records 3 \
  --no-check-alive --no-full --no-save
```

这条命令只查询 FOFA 索引：最多 1 页、3 条记录，不调用模型，不检测存活，不保存文件。**匹配总量与本次实际取回条数不同。** 账号等级、接口权限和剩余额度由 FOFA 决定。

![FofaMap 2.0.3 真实查询运行画面，账号信息已脱敏](https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@v2.0.3/docs/assets/readme/2.0.3/zh/query.png)

截图来自真实运行，结果与数量会随索引变化；文档中的示例域名只说明语法，不代表授权范围。

<a id="whats-new"></a>
<a id="agent"></a>
<a id="deep-search"></a>

### 再让 AI 规划多步任务

在 **1 · AI 任务助手** 描述目标，也可以使用命令。先在 **8 → 4 · AI 模型配置** 核对服务商与模型，将示例范围替换为自己的范围：

```bash
fofamap -ai '仅查询 domain="example.com" 的网站资产，最多3条，不扩展范围，不扫描，生成中文简报。' \
  --size 3 --pages 1 --max-records 3 --no-check-alive \
  --no-deepseek-search --report-lang zh --report-file results/brief.md
```

AI 根据完整需求选择查询、主机画像、统计、图标或批量工具，本地代码校验语法、能力、范围和硬上限。机构名称中的地名不会自动变成地域限制。公开资料检索可另行启用；来源和推断会保留在结果中。执行时查看步骤记录，完成后对照原始需求复核报告。

| 使用方式 | 需要的服务 | 适合什么情况 |
| --- | --- | --- |
| 手工 `-q` 与固定字段 | FOFA | 已有明确表达式，希望控制每次请求 |
| FofaMap 自带 `-ai` / AI 选列 | FOFA + 配置的模型服务 | 希望从自然语言开始，由程序规划任务 |
| 宿主 Agent + MCP / Skill | FOFA + 宿主自己的模型 | 在现有 AI 助手里查询、分析和生成报告 |

模型服务可能收到任务描述与部分结果；联网检索可能另行计费。存活检测、图标下载和 Nuclei 扫描会直接连接相关站点，启用前需确认授权。关闭联网检索不等于模型或 FOFA 离线。

<details>
<summary>进阶：主机画像、统计、图标、批量与定时复核</summary>

- **主机画像**：`-hq` 聚合端口、协议与产品信息；响应只描述本次检测情况。
- **分布统计**：`-cq` 按指定维度聚合；统计数据不能当作逐条资产清单。
- **图标反查与批量**：复用图标哈希或批量表达式；哈希相同不能单独证明归属。
- **计划任务**：按周期执行并保留历史报告；比较前确认时间、范围和快照是否可比。
- **可选 Nuclei**：仅在明确授权后启用；MCP 扫描使用精确计划和审批机制。

[常用操作](docs/USER_GUIDE.md#recipes) · [AI 与来源复核](docs/USER_GUIDE.md#agent) · [计划任务](docs/USER_GUIDE.md#schedule)

</details>

<a id="reports"></a>
<a id="exports"></a>
<a id="pagination"></a>

## 把结果交付给团队

![FofaMap 2.0.3 真实分布统计 HTML 报告](https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@v2.0.3/docs/assets/readme/2.0.3/zh/report.png)

<details>
<summary>展开真实报告中的分布明细</summary>

![真实分布统计明细](https://cdn.jsdelivr.net/gh/asaotomo/FofaMap@v2.0.3/docs/assets/readme/2.0.3/zh/report-stats.png)

</details>

上图是一次真实查询生成的分布统计报告。带资产明细的 HTML 报告还支持离线筛选、排序、打印，以及组织与资产关系图谱。图谱可全屏、缩放和查看节点明细。置信度保留文字标签，帮助区分证据强弱；**线索与图谱分组不能单独确认所有权或漏洞。**

| 交付对象 | 推荐格式 | 用途 |
| --- | --- | --- |
| 评审人员 | HTML | 离线阅读、查看来源、交互筛选与图谱 |
| 项目维护者 | Markdown | 归档结论、证据缺口与后续行动 |
| 数据分析人员 | XLSX、CSV、JSONL | 复核明细或导入已有台账 |

使用 `--report-lang both` 可从一次任务生成中文 Markdown 和中英文两份 HTML。主机与统计模式在启用保存、报告时也能生成报告，无需模型。

**分享前检查：** HTML 筛选只改变当前视图，文件仍含全部内嵌记录。只交付部分资产时，请导出并复核可见行 CSV 或单列 TXT。未执行策略、未核实条件和查询失败均应保留为证据缺口，不能写成“没有资产”。

[报告与图谱](docs/USER_GUIDE.md#reports) · [导出格式](docs/USER_GUIDE.md#exports) · [分页与额度](docs/USER_GUIDE.md#pagination)

<a id="integrations"></a>
<a id="mcp"></a>
<a id="mcp-tools"></a>
<a id="transports"></a>
<a id="agent-install"></a>

## 在自己的 Agent 中使用

**MCP 提供工具，Skill 提供工作方法。** 宿主模型可以完成理解与报告，无需再配置 FofaMap 模型 Key；只有委托 FofaMap 自带 Agent 时，才需要程序自己的模型配置。安装不会自动获得 FOFA 账号或扫描授权。

安装主程序后，运行：

```bash
fofamap integrate --list
fofamap integrate --agent codex --dry-run
fofamap integrate --agent codex
```

将 `codex` 替换为当前宿主的标识，只安装所需宿主。安装器会合并配置、保留备份，并使用绝对 Python 与服务路径。完成后重启或刷新宿主的 MCP / Skill 列表。

[完整兼容矩阵](docs/AGENT_INTEGRATIONS.md)包含 Codex、Cursor、Claude Code、OpenCode、LM Studio、WorkBuddy、ZCode、Pi、DeepSeek Harness 等宿主的安装方式与限制。**支持程度以矩阵和 `integrate --list` 为准**：部分宿主需桥接或手动加载，不能把生成配置等同于已连接。Pi 的 MCP 需另选桥接扩展；LM Studio 没有原生 Skill 加载器。

<details open>
<summary>复制给 Agent：自动下载、安装主程序、MCP 和 Skill</summary>

把下面提示词交给具备终端和本机配置权限的 Agent；没有相应权限的客户端会需要你协助。

```text
请为我安装 FofaMap 2.0.3 主程序、当前宿主的 MCP 和配套 Skill。
官方仓库：https://github.com/asaotomo/FofaMap
先阅读官方 README、docs/AI_INSTALL.md 和 docs/AGENT_INTEGRATIONS.md，
确认操作系统、当前客户端及安装位置；不明确时向我确认。
检查已有安装，从官方 2.0.3 Release 下载完整源码，在独立环境安装。
保留并备份已有配置，只修改当前宿主；根据 integrate --list 选择安装器，
未明确支持的客户端先查官方 MCP/Skill 接入方式，不猜路径或声称成功。
FOFA Key 让我在本机向导输入，不发到聊天、命令行参数或公开文件；
使用宿主模型时不额外要求 FofaMap 模型 Key。
先验证版本和不消耗 FOFA 额度的 MCP 握手，再在宿主内实际列出工具，
调用 fofa_validate_query 和 fofa_fields；核对 Skill 版本与内容。
需要在线查询时先向我确认授权范围与额度，最多查询1条，关闭存活检测。
不要自动扫描或公开端口。逐项报告已完成、待操作及验证失败的步骤。
```

[更完整的安装提示词与核验步骤](docs/AI_INSTALL.md) · [下载通用 .skill 包](agent-kit/fofamap.skill)

</details>

安装后可做不消耗 FOFA / 模型额度的本地 MCP 握手检查：

```bash
fofamap --version
fofamap-mcp --check --expect-version 2.0.3
fofamap integrate --agent codex --check-stale
```

握手自检验证服务进程，宿主内实际加载仍需单独确认。默认使用本机 stdio，也提供 Streamable HTTP 与旧版 SSE；远程连接的鉴权与部署见[手册](docs/USER_GUIDE.md#transports)。

<a id="rest-api"></a>
<a id="schedule"></a>

需要接入内部系统？使用 [REST API / OpenAPI](docs/USER_GUIDE.md#rest-api)、[CLI 参数](docs/USER_GUIDE.md#cli-reference)或[计划任务](docs/USER_GUIDE.md#schedule)。

<a id="query-language"></a>
<a id="recipes"></a>
<a id="cli-reference"></a>
<a id="troubleshooting"></a>
<a id="upgrade"></a>
<a id="安装修复与卸载"></a>

## 更新、维护与常见问题

- **检查版本**：解压目录运行 `bash start.sh --version`，Windows PowerShell 运行 `.\start.bat --version`；应显示 `FofaMap, version 2.0.3`。
- **更新**：一键安装器安装的版本可运行 `fofamap --update`，从官方最新正式 Release 更新；手动 pip 安装请使用原包管理方式。更新后刷新宿主并核对 Skill。
- **修复或卸载**：重新打开安装管理器。卸载保留源码、配置与结果；宿主 MCP / Skill 可使用 `fofamap integrate --agent <宿主> --uninstall` 单独移除。
- **没有账号 / 命令找不到**：可先查看离线报告；真实查询需 FOFA Key。新开终端，或继续使用本地启动脚本；配置账号运行 `fofamap --setup`。
- **查询报错或没结果**：先区分语法、权限、额度、网络与空结果；主机详情和统计受会员能力限制。不要把鉴权失败当成零条资产。
- **配置与密钥**：仅保存在自己的环境中。不要上传 `config/settings.yaml`、`.env`、数据库、日志或未脱敏报告。

[完整常见问题](docs/USER_GUIDE.md#troubleshooting) · [更新与卸载细节](docs/USER_GUIDE.md#upgrade) · [配置说明](docs/USER_GUIDE.md#configuration)

<a id="scan"></a>
<a id="evidence"></a>
<a id="community"></a>

仅在获得授权的范围内使用。报告中的置信度、响应和来源都需要结合实际环境复核。提交问题时附上版本、操作系统与脱敏后的复现信息；安全问题按[安全说明](docs/SECURITY.md)私下反馈。

**[Hx0 Studio](https://hx0studio.com)** · [问题反馈](https://github.com/asaotomo/FofaMap/issues) · [社区与致谢](docs/USER_GUIDE.md#community) · [Apache 2.0](LICENSE)
