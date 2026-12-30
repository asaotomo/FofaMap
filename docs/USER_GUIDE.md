# FofaMap 2.0.3 使用手册

[返回产品首页](../README.md) · **简体中文** · [English](USER_GUIDE_EN.md)

可以先[下载离线示例包](https://raw.githubusercontent.com/asaotomo/FofaMap/0a3c8fdfb7956d37b40c0f59b4a9a88e695870a3/docs/assets/readme/2.0.3/report-samples.zip)，解压后打开 `security-review.html`。报告中的机构与记录均为虚构。终端配图来自 macOS 实际运行画面，按 **8 → 5** 可切换语言。

| 入门与操作 | 报告与集成 | 管理与维护 |
| --- | --- | --- |
| [安装](#install) · [账号](#configure) · [首次使用](#first-query) | [AI 任务助手](#agent) · [深度搜索](#deep-search) | [计划任务](#schedule) · [更新与维护](#upgrade) |
| [菜单导航](#choose) · [字段选择](#smart-fields) | [报告](#reports) · [导出](#exports) | [配置](#configuration) · [常见问题](#troubleshooting) |
| [语法](#query-language) · [示例](#recipes) · [分页](#pagination) | [MCP 与 Skill](#mcp) · [REST API](#rest-api) | [命令行参数](#cli-reference) · [示例说明](#evidence) |

<a id="install"></a>

## 1. 安装

将 `FofaMap-2.0.3-source.zip` **全部解压到可写的本地文件夹**。第一次打开时保持联网，程序会自动准备独立环境，完成后直接进入向导。以后仍用同一个入口。

| 系统 | 首次和日常启动 | 安装管理（可选） |
| --- | --- | --- |
| Windows 10/11 x64、Windows 11 ARM | 双击 **`start.bat`** | `install.bat` |
| macOS | 双击 **`start.command`** | `install.command` |
| Linux | 运行 **`bash start.sh`** | `bash install.sh` |

快捷启动只在当前目录安装，不修改用户 PATH。要在任意目录使用 `fofamap` 短命令，或需要修复、卸载时，再打开右栏的安装管理器。首次下载中断可重新打开启动脚本，安装日志位于 `results/install/`。

**安装管理器。** 以下安装菜单和命令注册步骤仅适用于右栏入口。打开后选择简体中文或 English，回车采用上次选择或系统默认值。快捷启动自动选择语言，进入「设置与维护」后仍可切换。下文的 `fofamap` 命令也可在本地目录换成 `.\start.bat`（Windows PowerShell）或 `bash start.sh`（macOS 和 Linux）。


首次安装需要联网。安装器会准备独立的 Python 环境、安装依赖并注册命令。交互安装完成后会进入账号配置。无人值守安装完成后，请新开终端运行 `fofamap --setup`。


<details>
<summary>macOS / Linux：在终端安装，或解决双击脚本无权限</summary>

### macOS / Linux：一条安装命令

也可在终端进入解压后的项目文件夹，执行下面的安装和版本检查。macOS 双击脚本没有执行权限时，也使用这个入口。

```bash
bash install.sh
bash start.sh --version
```


手动方式见 [macOS / Linux 安装](INSTALL_MANUAL.md)。

</details>

<a id="windows-install"></a>

首次启动后，在解压目录运行安装自检。macOS / Linux 使用 `.venv/bin/python scripts/check_installation.py`，Windows PowerShell 使用 `.\.venv\Scripts\python.exe .\scripts\check_installation.py`。

![macOS 终端自检通过，程序以英文输出版本及 MCP 工具数](https://raw.githubusercontent.com/asaotomo/FofaMap/0a3c8fdfb7956d37b40c0f59b4a9a88e695870a3/docs/assets/readme/2.0.3/check.png)

Windows 遇到问题，按 [Windows 详细步骤与排错](INSTALL_WINDOWS.md)操作；macOS/Linux 可看 [手动安装说明](INSTALL_MANUAL.md)。再次运行安装器会提供修复和卸载，详见 [维护说明](#upgrade)。

<a id="configure"></a>

## 2. 配置 FOFA 账号

1. 登录 [FOFA](https://fofa.info/)，在个人中心找到并复制你的 **API Key**；没有账号先注册。
2. 在自动打开的账号配置页粘贴 Key，邮箱可选，按提示保存并验证。
3. 只使用普通查询时，按 **N** 跳过模型配置。之后可在 **设置与维护 → AI 模型配置** 中添加模型。

没看到表单，或想修改 Key？在终端执行：

```bash
fofamap --setup
```


钥匙串不可用时，向导可能询问是否明文保存到 YAML。不接受时明确选 **N**，通过安全的环境配置提供 `FOFA_API_KEY`。FOFA API Key 用于访问账号，模型服务可能另需密钥。请勿将密钥贴入聊天、截图或问题反馈。已有账号配置时，打开菜单无需等待联网验证。查看账号状态或查询时会连接 FOFA。

<a id="first-query"></a>

## 3. 完成第一次查询

### 先确认数据会发往哪里

只想了解界面，可以打开[虚构台账示例](../examples/reports/security-review.html)，在本地试用筛选和导出。真实查询请使用自己有权复核的范围。

| 操作 | 数据去向 | 开始前检查 |
| --- | --- | --- |
| FOFA 索引查询 | 查询提交给 FOFA，可能消耗额度 | **8 → 7 → 1** 核对页数和每页条数。要避开模型调用，在资产搜索中使用明确表达式和默认固定字段。 |
| 自然语言规划、AI 选列或分析 | 配置的模型服务可能收到需求、字段说明或结果样本 | **8 → 4** 核对服务商。移除密钥及不允许发送的业务信息。 |
| 联网检索 | 涉及公开资料的检索请求会发给搜索服务，可能额外计费 | 复核本次联网选项。`--no-deepseek-search` 只关闭本次 DeepSeek 检索，模型和 FOFA 仍可联网。 |
| 存活检测、获取网站图标或扫描 | 可能直接访问目标或图标来源站点 | 只查索引时，确认 **8 → 7 → 3** 中存活检测已关闭，跳过网站图标获取，扫描选 **N**。 |

**临时关闭存活检测。** 如果偏好中已开启，向导在适用的查询前会询问是否沿用。选 **N** 仅关闭本次检测，按 **Esc** 取消本次任务。显式命令行选项仍按原路径执行。

**保存与分享。** 在 **8 → 7 → 2** 核对默认导出目录。HTML 筛选仅改变当前视图，文件中仍保留隐藏行。只需发送部分记录时，请先[导出并检查可见行](#reports)。

### 推荐：打开向导，不用先记参数

```bash
fofamap
```


1. 用方向键选择 **资产搜索**，回车确认。
2. 输入授权范围内的 FOFA 表达式，无需外层引号。例如 `domain="example.com"`；替换为自己的授权范围。
3. **本次返回字段**选 **使用默认固定字段**（也可选智能选择）。随后的 **是否调整本次页数、历史数据和导出选项**先选 **N**，沿用初始化时的默认页数；只取 1 页时选 **Y**，把**本次最多查询页数**填 `1`。若询问存活检测，先选 **N**，再对 Nuclei 扫描选 **N**。
4. 等待结果表。页数控制取几页，每页条数跟随当前配置；想把第一次请求明确限制为最多 3 条，用下面的命令。

方向键选择，回车确认，Esc 返回。首次操作前，请在「设置与维护 → 使用偏好」核对已保存的页数和主动连接开关。图中为全新安装时的默认值。

![macOS 中文使用偏好，主动连接目标已关闭](https://raw.githubusercontent.com/asaotomo/FofaMap/0a3c8fdfb7956d37b40c0f59b4a9a88e695870a3/docs/assets/readme/2.0.3/zh/preferences.png)

### 也可以复制命令：只取 3 条，不扫描

下面是一个限定数量的查询示例。运行前请将示例域名换成自己有权复核的域名。命令无需模型，限制 1 页、每页 3 条、最多 3 条，关闭存活检测和自动保存。

```bash
fofamap -q 'domain="example.com"' -f host,ip,port,protocol,title \
  --size 3 --pages 1 --max-records 3 \
  --no-check-alive --no-full --no-save
```

对照 FOFA 返回的匹配总量和本次实际取回的行数。上面的命令最多取回 3 行。不同主机名或协议可能共用同一 IP，合并前须核对服务。

逐项读懂命令：`-q` 后是“找什么”；`-f` 后是“返回哪些字段”；`--size 3` 是每页条数；`--pages 1` 是本次页数上限；`--max-records 3` 是本次总上限；`--no-save` 关闭这次查询的自动明细保存。FOFA 仍可能扣除额度。

Windows 新手优先使用上面的向导，避免 CMD / PowerShell 对引号的不同处理。以上命令的引号写法适用于 macOS/Linux；Windows 引号排错见 [安装指南](INSTALL_WINDOWS.md)。

**到这里已经能开始使用了。** 下一步：需要文件就看[导出](#exports)，需要一句话调查就看[AI 助手](#agent)，想在现有 AI 工具里用就看[MCP / Skill](#mcp)。

<a id="choose"></a>

## 4. 使用方式与菜单

| 你想做什么                            | 用哪个入口                  |    FOFA Key   |           额外模型           |
| -------------------------------- | ---------------------- | :-----------: | :----------------------: |
| 已知语法，找资产、看画像、统计、导出               | CLI / 交互向导             |       需要      |            不需要           |
| 一句话描述，让工具规划和写总结                  | 本地 `-ai` Agent         |       需要      |          需要配置模型          |
| 在 Codex / Cursor / Claude 等对话里使用 | MCP + Skill            |       需要      |          通常用宿主模型         |
| 定时重复测绘、比较快照                      | schedule + 独立 worker   |       需要      | 固定查询且 analyze=false 时不需要 |
| 供其他程序调用                          | REST API               |       需要      |      只有 Agent 接口才需要      |
| 主动扫描                             | 上述入口 + Nuclei + 精确方案审批 | 从 FOFA 取目标时需要 |        本地确定性扫描不需要        |

**索引、存活检测与扫描分别控制。** FOFA 提供索引记录。`--check-alive` 会主动连接目标进行 HTTP 或 TCP 检测。`-n` 会进入 Nuclei 扫描审批。扫描选 **N** 后，存活检测仍沿用当前设置。上面的入门命令使用 `--no-check-alive`，并省略 `-n`。

### 首页与设置菜单

运行 `fofamap`，用 **↑ ↓** 或数字定位，按 **Enter** 确认。带 `›` 的选项会打开子菜单。按 **Esc** 或选 `0` 回到上一级，光标会留在刚才的入口。在主菜单执行这两个操作会退出。

| 想做什么 | 从主菜单进入 |
| --- | --- |
| 打开查询工具 | `1` AI 任务助手、`2` 资产搜索、`3` 主机详情、`4` 分布统计、`5` 更多查询方式 |
| 管理计划任务或查阅字段说明 | `6` 计划任务、`7` 查询参考 |
| 查看或修改账号 | `8` 设置与维护 → `1` 账号状态或 `2` 修改账号与密钥 |
| 查看或配置模型 | `8` 设置与维护 → `3` 模型状态或 `4` AI 模型配置 |
| 切换语言或调整默认字段 | `8` 设置与维护 → `5` 界面语言或 `6` 默认返回字段 |
| 单独修改查询、导出或检测设置 | `8` 设置与维护 → `7` 使用偏好 → `1` 查询默认值、`2` 导出设置或 `3` 检测偏好 |
| 重新配置或检查更新 | `8` 设置与维护 → `8` 配置向导与更新 |

例如，只改导出格式时，依次按 `8 ↵`、`7 ↵`、`2 ↵`。已配置账号时，打开菜单无需等待联网验证。查看账号状态或执行查询时才会连接 FOFA。

在「计划任务」中，`4` 暂停后续执行，当前轮会继续。选 `6` 停止任务或 `d` 删除任务时，还需选择任务并再次确认，默认选「否」。删除后保留历史报告。

### 随时切换界面语言

打开 **设置与维护 → 界面语言 / Language**，选择中文或 English，保存后立即生效并沿用到下次启动，无需重填账号或模型。

```bash
fofamap
```


<a id="query-language"></a>

## 5. 逐步学会 FOFA 查询

**查询字段与返回字段不是同一份目录。** `domain="baidu.com"` 是条件；`-f host,ip,port` 是结果列。`product.version` 可以是查询条件，但不是 Stats 维度；`sdk_hash` 等语法字段也不一定能作为返回列。

| 写法 | 含义 | 示例 |
|---|---|---|
| `=` / `==` / `!=` | 匹配 / 完全匹配 / 排除 | `domain=="baidu.com"` |
| `&&` / `\|\|` / `()` | 与 / 或 / 分组 | `(port=80 \|\| port=443) && country="CN"` |
| `domain` / `host` / `ip` | 域名 / 主机 / IP 或网段 | `ip="192.0.2.0/24"`（仅语法示意） |
| `title` / `header` / `body` | 页面线索 | `title="Bing"` |
| `app` / `product` | 官方指纹 / 产品标签 | 先查 rules，不猜 app 名 |
| `country` / `region` / `city` | 国家 / 省区 / 城市 | `country="CN" && city="Shanghai"` |
| `status_code` | 索引中的 HTTP 状态 | `status_code=200` 或 `status_code="200"` |
| `after` / `before` | FOFA 更新时间 | `after="2026-11-01"`，不是首次发现 |
| `is_cloud` / `cert.is_valid` | 布尔字段 | `is_cloud=true` |

字符串用英文双引号。macOS/Linux 外层单引号可保护内部双引号；PowerShell 也建议外层单引号，并确认原生程序参数保留内部引号；不同 PowerShell 版本存在参数转义差异，遇到问题直接在交互向导中粘贴 FOFA 语句。不要把中文弯引号当双引号。`city` 使用英文名；`region` 在中国可用中文；`country` 可用国家代码。

### 查本地语法目录

不发 FOFA 请求。结构校验不能保证会员权限、app 名存在或服务器语义一定接受。

```bash
fofamap syntax
```


### 查返回字段和会员能力

不消耗 FOFA 额度。需要完整机器可读目录可使用对应 MCP 工具 `fofa_fields(section="all")`。

```bash
fofamap fields
```


<a id="smart-fields"></a>

### 如何让 AI 选择字段和页数？

打开 **AI 任务助手** 或 **资产搜索**，在 **本次返回字段** 选择模式。需要临时改页数时，在随后的 **是否调整本次页数、历史数据和导出选项** 选 **Y**，再填 **本次最多查询页数**；选 **N** 则沿用默认值。

- **智能选择** 使用本地规则按账号等级和任务挑选字段，保留当前页数上限（默认值或本次高级选项里的覆盖值）。普通搜索无需模型。可在 **设置与维护 → 默认返回字段** 设为默认。
- **AI 选择** 在已配置规划模型或默认模型时出现。它按本次需求和会员权限选列，并在上限内决定页数。任务助手沿用原需求。普通、批量和图标搜索可以补充一句话，例如“按城市整理前 150 条”。选列模型会收到这句描述、字段建议和限制，请勿填写密钥。留空时只提供本地建议和限制。
- **默认固定字段** 和 **手动指定** 保持原来的行为。AI 选择仅对本次生效。

例如每页 100 条、最多 5 页，要求前 150 条时会选择 2 页，最多保留 150 条。AI 任务的多条查询共用页数上限，批量搜索按每组查询应用同一方案。主机详情和统计聚合不使用这套表格分页规则。AI 任务请求中直接写“只要前 N 条 / 每页 N 条 / 最多 N 页”也会约束实际取回（即使未开启 AI 选列，且不会突破命令行上限）。

选完后终端会在执行前和最终结果中展示 **“本次字段与页数”** 面板：选择来源（AI 选择或本地回退）、实际返回字段及数量、最多页数、每页条数和本次记录上限；AI 校验失败回退本地规则时也会明确标出。Markdown / HTML 报告同样记录本次实际选择，MCP 结果在 `selection` 字段中返回。

程序会检查字段权限、列数、实际每页容量和页数。选择错误或首屏返回列错位时，模型收到校验反馈，最多修正两次。仍失败或选列模型不可用时改用本地规则。出数据后不重新选列，不因空结果、鉴权失败或额度不足重复查询。AI 任务的规划和总结仍需要可用模型。

```bash
fofamap
```


命令行用 `--smart-fields` 开启原有智能字段，`--no-smart-fields` 关闭。普通查询默认关闭，AI 任务默认开启。需要模型选择字段和页数时加 `--ai-fields`。普通搜索可同时加 `--field-intent "按城市整理前 150 条"`。固定字段用 `-f host,ip,port,title`，与 `--ai-fields` 分开使用。

<a id="recipes"></a>

## 6. 常用示例

### 产品搜索先查官方 app 名

ThinkPHP 例子只查本地规则库，不搜索全球资产。复制输出 query 后，再组合你有权限的范围条件。

```bash
fofamap rules --rule ThinkPHP
```


### 规则分类：先浏览，再按产品或分类查找

内置 **1909 条产品规则（覆盖 166 个官网分类）** 和 **5 条高危漏洞暴露面规则**。产品规则保留官网规则目录返回的原始查询表达式，并标注确认日期；未在当前目录样本中确认的旧映射会显示 `legacy`。高危漏洞规则可按名称或 CVE 查询，仅用于暴露面排查，不代表漏洞已确认；部分精确查询有会员等级要求（如 `product.version` 需商业版及以上），规则同时提供 `min_tier` 与 `fallback_query`，规则与静态规划保留通用资产盘点提示；漏洞智能体会优先使用公告版本区间与索引证据，不把通用回退当作精确结果。分类覆盖 Web、框架、数据库、OA/ERP/CRM、邮件、运维、云与容器、网络和安全设备、AI、工控、摄像头、打印机、存储、远程管理及行业系统。

[官网规则库](https://fofa.info/library) · [分类与规则明细](FOFA_RULES.md)。

```bash
fofamap rules --rule-categories
```


### 按工业控制分类查规则

只查看本地指纹名称与查询语句，不连接工控设备。按官网分类精确筛选，也可使用 `-k 产品名` 搜索名称和别名。

```bash
fofamap rules --rule-category 工业控制
```


### 按人工智能分类查规则

下面示例查看人工智能分类下的本地产品规则。搜索资产前先组合授权范围与数量上限；产品指纹只说明暴露面，不直接判定漏洞存在。

```bash
fofamap rules --rule-category 人工智能
```


MCP 的 `fofa_rules` 支持 `keyword`、`category` 与 `limit`（默认 50，最多 200）；`category_summary` 提供完整分类入口（含“高危漏洞”），`matched_count` 和 `has_more` 表示是否还有未展示项。`verified / verified_at` 表示规则与官网目录的确认状态及日期，`kind` 区分产品规则与高危漏洞暴露面规则。只读取匹配到的条目，不要把整库写入模型上下文；旧分类词“框架 / 中间件 / OA / 运维面板”等仍可搜索。

检索状态、来源标注和日期范围见[深度搜索与公告来源](#deep-search)。

### 组合域名和 HTTP 状态条件

把条件放到 FOFA 端执行，不等于新发 HTTP 请求验证状态。裸数字和双引号数字都支持。

```bash
fofamap -q 'domain="baidu.com" && status_code=200' -f host,port,status_code --size 3 --pages 1 --max-records 3 --no-check-alive --no-full --no-save
```


### 在已取回数据中筛选状态码和关键词

这里显式返回 `status_code`，再用 `-i 200` 和 `-k 百度` 做本地筛选。过滤发生在取回之后，原始抓取仍可能消耗额度。关闭存活检测时，`-i` 会自动补齐索引列 `status_code`，缺失值不匹配，也不会为补值主动连接目标。

```bash
fofamap -q 'domain="baidu.com"' -f host,port,status_code,title -i 200 -k 百度 --size 3 --pages 1 --max-records 3 --no-check-alive --no-full --no-save
```


### 可选：实际检查一个网站当前是否响应

仅在授权范围内启用存活检测。批量查询和 AI 任务会在本轮内复用同一完整地址的检测结果，下一轮定时任务会重新检查。同一主机串行处理，收到 HTTP 403、429 或 503 后，本轮不再访问该主机的其余地址，标为 `Deferred`。不改变请求身份或重试被拒绝的访问。

证书校验失败不等于 HTTP 不可达。探测先按正常证书校验请求；如果仅因证书校验失败，会在未验证证书的连接上重试一次并记录收到的 HTTP 响应，并在存活值后加 `*`（如 `200*`）与直接校验通过的状态区分。带 `*` 只说明有 HTTP 响应，**不代表证书有效**；`TLS` 表示忽略证书重试后握手或验证仍未完成。

| 结果 | 含义 |
|---|---|
| HTTP 状态码 / `200*` | 已收到 HTTP 响应。2xx 单独计为 HTTP 成功，429 同时计入限流；带 `*` 表示经过了忽略证书校验的重试，证书未验证 |
| `Open` | TCP 连接成功，应用是否正常仍需单独核实 |
| `Timeout` / `ConnErr` | 本轮超时或连接失败，不能据此认定服务下线 |
| `TLS` / `DNS` / `Error` | 握手或校验未完成、解析失败或其他错误，结果未定 |
| `Blocked` / `Deferred` / `N/A` | 本地策略拦截、暂停未测、不适用或地址无效。均不计入已测目标数 |

同时启用 `--check-alive` 和 `-i` 时，若有 `status_code` 列，先按索引值筛选，再检查符合条件的记录。没有该列时，按本轮的 `alive_status` 筛选。索引记录与当前响应可能不同。

这条命令会主动连接取回的一个 HTTP(S) 端点，与前面的纯索引查询不同。仅用于你有权限的范围。

```bash
fofamap -q 'domain="bing.com" && host="www.bing.com"' -f host,port --size 1 --pages 1 --max-records 1 --check-alive --no-save
```


### 查看单台主机的聚合画像

需要 Host API 权限。`--no-host-detail` 请求紧凑结果；去掉该参数会取每端口详情。域名可能解析/映射到共享 IP，画像中的所有端口不等于都属于该域名运营者。

```bash
fofamap -hq www.bing.com --no-host-detail --no-save
```


Host 聚合响应中的顶层 `domain` 关联域名、端口级 `update_time`、`products` 的 `product`/`company`/`category`/`level` 与硬件标记（`soft_hard_code` 或 `sort_hard_code`）都会保留并展示；`level` 会翻译为“4 · 支持层”等可读标签，详情表另列厂商/分类/分层/硬件。`detail=false` 紧凑模式没有逐端口行时，用顶层 `port`/`protocol`/`product`/`category` 数组生成概览并明确标注紧凑模式。关联域名只是 FOFA 索引线索，不等于归属。

未使用 AI 的 `-hq` 也会自动生成主机画像的 Markdown（README）、HTML 和 Excel 报告。主机存活探测开启时（`--check-alive`、配置默认或向导选择），`-hq` 与 AI 选择的主机画像模式也会对画像返回的每个端口做本地存活探测。HTTP/HTTPS 等 Web 协议走 HTTP 请求，其他协议走 TCP，UDP 或无法探测的条目标为 `N/A`。结果写入每个端口的 `alive_status`，终端、Markdown、HTML 与机器输出增加“存活”列：**有响应的端口排在超时、连接失败等之前，同组按端口号升序**；“存活”列按 1xx–5xx、Open、超时、错误、暂停/不适用、拦截等状态独立着色，规则与资产表一致。`*` 表示忽略证书校验重试后得到 HTTP 响应，不代表证书有效；超时或连接失败不能证明端口已关闭。存活探测只是本地观察，不等同于漏洞或授权结论。关闭存活探测时不会主动连接目标，画像保持 FOFA 索引原样。

### 统计端口和协议分布

需要 Stats API 权限。取回的是上游桶，不能当成全量资产清单。某维度可能没有桶；空桶不是网络上没有这种协议。

```bash
fofamap -cq 'domain="baidu.com"' -f port,protocol --size 5 --no-save
```


非 AI 的 `-cq` 同样自动生成统计聚合的 Markdown（README）、HTML 和 Excel 报告。Stats 允许维度：`protocol, domain, port, title, os, server, country, asn, org, asset_type, fidv2, icp`。官方公开契约按每维前 5 名理解；`--size` 不保证能突破上游限制。`product` 不支持统计聚合。

使用 AI 入口时，像“查询全球 redis 分布情况”这样没有指定维度的宽泛需求，规划模型会选择 3–5 个互补的允许维度（例如国家、组织、端口、协议、服务）合并到一次统计请求；若用户明确只要某一个维度，则保持收敛。这里“全球”是范围描述，不强制只看国家维度；若用户要求“全部维度”，AI 可选择全部 12 个官方统计维度（不再有人为的 5 个上限）。直接 `-cq` 时可通过 `-f country,org,port` 显式指定多个维度。FOFA 的 `country` 桶实际返回键名为 `countries`，程序会统一成 `country` 后按界面语言显示：中文为“国家 / 国家分布”，英文为“Country / Countries”，不会在中文界面直接显示原始复数键。

### 计算网站图标哈希并反查

会访问你指定网站的图标/HTML，再用 MurmurHash3 结果查询 FOFA。不是只查询 FOFA。相同图标是指纹线索，不是同组织归属证明。

```bash
fofamap -ico https://www.bing.com --size 3 --pages 1 --max-records 3 --no-check-alive --no-full --no-save
```


已有图标文件可用 `--icon-file` 代替 `-ico`，上限 4 MiB；不要把对任意 URL 的自动访问当成纯离线计算。

### 按文件批量查询

仓库自带 [examples/queries.txt](../examples/queries.txt)，每行一个明确域名。`--batch-group-size 1` 保持两条查询分开执行；每条最多 3 条，因此合计最多 6 条。

```bash
fofamap -bq examples/queries.txt --batch-group-size 1 --size 3 --pages 1 --max-records 3 --no-check-alive --no-full --no-save
```


默认分组大小 100，可把同类 IP/域名合并为 OR 查询；去重键、返回字段和每组预算仍需明确。空行和注释处理以实际解析器为准，初次使用建议每行只放查询语句。

<a id="exports"></a>

## 7. 保存和交付查询结果

先用小预算确认字段，再导出。下面三种命令都实际查询相同范围、每次最多 3 行，并写出文件。`-o` 指定完整文件名；`--outdir` 只指定默认目录。运行后可按输出路径打开文件核对。

### 导出 CSV

适合 Excel、数据平台和轻量脚本。

```bash
fofamap -q 'domain="baidu.com"' -f host,ip,port,title --size 3 --pages 1 --max-records 3 --no-check-alive --export-format csv --save -o results/readme-demo/inventory.csv
```

CSV 中来自站点的标题、Banner、正文等字符串属于不可信内容。导出会对以 `=`、`+`、`-`、`@`、Tab 或回车开头（含前导空白后跟这些字符）的单元格加前导单引号，防止 Excel/WPS 把外部内容当公式执行；JSONL 保留原值，XLSX 以文本单元格写入。


### 导出 JSONL

每行一个 JSON 对象，适合流式处理；文件中的实际结构以导出内容为准。

```bash
fofamap -q 'domain="baidu.com"' -f host,ip,port,title --size 3 --pages 1 --max-records 3 --no-check-alive --export-format jsonl --save -o results/readme-demo/inventory.jsonl
```


### 导出 XLSX

可直接用 Excel / WPS 打开，保留表头。AI 任务导出 XLSX（以及同一次任务的 CSV/JSONL）时，如果运行记录带有归属证据等级，会追加 `置信度` 列（英文报告为 `Confidence`），值沿用终端的 高 / 中 / 待验证 / 候选，缺失等级显示“未分级”；HTML 资产表、页面上的“导出 CSV”和 Markdown 资产表使用同一列名与取值。该列只表示证据强度，不是归属或漏洞结论。没有等级的普通 FOFA 查询导出不会添加空列。

```bash
fofamap -q 'domain="baidu.com"' -f host,ip,port,title --size 3 --pages 1 --max-records 3 --no-check-alive --export-format xlsx --save -o results/readme-demo/inventory.xlsx
```


### 把稳定 JSON 交给其他程序

`--json` 关闭装饰性横幅，便于管道和解析。一次可能输出多页 JSON 文档，不要默认整段都是一个 JSON 数组；需要逐行处理时选 `--output-format jsonl` 或 JSONL 文件导出。

```bash
fofamap -q 'domain="baidu.com"' -f host,ip,port --size 1 --pages 1 --max-records 1 --no-save --json
```


<a id="pagination"></a>

## 8. 查询更多数据前，先看分页和额度

| 项目 | 解释 |
|---|---|
| `size` | 每页条数，不是总条数 |
| `pages` / `max_pages` | 单次最多取几页 |
| `max_records` | 单次总条数上限；跨计划查询如何累计以入口契约为准 |
| `total` / population | FOFA 说有多少匹配，不是实际取回数量 |
| `records_fetched` | 原始取回行数；移除重复行后仍可能计费 |
| `records_returned` | 真正交给你的结果行数 |
| `duplicates_removed` | 当前链路识别并移除的重复行 |
| `reported_consumed_fpoint` | API 实际报告的 F 点；缺失时为 null，不瞎填 0 |

CLI / export 的上限可到 1,000,000 条，但别一开始就用满。MCP 对话搜索上限 **1,000 条 / 20 页**；大清单用 `fofa_export`。`body` 限制有效页大小至 500，`cert/banner/header` 至 2,000。返回一页少于请求数，不一定表示全量取完。

### 真实取两页：每页 2 条，总上限 4 条

同一查询显示两个实际页，检查页号、返回行与总量。达到 cap 后会停止，不自动抓取无限页。

```bash
fofamap -q 'domain="baidu.com"' -f host,ip,port --size 2 --pages 2 --max-records 4 --no-check-alive --no-save
```


FOFA 游标不是稳定快照。`fofa_search_next` 必须立即使用同一查询、字段和 size；过期错误 `40070` 返回 `cursor_expired / restart_search`。重新开始查询不能冒充“下一页”。跨进程、重启、未知游标链的去重需要下游存储再次保证。

`observe_cost=true` 在 MCP 搜索前后各读取一次账户，增加两次请求。余额不变可能是免费池、延迟、缓存或并发；不能据此证明零费用。FOFA 点数与模型 Token 分开统计。`cost_budget` 只能在已报告消耗达到预算后停止后续页，不能保证单页扣费前的硬货币封顶。

<a id="agent"></a>

## 9. 用 AI 把需求变成调查与报告

### AI 选择查询工具

开启联网后，AI 可按任务需要补充主体和官网证据；机构名中的地名不自动成为地域范围。多策略查询按实际策略数量选择总页数，给互补策略保留初始页；用户明确的硬上限仍生效。未执行策略会标为覆盖缺口。终端与 HTML 按置信度区分字体颜色，并保留等级文字。结果默认按最终置信度由高到低排序（高 → 中 → 待验证 → 候选，未分级排在最后）；终端、HTML、Markdown、导出与 MCP 预览顺序一致。HTML 点击“证据”列首次即按高到低；按其他列排序时同值行按置信度高到低作为次序。置信度相同时，有 HTTP 响应（含带 `*` 的证书未验证响应）或 TCP `Open` 的存活记录排在超时、连接失败等之前。其余条件相同时保持发现顺序。整行文字继续按置信度配色；“存活”列另按响应类别着色：2xx、3xx、4xx、5xx、Open、超时、探测失败、暂停/不适用、已拦截分别使用协调的柔和色，并保留文字，不以颜色单独表达含义。HTML 的“存活”列首次点击按存活优先。

只输入官网名称也可以：例如“查询和百度官网icon类似的全网资产”。开启联网后，AI 提取来源网站、检索并核验官网 URL，再取图标、计算 Hash 并反查；这套流程没有固定品牌域名表。来源网站不限制结果域名，“合肥443端口，排除80端口”等范围继续生效。图标匹配按相同 MurmurHash3 候选展示，不表示视觉相似或相同归属。导出的 JSON、Markdown 和 HTML 保留官网来源与引用证据；MCP 对应参数为 `fofa_icon_search(scope_query=...)`。

如果自动抓取因目标站点 TLS/网络问题失败，或用户已经知道 Hash，可改用 MCP 工具 `fofa_icon_hash_search`。它必须且只能传入以下二选一：`icon_hash`（32 位有符号整数，或 `icon_hash="..."` 表达式）或 `icon_file`（本地图标文件，最大 4 MiB）。前一种完全不访问目标站点，后一种只在本地计算后发起 FOFA 搜索；`scope_query`、`fields`、`size` 与普通图标反查一致，非法范围会在读取本地文件或消耗查询额度前拒绝。它仍只提供相同指纹候选，不证明归属或视觉相似。

手动输入也接受最多 8 位的 `0x` 十六进制数。`icon_source` 保留输入和有符号 32 位结果。文件模式只返回文件名、SHA-256、规范化哈希和可能的格式警告。通过 `FOFAMAP_ICON_ROOTS` 指定可信目录，Unix 用冒号分隔，Windows 用分号分隔。留空拒绝所有文件。未设置时 stdio 沿用本机权限，内置 HTTP/SSE 启动器默认禁用本地文件。

**本地写入恢复**　需要恢复保护时，在新任务的 `fofa_export` 请求中设 `request.local_checkpoint=true`。默认关闭。启用后先逐页写入输出目录的隐藏文件 `.local-<任务ID>.pages`，再生成 JSONL、CSV 或 XLSX。该文件含原始记录，需为它和目标文件预留空间并限制目录访问。任务成功后自动清理。

在 `fofa_job_status` 中查看 `data.error` 和 `data.result.checkpoint` 的 `rows`、`pages`、`sha256`、`sealed`。仅当本次窗口已接收完毕且本地文件还在时才能恢复。接收中途断连会保留计数和错误，清理未完成的数据。进程异常退出可能留下未封存的文件，确认原进程已停止后可手动清理。

若写入中断，调用 `fofa_export(recover_local_job_id="原任务ID", budget_id="原预算ID")`，原任务未用共享预算时省略 `budget_id`。不传 `request`。该调用等待本地重建完成并返回新的任务 ID 和 `artifact_path`，原任务保留中断记录。原预算可以已耗尽，但不能过期或替换。不会联网或扣费。原用量见 `result.usage`，新增请求数为 `result.additional_requests=0`。重建会从头读取已封存的记录，校验行数与 SHA-256 后一次性发布，保留原有重复行。恢复失败时不覆盖已有文件，保留封存数据以供重试。如决定放弃恢复，可在确认任务已停止后删除对应隐藏文件。

**断点续采**　当导出已完成但仍有剩余量，且因 `max_pages` 或 `max_records` 到达显式上限而停止（也包含游标提前空页已耗尽最后一页预算的情形）时，`result.continuation` 会返回 `available=true`、`next_start_page`、`skip_rows_in_page`、`next_row_offset` 和 `resume_token`；同一份续采信息也写入 `result.coverage` 的 `next_start_page`、`resume_skip_rows`、`resume_token` 与 `resume_available`。调用 `fofa_export_resume(resume_token="...")`，或直接传 `fofa_export_resume(job_id="已完成的分段任务ID")`；两者同时传入时必须指向同一任务。原查询、字段、`full`、页大小、去重模式和起始偏移由原任务固定，续采参数不能改写它们。`max_pages` 和 `max_records` 省略时继承原任务声明值，只有显式传入才会为本次分段调整；原任务用过 `budget_id` 时必须原样传回，续采继续从同一共享预算逐页预扣，不能省略、替换、重置或绕过。每次续采创建新任务并在新的 `export-<新任务ID>` 目录写入分段产物，不覆盖原分段。

续采用 `next_start_page` 加 `skip_rows_in_page` 从精确页内偏移继续；例如 `max_records=250`、页大小 100 时，会从第 3 页跳过已取的前 50 条。完成后再次查看 `result.continuation`，可继续用新分段的 `resume_token` 或 `job_id` 取下一段，直到 `remaining_estimate=0`。若报告总量在两次调用之间改变，续采会拒绝发布新分段，应重新开始导出。显式 `cursor`、`continuous` 模式或非空 `dedupe_by` 不提供这种基于编号页偏移的续采。每段的 `unique_jsonl` 只在该段内去重；资产台账应合并所有分段的原始文件后按同样的完整键再次去重，不能把各段 `unique_assets` 直接相加当作全局唯一资产数。续采凭据绑定原任务、绝对行偏移、页大小和预算摘要，服务端还会与任务中保存的凭据核对；被篡改或属于其他任务的凭据会被拒绝。

**导出回执**　运行时查看 `fofa_job_status` 的 `data.result.progress`。百分比按本次窗口估算，包含重试的请求次数与收到的页数分开记录。`budget_used` 是本任务的共享预算预扣量，实际计费看上游回执。发生 `transport_error` 时先核对用量再重试。

**资产盘点建议**　需要台账时开启 `request.unique_jsonl=true`，从 `result.unique_artifact_path` 读取每个完整键的首条记录。原文件 `artifact_path` 用于核对重复行与缺键行。若没有完整键，先检查原文件中的缺失字段。

完成后 `raw_rows` 是实际写入的记录数，遵守显式 `dedupe_by`。`unique_assets` 只统计完整的 host、ip、port、protocol 组合。原始行数等于唯一键数、重复行数和缺键行数之和。设置 `request.unique_jsonl=true` 同时生成 `assets.unique.jsonl` 和 `manifest.json`，每个完整键取首条。缺键记录仅保留在原文件。计数相等不能证明快照完整。

`-q` 默认是**手工 FOFA 查询模式**：只按输入的 FOFA 表达式执行，不调用模型；非表达式文本不会自动触发 AI。只有显式使用 `-ai`，或在 `-q` 上搭配 `--ai-fields` 时，模型才先输出结构化工具计划，再由本地代码检查参数、账号权限、查询语法和全部用户条件。工具选择来自模型判断；正则与语法解析只用于校验和条件保留。模型可选择普通查询、单主机聚合、统计聚合、图标 Hash 反查、内联/文件批量查询或多步组合；漏洞发现交给公告、精确规划和消息推断完整流程。

在显式 AI 模式下，无权限、统计维度错误、目标不在原始需求中或查询仍是自然语言时，会把校验反馈交给 AI 修正一次；没有有效计划则停止并说明，不由本地规则猜一个动作后提交。普通模式下的工具规划与最终 AI 分析分开，不改变存活、联网搜索、导出和扫描设置。

例如给出“查询与这个网站图标 Hash 相同的资产”并附图标来源 URL，AI 可选择图标查询工具，实际获取图标并计算 Hash。来源 URL 仅用于取图标；用户指定的地区、端口、协议、排除或域名范围继续限定结果。用户已提供数值 Hash 时，可以直接查询；Hash 类型不明确时应先澄清。

统计维度与返回字段分开处理；“端口和协议分布”不会再当成未翻译的端口过滤。批量输入逐项保留，所有资产查询共用记录与页数上限；达到上限时明确标注剩余步骤未执行。多步骤导出避免相互覆盖。导出目录中的 `tool-plan.json` 保存模型选择、条件、实际编译语句和预算使用。AI 选列还会单独显示选择结果。关闭 AI 选择且输入明确 FOFA 表达式时保留直接查询路径。


<a id="deep-search"></a>

### 深度搜索与公告来源

规划模型使用 DeepSeek 官方 API 时，AI 任务助手会显示联网选项，默认沿用已保存的设置。命令行可通过 `--deepseek-search` 或 `--no-deepseek-search` 覆盖本次选择。MCP 委托 FofaMap 模型运行或调用 REST 的 `/v1/agent/runs` 时，`web_search` 只影响当前任务。

**规划前资料补全。** 开启联网搜索时，任务规划会先由 AI 判断是否需要外部公开资料并给出检索问题；如有需要，会在最终 FOFA 查询策略生成前进行多轮有界检索。每轮从公开来源抽取仅带原文依据的主体、别名、官网/域名等物料，再由 AI 根据缺失项决定是否继续检索；资料足够或达到检索预算后，才用完整物料生成最终查询策略（并对未覆盖的已核实主体补充查询）。结果写入 `public_research`（摘要、实体、来源、轮次与停止原因）并显示在报告“公开资料收集”中。该能力适用于组织集团、产品/服务、官网等不同需求，不按固定公司或“母公司/分公司”字样触发，也不限制为只检索一次；关闭联网或模型不支持时跳过。

**查看执行记录。** 需求解析、联网判断、检索结果和任务结论共用同一条时间线。运行中显示最近 8 步，结束后保留带时间和编号的完整记录。MCP 可通过 `fofa_job_status` 查看最近步骤。

| 界面信息 | 如何解读 |
| --- | --- |
| 公告与背景检索 | 按需调用 [DeepSeek Search](https://api-docs.deepseek.com/zh-cn/guides/search/)。漏洞资产发现可追加公开语句检索；精确规划最多为 5 个漏洞各追加 2 次逐项公告检索，单次 12 秒。搜索和模型调用可能计费。对一般报告，模型会判断补充近期动态是否有用。 |
| 来源筛选 | 最多列出 5 条来自指定机构、漏洞数据库、厂商或安全媒体的参考资料。发布日期由搜索服务提供，可通过原文链接复核。 |
| 仅找到媒体报道 | 未获得符合条件的官方公告或数据库记录。请继续核对发布方的说明。 |
| 没有近期来源、没有匹配来源或请求失败 | 三种情况会分别标明。不能据此认定资产不受影响。 |
| 查询来源 | 策略表标明每项资产查询的来源。联网找到的公开资料随报告提供，供核对产品背景和版本信息。 |

“最新”和未指定时段的产品背景检索默认使用最近 30 个自然日。“今天”“本周”“本月”“近 7 天”等按东八区日期计算。指定时间范围时会排除缺少发布日期或日期在未来的条目。安全公告检索优先使用识别到的公开编号或常见软件名称，否则标明检索的是通用安全资讯。产品背景检索需要可识别的公开产品名称。

**按漏洞需求发现资产**　输入“查询最新合肥的 PHP 超高危漏洞暴露资产”，助手会把产品 PHP、严重程度 critical、地区合肥分别处理。联网时从经过站点、日期与主题筛选的一手公告中提取漏洞编号，并核对产品与严重程度；本地规则可直接关联 PHP2Shell，无需用户先提供漏洞名称。长版本查询由程序直接装配。合肥转换为 `city="Hefei"`，整个规则表达式与 `country="CN"` 一起取交集，避免 OR 分支绕过地区。显式的域名、IP、组织等查询条件也会保留。

资产发现中的“最新”会结合最近公告与本地快照；明确日期范围限制公告发布日期，`verified_at` 仅为核对日期。联网关闭或检索失败时可使用本地规则并标明快照。已取得最新公告但提取失败时停止，不把旧规则当作最新结果。`vulnerability_context` 保存产品、严重程度、编号、来源、日期、筛选依据和范围语句，供 JSON、MCP 和 REST 核对。产品识别不限于 PHP；本地名单之外的公开组件可由模型提取原文名称，再检索公开来源。

**复用公开语句，不依赖本地收录。** 助手还会按公开产品与漏洞编号搜索 FOFA 查询语句。官方专题、安全媒体、独立博客等公开 HTTPS 文章都可提供候选，完整表达式通过语法、关联产品/漏洞编号和日期检查后可以直接组合使用。不会从残缺语句中截取一个更宽泛的有效前缀。`query_origin="published"`、`original_query`、`query_source_url`、`source_kind` 保存引用依据；漏洞公告与查询文章不同时保留两个出处。第三方查询标为适用性待核实，不声称已验证漏洞。

**用户条件是执行约束。** 比如“合肥 PHP 超高危漏洞资产，端口 443 或 8443，Nginx 组件，仅 HTTPS，排除 80 端口，标题包含‘管理’，状态码 200”，会把整个漏洞表达式与这些要求取交集。AI 读取完整需求及其工具上下文后生成结构化约束（字段、运算符、值、any/all 关系、原文依据）；本地不用城市、省份、端口或组件关键词表推断语义，只核对依据是否在原文中、值格式与目录匹配、FOFA 语法、账号版本权限并计算交集。统计/展示维度、记录上限、扫描授权、图标来源 URL 和批量查询字面量不作为过滤条件。不同字段的约束以 AND 组合；同一字段的多个候选值按 AI 标注的 any/all 组合，例如“致远或泛微 OA”是候选并集而非要求同一资产同时命中两者。JSON/MCP/REST 中的 `query_constraints` 保存 AI 生成且通过校验的约束；每个初始、修复和反思补充查询执行前都会重新附加约束。约束校验失败时会把具体原因和上一版约束反馈给 AI 重新生成（同一约束最多 3 次提取尝试）；重新生成的约束仍必须通过本地校验。AI 未返回可校验的约束、存在无法表达的要求、超出语法长度或账号不能使用指定版本条件时返回 `query_constraints_unverified`，不会先删条件再执行。

**按公告和账号能力生成精确方案。** AI 从绑定到具体编号的官方公告提取版本区间、组件和适用条件，每项条件必须能在同一来源中找到原文依据。程序编译结构化数据，不直接执行模型自拟语法。有商业版版本字段权限时使用枚举条件并复核数值；否则采用响应头/横幅中的产品版本信号预筛，再进行本地数值范围核验。内部证据列计入账号字段上限，字段重试必须保留；除非用户要求显示，不加入输出列。未知版本、已修复版本、矛盾版本不计入保留结果；原始取回数仍受用户记录预算限制。

`precision_plan` 保存版本区间、组件、未观测的前置条件和出处，`plan_alternatives` 保存权限选择，`verification_counts` 保存实际核验结果。认证、字符集、模块开关、补丁回移等不能仅凭被动指纹证明，必须在资产台账中复核。索引预筛总量不是受影响资产总数；覆盖可能限于公告明确分支。精确方案不可执行时会继续尝试下面的消息推断，不退回全部组件资产。公开语句关联到官方公告时也会复核适用性并补充精确条件，拒绝相邻漏洞或无关面板的语句。零命中不会扩大地区或删除条件。

**AI 根据消息推测生成。** 来源筛选为零、缺少本地规则、CVE、现成查询或数值修复版本时，不再直接结束。助手最多补充两次公开消息检索，AI 根据实际取得的消息推导产品别名、受影响模块、路径或内容指纹，组合“产品身份 AND 区分性线索”的被动查询。每个线索需有同源原文依据；编号、严重程度和日期绑定到该漏洞条目。支持厂商 PSIRT、CNVD、CNNVD；没有公开编号时用 `REF-...` 关联来源，明确不是公开漏洞编号。消息全文不作为指令执行。

推断结果使用 `query_origin=ai_inferred`、`scope_basis=source_inferred`、`strategy=hypothesis`，`message_inference` 保存阶段结果。报告明确标注推断、未验证适用性，以及是否实际按资产版本过滤。只有数值版本方案通过核验时才使用 `verification_counts`；模块/内容关键词不证明模块已启用、接口可访问或漏洞成立。版本最高边界按原文保留包含关系，不递增版本号伪造修复版本。硬性用户版本/地域/端口/排除条件仍必须保留。没有任何可用消息或区分性线索时才返回 `vulnerability_knowledge_unavailable`。多查询的空结果会在用户页数预算内继续下一条，城市/国家等展示要求也会保留。


MCP 宿主选列时可给 `fofa_fields(section="selection")` 传 `query_count` 和 `verification_fields`。实际请求使用 `request_fields`，展示使用 `selection.fields`。宿主自行写报告时，`fofa_render_report` 接收 `advisory_review`、`vulnerability_context`、`query_constraints`、`verification_fields` 及查询级核验计数/版本，保留出处、未观测前置条件和用户范围。官方 CVE CNA 记录可补充搜索摘要缺失的版本表；不会向公共记录接口发送模型凭据。

**范围未核实（`scope_unverified`）**　仅要求核对带时间范围的公告时，仍只检索公开来源，不执行资产查询。其他要求精确版本的规则流程若无法保留所需条件，也会停止。返回字段中的城市仅决定显示哪些信息，查询中的 `city=` 才约束地区。

终端退出码为 `2`。MCP 任务状态为 `failed`，保留可用的公告信息，不生成资产报告。REST 的 `/v1/agent/runs` 可能返回 HTTP 200，请检查 `run.error.code`。这个状态不能按零条命中处理，也不应自动重试。请在已授权的资产台账中核对地区、版本和补丁。

搜索服务收到的是精简后的公开主题。模型判断和查询规划可能包含原始任务描述，请勿输入密钥或敏感信息。资产是否受影响需结合已安装版本和补丁状态核实。

### 自动获取模型和参数

在 **设置与维护 → AI 模型配置** 中选择提供商，或直接运行下面的命令。这个入口无需先配置 FOFA 账号。

```bash
fofamap models --configure
```

填写模型密钥，已有凭据可留空。向导会读取当前账号的模型目录。按名称筛选，回车接受推荐或保留当前选择，再确认自动参数即可。已有模型不会在后台自动更换。需要手动设置输出预算、思考档位或可选功能时，选 **调整参数和可选功能**。详见[模型目录与离线预设](MODEL_PRESETS_20261102.md)。

### 检查已配置模型

普通查询不需要模型；`-ai` 会用到规划、修复、反思和总结路由。模型留空时可能向服务端取模型列表；不要把“显示了配置”误当作“实际生成调用已成功”。

```bash
fofamap models
fofamap models --json
```


### 限定记录数的 AI 任务

这里明确域名、最多 2 条、不扩展、不扫描，并指定报告语言与文件路径。使用已配置模型和 FOFA，完成后同时生成 Markdown / HTML。

```bash
fofamap -ai '仅查询 domain="baidu.com" 的公开网站资产，最多2条，不扩展范围，不扫描。生成中文简报。' --size 2 --pages 1 --max-records 2 --no-check-alive --no-deepseek-search --no-save --report-lang zh --report-file results/readme-demo/report-zh.md
```


模型正文是建议，可能存在推断偏差；复核查询证据、缺口和数量。不要把“证据交叉印证”读成法律归属，或将“未见命中”写成没有漏洞。不同主机名即便同 IP，也应保留独立端点。

```mermaid
flowchart LR
  A["需求"] --> B["规划 + 语法校验"]
  B --> C["FOFA"]
  C --> D["去重 + 证据 + 反思"]
  D -->|必要时补查| C
  D --> E["Markdown / HTML"]
  D --> F{"明确请求扫描？"}
  F -->|是| G["精确方案 + 人工审批"]
  G --> H["Nuclei"]
```

### 产品暴露面复核：统计与最多 1 条样本

此示例按 Redis、合肥和更新时间条件先统计再查询。sample=true 明确为抽样；返回 usage。scan 块是 simulated，executed=false，不是实际 Nuclei 执行。

```bash
python scripts/readme_demo.py exposure --language zh --output results/readme-demo/exposure-zh
```


### 也可以在向导里描述 AI 任务

运行后用方向键选择功能，回车确认；Esc / Ctrl+C 返回上一层。例子与需求提示在一行，你的输入在下一行。“请描述需求”的中英文示例随机轮换，同一会话连续两次不重复，涵盖受限检索、区域/多产品、统计聚合、主机画像与存活探测、按官网名或 URL 图标反查、漏洞暴露排查。示例只作为提示，不触发固定执行计划。请根据自己的授权目标填写需求。

```bash
fofamap
```


<a id="reports"></a>

### 报告与输出文件

![在浏览器中打开中文示例资产报告，查看样本和置信度分级](https://raw.githubusercontent.com/asaotomo/FofaMap/0a3c8fdfb7956d37b40c0f59b4a9a88e695870a3/docs/assets/readme/2.0.3/zh/overview.png)

下载 HTML 文件后，用浏览器在本地打开即可，无需启动服务。[中文示例](../examples/reports/security-review.html)和[英文示例](../examples/reports/security-review.en.html)使用同一份虚构台账，把两个文件保存在同一目录即可切换语言。

| `--report-lang` | 以 `report` 为文件名时生成的文件 |
| --- | --- |
| `zh` | 中文 `report.md` 和 `report.html` |
| `en` | 英文 `report.md` 和 `report.html` |
| `both` | 中文 `report.md`、中文 `report.html`、英文 `report.en.html` |

指定 `.htm` 后缀时会保留该后缀。未指定报告语言时沿用界面语言。双语报告共用一次任务数据，无需再次调用模型。用户需求、原始字段值、来源标题和模型原文保留原语言。

统计聚合 `-cq` 与主机画像 `-hq` 即使没有使用 AI，在默认保存/报告开启时也会在运行目录生成 **`report_<时间>.md`（README）、`.html` 与 `.xlsx`** 三份报告；`--report-file name.md` 可指定路径并同时生成同名 HTML/Excel，`--no-save` 或 `--no-report` 可关闭自动落盘，`--outdir` 控制默认目录。AI 的统计/主机任务同样附带 Excel。

#### 从组织图谱查看对应资产

打开[离线示例](../examples/reports/security-review.html#relationships)的“关系图谱”。点击组织可展开域名，点击域名可查看该组的资产记录。全景只预览部分域名，翻页不改变节点计数。其他主体的记录不会累加到集团。用搜索框定位完整名称或域名，在大图上放大后可拖动空白处，点百分比复位。

**资产关系图谱**　切换到[浅色分支图](../examples/reports/security-review.html#map-orbit)，按域名、主机或记录查看报告中已有的数据。输入域名、主机、IP 或标题后按 Enter 定位。点击分支查看匹配依据，选择“查看原表”核对记录。颜色仅区分分支，连线不代表所有权。密集分支自动分页，右侧统计覆盖本表全部记录。

**全屏查看。** 点击图谱右上角的“全屏”，所有主体、域名分组和表内记录会在一张画布上展开，无需翻页。待归类记录单独成组。图谱仅包含报告中实际列出的行，抽样报告不会补入样本以外的记录。

- 滚动鼠标滚轮或双指捏合可连续缩放，拖动画布可平移。密集区域先显示点，放大后逐步显示名称和原始行号。
- 点击分支或选择搜索结果可聚焦对应位置。“适应全图”恢复全局视野，保留当前节点详情。“全局资产”可返回分组总览。
- 可随时收起或显示详情。浏览器不支持原生全屏时，图谱会铺满当前窗口。点击“退出全屏”或按 **Esc** 返回。打开资产表或主体资料也会退出全屏。

**MCP 和 Skill。** 宿主通过 `fofa_render_report` 生成报告时，可以在 `public_research.entities` 中提供已有且有出处的主体资料。报告会标注来源，生成时不会联网核验。若有图谱，宿主报告返回 `data.relationships_anchor`，委托任务完成后通过 `fofa_job_status` 返回 `data.result.report.relationships_anchor`。将该值附在对应 HTML 链接末尾即可定位。参见[参数和虚构样例](../agent-kit/skills/fofamap/references/report-map.md)。

选择“查看资产记录”会重置之前的关键词和置信度筛选，并把资产表限定在当前节点。可继续筛选和导出。点击“返回图谱”保留节点位置，“清除筛选”恢复全部记录。点击“查看主体资料”能核对原始关系说明和引用。

| 节点状态 | 如何解读 |
| --- | --- |
| 已关联 | 显示实际分配给该节点的表内记录数。 |
| 关联依据不足 | 节点与表内记录之间缺少可供比较的组织名或域名，无法判断是否匹配。 |
| 未匹配记录 | 有可比较的字段，但表内没有与该节点匹配的记录。 |
| 待人工复核 | 共享域名、主体重名或字段冲突导致部分记录无法唯一分配。 |

同一节点可以既有已关联行，也涉及待人工复核的行。两种数量分开显示，待复核行保留在“待归类”中，每行只计一次。节点状态只说明本报告的分组情况，不能用来判断置信度、确认资产所有权或断定该主体没有资产。虚线仅表示报告内的分组关系，无法证明直接控股。

- 已有主体资料时，按表内 `org` 与主体名称精确匹配。共享域名有明确一致的组织名时按组织分组。组织名没有对应主体时，再看 `domain` 能否唯一匹配资料列出的域名。域名比较忽略英文字母大小写。公司简称、相似名称和子域后缀不会自动归并。未匹配的表内行也保留在“待归类”中。
- 没有主体资料时，仅按表内已有组织名称分组。两者都没有或仅有主机画像、统计结果时，报告省略图谱。图谱不会新增联网请求。禁用脚本时可读分组清单，打印时另附清单。

#### 在 HTML 报告中复核和分享

1. **核对执行范围。** 摘要按已有记录展示执行策略数、已用页数、去重前记录数和对应上限。上限显示为“—”时，表示缺少该值。页数和条数无法直接换算为费用。计划执行比例不能代表资产覆盖率，未执行或未返回页面的部分缺少观测依据。请分开核对匹配总量、取回数量、去重结果和表内条数。
2. **追溯来源。** 分开看公告发布日期和检索时间，打开原文核实。置信度表示归属线索强弱，不能直接确认资产归属或漏洞。存活列仅说明本次响应情况。
3. **筛选资产。** 输入关键词，或选择一个置信度等级。两项同时使用时，只有都符合的行才显示。未分级表示缺少可用等级。核对可见行数，清除筛选可恢复所有行。筛选不改变汇总、图表或原始数据。
4. **调整顺序。** 点击列名排序，按住 Shift 再点击可增加排序列。同值行按置信度由高到低排列。恢复原顺序会回到初始排序，同一等级内有响应的记录优先，其余条件相同时保持发现顺序。
5. **核对导出。** 资产表的 CSV 只导出可见行。选择字段后，TXT 只导出可见行中该字段的去重值。没有匹配行时，两种导出按钮都会停用。分享前请打开导出文件核对内容，HTML 文件仍保留筛选前的全部内嵌记录。

#### 统计与主机报告

- **统计聚合** 的概览显示总量、维度、独立 IP 和独立 C 段。摘要列出各维度靠前的取值和占比，明细表标注没有返回数据的维度。
- **主机画像** 汇总端口、协议、产品及本地存活响应。查看检测范围和端口表中的状态说明后，再判断哪些条目需要复核。

MCP 报告工具默认沿用已保存的界面语言，可用 `report_language` 单次覆盖。修改默认语言后请重新连接 MCP 服务。宿主提交的 `result_count` 大于实际行数时，需提供 `sampled=true` 和 `sample_stop_reason` 说明抽样范围。

[离线 HTML 样例（虚构数据）](../examples/reports/security-review.html)

<a id="mcp"></a>

## 10. 在你的 AI 助手中使用 MCP / Skill

MCP 暴露确定性工具；Skill 告诉宿主模型如何选择工具、控制范围、处理错误和写报告。安装 Skill 不会替你配置 FOFA 账号，也不会自动允许扫描。宿主模型自己完成分析时，无需启用 `fofa_agent_run`；此时宿主 AI 负责从完整需求中提取用户约束，并把 `query_constraints` 传给 `fofa_render_report`，本地 MCP 不会从自然语言猜过滤条件。统计/展示维度、图标来源 URL 或官网、批量字面量、存活/扫描设置和记录页数上限都不是资产过滤条件；机构名作为搜索主体时也不自动变成 org/domain 过滤。

**让宿主 AI 选择表格字段与页数** 时，Skill 会先调用本地的 `fofa_fields(section="selection")`，只提供需求、会员等级和用户限制。宿主按 `data.constraints` 提交 `proposal`，收到 `retry` 时按 `data.feedback` 修正，将 `attempt` 从 1 递增至 3。单次查询可直接使用选定的额度。多次查询需传实际 `query_count`，把总页数和总记录数拆给各次调用。比如 5 个策略共 5 页、125 条，每页 25 条，每次最多 1 页、25 条。空页计入页数，重试也占用预算，任一额度耗尽即停止并说明未覆盖项。未启用共享预算保护时由宿主负责累计。专业级选列上限 10 个是本地策略，直接调用的实际权限以服务端为准。可传 `compact=true` 在 accepted/fallback 时省略 allowed_fields。校验步骤不访问 FOFA，也无需另配模型。详见[参数示例](../agent-kit/skills/fofamap/references/tool-catalog.md#language-and-fields)。

精简选列始终省略字段清单。propose/retry 阶段用 `compact=false` 获取 `data.constraints.allowed_fields` 和 `allowed_fields_id`。精简请求通过 `known_fields_id` 回传缓存 ID，仅在 `allowed_fields_unchanged=true` 时复用清单。其他限制和反馈以本次响应为准。

展示列填入 `proposal.fields`。核验专用的 `verification_fields` 只接受 header、banner、server、product.version，仍受账户权限限制。查看 `limit_review` 了解额度收缩原因。搜索和续页的 `preview_rows=0` 只隐藏明细，不减少请求或计费，省略的行不缓存。导出时 `window.row_ceiling` 是理论上限。文件写完不代表全量覆盖，请查看 `result.coverage.stop_reason` 和 `remaining_estimate`，空值表示无法估计。断连后先核对用量。历史关联应对照最新公告、年报和内部台账核实。

批量采集自动补齐：当首页游标在第 N 页提前返回空页，但此前总量稳定且已取原始行数仍是整页时，`FofaMap` 会在同一个 `max_pages` / `max_records` 上限内切换到编号页，从下一整页偏移自动继续，不需要手工再传 `page=6`。空游标也实际消耗一次请求/预算；达到页数或记录上限、总量变化、非整页偏移、显式调用 `fofa_search_next(cursor=...)` 或成本预算用尽时不会静默改道。发生自动补齐时 `result.coverage.cursor_page_fallback="numbered_after_empty"`，任务摘要也会注明；仍应结合 `remaining_estimate`、`whole_population` 和 `integrity` 判断是否完整。

共享预算保护可在选列时传 `create_budget=true` 启用。accepted/fallback 返回的 `budget_id` 有效一小时。调用 `fofa_search`、`fofa_search_next`、`fofa_export`、`fofa_export_resume` 和 `fofa_stats` 时均在顶层传同一 ID；原导出若使用预算，续采必须保留该 ID。每次尝试预扣 1 页和请求的行数，统计按每个维度的请求条数之和计算，包括重试和空页。余额见 `usage.budget_remaining`。导出中途超限时任务失败且不发布部分文件。遇到 `budget_stop` 时停止并核对历史用量。其他工具和未带 ID 的请求不受此保护。选列、搜索和续页默认建议传 `compact=true`，有后续游标时仍保留字段列表。

默认使用源码/状态目录中的本地 SQLite 账本 `fofamap-budget.sqlite3`，进程重启或共享同一状态目录的多个进程可继续扣减，原有效期不变。可用 `FOFAMAP_BUDGET_DB` 指定其他私有可写路径；设为 `memory`、`off`、`none`、`0` 或 `disabled` 时退回进程内内存账本。仅保存 ID 摘要、过期时间与剩余额度。存储故障时停止，游标缓存仍限当前进程。此预算控制请求量，不代表实际计费。

用户明确指定 FofaMap 自带的模型时，在 `fofa_agent_run` 传入 `use_fofamap_model=true`；需要模型选列和页数时再传入 `ai_fields=true`。模型的规划输出会生成带原文依据的 `constraints`，本地校验后随任务结果以 `query_constraints` 返回；请求中的“前 N 条 / 每页 N 条 / 最多 N 页”会进一步约束实际执行，但不会超过 MCP 的 `size`、`max_records`、`max_pages`，结果返回实际生效的 `page_size`、`max_records`、`max_pages`。`query_constraints_unverified` 表示重试后显式要求仍未被保留，错误信息会包含最后一次校验原因，应请用户补充明确条件，不能放宽查询。任务结果的 `selection` 会记录 AI 选列、页数与条数上限、来源和尝试次数。更新后重启已运行的 MCP 服务，并刷新已复制安装的 Skill。

可以把下面这一段任务交给具备终端和本机配置权限的 AI：

> 请按官方仓库 https://github.com/asaotomo/FofaMap 的 docs/AI_INSTALL.md，为当前宿主安装 MCP 和 Skill。确认下载版本，保留已有配置，使用绝对 Python/服务路径，不输出密钥。先做无额度自检，再向我确认授权范围与额度后仅查询 1 条，关闭存活检测；不要自动扫描。核验实际工具加载、版本和 Skill 哈希后再汇报完成。

### 查看支持的宿主

当前目标以 `fofamap integrate --list` 和[兼容矩阵](AGENT_INTEGRATIONS.md)为准。原生 MCP、Skill 与需桥接的能力分别列出；生成配置不等于宿主已加载。

```bash
fofamap integrate --list
```


| --agent | 安装支持与限制 |
|---|---|
| cursor / codex / claude / opencode | MCP + 原生 Skill；配置合并，不覆盖其他服务 |
| workbuddy / zcode | MCP + 原生 Skill；按各客户端的配置规则合并 |
| pi | 原生 Skill；导出 stdio 配置，MCP 需用户另选桥接扩展 |
| generic | 导出通用 stdio 配置和 Skill，按目标客户端官方方式接入 |
| dsh / deepseek-harness | 集成器写入 ~/.dsh/cordis.patch.yml。若桌面版已有 profiles/desktop 下的受管连接器，请保留配置，仅更新 Skill，避免重复注册。 |
| lmstudio | MCP + 官方 deeplink；Skill 是兼容目录，需宿主扩展加载 |
| openclaw | Codex-compatible plugin bundle；可用时走插件生命周期 |
| hermes | MCP + Skill，默认 untrusted |
| grok（gork 是别名） | Claude-compatible plugin 与原生 Skill |

### 在隔离项目目录实际安装一份集成

这个教程把 Cursor 项目配置写在 `results/readme-demo/host`，不改你的现有用户级宿主配置。日常使用时将 project-root 换成你真实项目；用户级安装可在理解路径后省略 `--scope project --project-root ...`。

```bash
fofamap integrate --agent cursor --scope project --project-root results/readme-demo/host
```


安装器固定当前 Python 和服务入口的绝对路径，支持的宿主写 cwd；重装保留已有 env/自定义 cwd/超时并备份配置。不要把旧裸命令 `fofamap-mcp` 导致的 PATH 问题误判为服务坏了。安装后重启或刷新对应宿主，再看实际工具列表。

### 核对已安装 Skill 是否过期

**已安装 Skill 的同步**　完整安装、修复和升级会检查用户目录及当前安装目录中已有的受管 Skill。快捷安装只检查当前项目。版本或逐文件 SHA-256 不一致时，先在 Skill 的父目录生成 `.fofamap-backup-*.zip`，再替换并复核。不会新建宿主集成或更改 MCP 启动配置。未受管目录、符号链接、较新版本、带额外文件的目录和标记为自定义导入的副本会跳过。其他项目目录请单独使用 `--check-stale` 核对。

只读比较版本标记和全部文件哈希；缺失、额外文件、同版本内容不一致也会返回非零退出。

```bash
fofamap integrate --agent cursor --scope project --project-root results/readme-demo/host --check-stale --json
```


### 导出、导入并验证 .skill

这三行是一个完整任务：导出本轮 Skill、导入同一隔离宿主目录、再次检查。导出不会覆盖已有同名文件，重复操作需先换一个文件名。

```bash
fofamap integrate --export-skill results/readme-demo/fofamap.skill
fofamap integrate --agent cursor --scope project --project-root results/readme-demo/host --import-skill results/readme-demo/fofamap.skill
fofamap integrate --agent cursor --scope project --project-root results/readme-demo/host --check-stale --json
```


### 真正握手检查版本、工具和源码

执行下方详细检查前，先激活项目虚拟环境，或将 `fofamap-mcp` 换成 macOS / Linux 的 `.venv/bin/fofamap-mcp` 或 Windows PowerShell 的 `.\.venv\Scripts\fofamap-mcp.exe`。不调用 FOFA 或模型。成功输出应有 `ok=true`、版本 2.0.3、37 个工具、实际协商协议、Python 路径、服务入口和指纹。期望值必须来自本次发行，不能从旧命令自身输出反推。

```bash
fofamap-mcp --check --expect-version 2.0.3 --expect-build-date 2026-12-29 --expect-source .
```


### 跑一次真实 MCP 查询流程

在源码目录运行的附带示例脚本会启动独立 stdio 服务，校验语法、查询最多 2 条、读取 usage；它显示真实调用链和实际数据，不输出凭据。

```bash
python scripts/readme_demo.py mcp --language zh --output results/readme-demo/mcp-zh
```


<a id="mcp-tools"></a>

### MCP 工具目录

| 分组 | 工具 |
|---|---|
| 本地目录 / 校验 | fofa_fields · fofa_syntax · fofa_rules · fofa_validate_query · fofa_inventory_quality |
| 资产测绘方法论 | fofa_mapping_plan · fofa_run_plan · fofa_surface_triage |
| 账户与被动情报 | fofa_account · fofa_search · fofa_search_next · fofa_host_profile · fofa_stats · fofa_icon_search · fofa_icon_hash_search · fofa_exposure_review |
| 报告、Agent 与后台任务 | fofa_render_report · fofa_agent_run · fofa_export · fofa_export_resume · fofa_job_status · fofa_job_cancel |
| 定时测绘（7 个） | fofa_schedule_create · fofa_schedule_update · fofa_schedule_list · fofa_schedule_history · fofa_schedule_set_enabled · fofa_schedule_stop · fofa_schedule_delete |
| 扫描准备与执行（8 个） | nuclei_capabilities · nuclei_guide · nuclei_templates · nuclei_recommend · nuclei_select_targets · nuclei_customize · nuclei_plan · nuclei_execute |

已有内部资产台账可用 [fofa_inventory_quality](../agent-kit/skills/fofamap/references/inventory-quality.md) 做离线质检。按内部编号统计重复记录、责任人冲突、来源缺失和过期日期。结果只含汇总和样例行号。FOFA 记录更新时间和内部复核时间应分开使用。

`fofa_mapping_plan` 离线把域名/URL/IP/网段/ASN/组织/证书/图标/规则种子转成按场景分阶段的查询计划（红队外网、蓝队盘点、应急范围、漏洞暴露面），不消耗额度；`fofa_run_plan` 直接生成同一份计划并由服务端在**一个共享页数/记录数预算**内顺序执行全部阶段：按计划顺序确定性地分配页数，跨阶段按端点去重并在记录中写入 `matched_stage_orders`，返回逐阶段查询/总量/状态/usage、覆盖缺口以及带本地研判的 `evidence` 汇总；默认每阶段一页，默认证据字段包含 `cert.subject.org`；`compact=true`（默认）精简 triage 细节，`compact=false` 返回完整 triage 说明。遇到鉴权/额度/限流/预算停止会保存已得结果并报告未执行阶段。各阶段 `total` 是该查询的匹配总量，可能重叠，不能相加当作唯一资产数。`fofa_surface_triage` 对已返回的小样本或**完整导出文件**做本地证据化研判、缺失字段和关联候选，不调用网络，也不把信号当漏洞结论。完整结果先用 `fofa_export(format="jsonl"/"csv")` 落盘，再把 `job_id` 或 `artifact_path` 传给 `fofa_surface_triage`：工具会流式分析全部导出记录，返回紧凑聚合与完整文件路径，agent 可按需读取原始行，避免“只看了 200 条却当成全量”。两者配合可完成“规划 → 小样本 → 全量落盘 → 研判 → 反馈”的闭环，具体方法见 [资产测绘方法论](../agent-kit/skills/fofamap/references/asset-mapping-playbook.md)。

**核对任务和文件。** `fofa_agent_run` 简报的 `query_execution` 只汇总计数。策略至少有一个返回页时才计入 `executed`，空页也会占用页数。未执行或没有返回页的策略计入 `skipped`。去重前记录数是智能体实际处理的条数，上游账单需单独核对。`fofa_export` 的 `filename` 只接受不含路径的文件名，指定名称的导出按任务隔离。请从已完成任务的 `artifact_path` 读取。

`fofa_agent_run`、`fofa_export` 和 `nuclei_execute` 返回后台任务；持续轮询 `fofa_job_status` 到 completed/failed/cancelled，用 `fofa_job_cancel` 停止。同一个 MCP 进程必须存活，硬重启不会自动恢复任务。调用超时不等于任务已取消。REST 的 Agent/scan 接口行为不同，不要套用 MCP 的异步承诺。

Resources：`fofamap://fields`、`fofamap://rules`、`fofamap://account`、`fofamap://runtime` 和 `fofamap://jobs/{job_id}`。其中 runtime 无额度，account 会读取真实 FOFA 账号；`fofamap://rules` 只返回受限预览，按关键词、CVE 或分类调用 `fofa_rules` 获取匹配项，避免整库进入上下文。Tool-only 宿主仍能完成主要任务。完整契约见 [工具目录](../agent-kit/skills/fofamap/references/tool-catalog.md) 和 [可靠性指南](../agent-kit/skills/fofamap/references/reliability-guide.md)。

<a id="transports"></a>

### 传输方式

| 传输 | 服务启动方式 | 宿主地址/行为 |
|---|---|---|
| stdio（默认） | `fofamap-mcp`，通常由宿主启动 | 使用绝对 Python + mcp_server.py；终端静默等待不是卡死 |
| Streamable HTTP | `fofamap-mcp --transport streamable-http --host 127.0.0.1 --port 8001` | `http://127.0.0.1:8001/mcp` |
| HTTP 别名 | `--transport http` | 与 Streamable HTTP 相同 |
| legacy SSE | `fofamap-mcp --transport sse --host 127.0.0.1 --port 8002` | `http://127.0.0.1:8002/sse` |

HTTP 服务在一个终端保持运行，另一个终端或宿主连接。用 `fofamap-mcp --check-url URL --expect-version 2.0.3` 验证对应地址。非回环监听必须配置鉴权、issuer 与 resource，不要为了联通把服务直接暴露到公网。

### 复现 HTTP 与 SSE 的真实启动和检查

示例会选空闲 loopback 端口，依次启动两种真实 MCP 进程并核对版本、工具数和源码，完成后清理；不消耗 FOFA 或模型额度。

```bash
python scripts/readme_demo.py transports --language zh --output results/readme-demo/transports-zh
```


<a id="schedule"></a>

## 11. 计划任务与资产变化

进入 **6 · 计划任务**，选择手动或 AI 创建。保存任务后，请检查后台调度是否有心跳。任务需要运行中的调度进程才能按时执行。报告总目录位于实际工作区的 `<输出目录>/schedules/index.html`（从其他目录启动 `fofamap` 时也写入同一工作区，不会落到当前目录）。

菜单 `9 · 启动后台调度` 会在本机启动进程，并等待首次心跳（最多约 6 秒）；成功后提示“已收到心跳”，失败/超时时会显示日志末尾。`--schedule-action run-due` 与 `fofamap-scheduler --once` 是一次性执行，不会伪装成常驻心跳；常驻 worker 才会持续更新心跳。单次任务成功/失败后状态分别显示“已完成/失败”，历史报告仍保留。`每半小时`、`每小时第15分钟`、`every minute` 等时间表达也可识别。

支持单次、按分钟间隔（最短 1 分钟）、每小时、每天、每周或每月执行，使用任务指定的 IANA 时区。按月执行时，当月没有指定日期就会跳过。

### 查看计划与 worker 心跳

只读查看，不会启动到期任务。无 worker 心跳表示当前没有证据证明后台正在轮询。

```bash
fofamap schedule --schedule-action list --json
```


仓库有 [examples/schedule.json](../examples/schedule.json)：固定域名、每 10 分钟、最多 10 条、analyze=false、check_alive=false。用 `--schedule-spec` 可创建完整任务；不要把示例频率直接用于大范围。

### 真实到期执行：创建 → worker → 历史 → 报告

为避免教程污染已有计划，这个脚本使用独立数据库，启动临时 worker，只采集最多 2 条，不用模型、不扫描，完成后停止/删除临时任务并保留报告。

```bash
python scripts/readme_demo.py schedule --language zh --output results/readme-demo/schedule-zh
```


| 动作 | CLI 对应 | 影响 |
|---|---|---|
| 菜单 | `schedule --schedule-action menu` | 交互管理 |
| 创建 / 更新 | `--schedule-action create/update --schedule-spec examples/schedule.json` | 保存配置；update 还需 --schedule-id |
| 历史 | `--schedule-action history --schedule-id ID` | 读历史与报告 |
| 暂停 / 恢复 | `--schedule-action pause/resume --schedule-id ID` | 暂停后可恢复，恢复会重算未来时间 |
| 停止 | `--schedule-action stop --schedule-id ID` | 停止未来执行并请求取消当前 run |
| 删除 | `--schedule-action delete --schedule-id ID` | 移出活动管理，历史和报告归档保留 |
| 常驻 worker | `fofamap-scheduler --interval 30` | 每 30 秒轮询到期任务，需保持进程存活 |
| 单次轮询 | `fofamap-scheduler --once` | 适合 cron/systemd timer |

固定 queries 更适合跨期比较；改范围后请检查 comparable 标记，不将不可比快照强行做增减。`check_alive=null` 跟随当前全局设置，任务文字的显式要求优先。无人值守 worker 无法使用需要交互登录的模型凭据；可用 API 凭据或固定查询且关闭分析。Linux 服务模板在 [deployment/fofamap-scheduler.service](../examples/deployment/fofamap-scheduler.service)，先改路径、用户、环境文件再安装，不要原样覆盖你的生产服务。

<a id="scan"></a>

## 12. 需要授权扫描时，再启用 Nuclei

### 确认本机 Nuclei 可用

仅查询时不需要 Nuclei。执行扫描而未安装时，程序先询问：**Y=自动下载官方程序和模板，N=自行安装**，默认 N。选择 Y 后下载匹配平台的官方正式版，校验 SHA-256 与版本，再下载模板并继续本次精确扫描方案；选择 N 或取消不会下载、不执行扫描，查询结果与报告保留。组件安装在用户工具目录，不需要管理员权限；已有 PATH / `FOFAMAP_NUCLEI` 安装优先使用。手动安装见 [官方发布页](https://github.com/projectdiscovery/nuclei/releases) 与 [安装说明](https://docs.projectdiscovery.io/opensource/nuclei/install)。MCP/REST 的 `install_if_missing` 默认 false，只有取得用户单独安装同意后才设为 true，扫描本身仍需精确方案审批。

可通过「设置与维护 → 配置向导与更新 → Nuclei 组件」进入同一安装/更新流程，或运行：

```bash
fofamap --update-nuclei
```


```bash
nuclei -version
```


### 查看真实公共范围的审批画面，不执行

下面命令先通过 FOFA 取最多 1 条，然后进入精确方案审批。不希望执行时按 Esc 取消。你只有在取得目标授权、核对范围后才应选执行。

```bash
fofamap -q 'domain="baidu.com"' --size 1 --pages 1 --max-records 1 --no-check-alive --no-save --no-scan-ai-dedupe -n --nuclei-id tech-detect --severity info
```


默认 `web-baseline` 是 10 个模板：`http-missing-security-headers`、`cors-misconfig`、`options-method`、`tech-detect`、`waf-detect`、`weak-cipher-suites`、`deprecated-tls`、`expired-ssl`、`self-signed-ssl`、`mismatched-ssl-certificate`。不等于全模板漏洞扫描。模板允许列表和模板自身协议/端口同样属于范围。

### 受控的本机示例

这个可复现示例创建本机临时 HTTP 服务、仅该服务的 info 模板、独立数据库和一次性审批，再通过真实 MCP / Nuclei 执行并验证 1 条命中。必须写出 `--approve-local-fixture`；脚本不接受任意公共目标参数。

```bash
python scripts/readme_demo.py scan --approve-local-fixture --language zh --output results/readme-demo/scan-zh
```


CLI 每次执行都要审批；MCP / REST 还需 `FOFAMAP_ENABLE_SCANNING=true` 与至少 24 字符的 `FOFAMAP_SCAN_APPROVAL_SECRET`。服务端自定义模板路径和基线外 ID 需管理员加入允许列表。令牌绑定精确方案、有效期且只能用一次，不可记录或跨任务复用。`-batch` 不跳过审批。

| 场景 | 正确处理 |
|---|---|
| Web / TCP / TLS / DNS | 保留真实协议与端口，不能把所有目标强转 HTTPS |
| UDP | 使用明确 JavaScript/Code UDP 模板，`udp` 不是合法 -pt 类型 |
| Headless / Code / File | 必须在审批方案显式开启相应引擎 |
| AI 目标筛选 | 审批前逐项 keep/exclude/duplicate，保留审计；同 IP/标题不足以合并网站 |
| 大 JSONL 行 | 分块读取管道，不用 readline 上限当单行上限；完整发现保留 |
| `-ot` | 只省略 template-encoded，路径/HTTP 响应仍可能很大 |
| fake-IP / DNS / TLS 异常 | 看 warnings/statistics，零命中可能是 inconclusive |
| Esc / Ctrl+C / 超时 | 回收子进程，保留部分结果，不能声称完成全量检测 |
| all / all | 范围很大；`--nuclei-id all --severity all` 取消过滤，不建议新手直接使用 |

完整流程：capabilities → guide/templates → recommend → 可选 select_targets/customize → plan → 审批 → execute → job_status。自定义参数只接受已映射的 Nuclei flags，如 `-rl 5 -c 2 -timeout 10`，不接受 `rate_limit=5`，也不执行任意 shell。详见 [Nuclei 指南](../agent-kit/skills/fofamap/references/nuclei-guide.md)。

<a id="upgrade"></a>

## 13. 更新、修复和卸载

使用本项目一键安装器安装后，运行下面一条命令即可检查并更新 FofaMap。它查询 [GitHub 官方仓库的最新正式 Release](https://github.com/asaotomo/FofaMap/releases/latest)，有新版时下载该 Release 的源码 ZIP；没有专用源码附件时使用该正式标签的源码归档。不会下载开发分支，不会降级。下载只接受 GitHub HTTPS 地址，验证归档路径、项目名和版本；发布附件提供 SHA-256 时同时核验。

```bash
fofamap --update
```


更新会备份并替换程序源码、重新安装依赖、验证版本与 MCP、修复命令入口。配置、系统钥匙串、环境变量、`.env`、`results` 和本地状态数据保留。备份、安装日志和事务状态位于安装目录的 `.fofamap-updates/<时间>/`。失败时恢复旧源码并重新安装旧版；如果依赖环境恢复也失败，会明确标记 `source_restored_environment_needs_repair`，可重新运行安装脚本修复。Windows 打开独立更新窗口，等待当前启动器退出后安装，避免 EXE 被锁定；请等该窗口显示完成后再启动。更新时先退出其他 FofaMap/MCP 服务，完成后刷新宿主并检查 Skill 是否过期。单独用 pip 安装的环境请使用原包管理方式升级；自动源码更新要求源码目录与安装器创建的 `.venv`。

本页对应 **FofaMap 2.0.3**。更新检查会以 GitHub 最新正式 Release 为准；已经安装最新版时只显示无需更新。Nuclei 和模板使用 `fofamap --update-nuclei` 或 `fofamap -up` 更新。

### 安装、修复与卸载

重新运行同一个安装入口即可管理，无需记额外命令：首次安装显示 **安装**；检测到本目录或当前用户已有安装时，显示 **修复安装 / 卸载 / 取消**。输入编号后按回车，直接回车默认安装或修复，输入 `0` 取消。

| 选项 | 执行内容 |
|---|---|
| 安装 | 创建独立环境、安装依赖、注册 `fofamap`，随后进入必要的账号配置引导 |
| 修复 | 保留配置与数据，重装应用及依赖、重建命令入口并自检；缺少或不兼容的环境会重建 |
| 卸载 | 无需联网或可用的 Python，删除本次安装的 `.venv`、有管理标记的本地 Python/下载缓存、命令入口和对应 PATH 配置 |

**卸载保留源码、账号配置、密钥、数据库、查询结果、报告与备份**，也保留单独安装的 Nuclei 和宿主里的 MCP/Skill 配置。保留的源码目录可以再次运行安装器；需彻底删除个人数据时，请在确认备份后自行删除。卸载旧目录不会删除另一份安装正在使用的入口。未知工具目录、外部链接的环境及被用户改写的入口会保留并提示。


无人值守安装可增加 `--language zh` / `--language en`（macOS/Linux），或 `-Language zh` / `-Language en`（Windows）；CI/重定向输入会采用保存或系统语言，参数可覆盖。

无人值守场景可指定：macOS/Linux 使用 `bash install.sh --action install`、`--action repair` 或 `--action uninstall`；Windows CMD 使用 `install.bat -Action install`、`-Action repair` 或 `-Action uninstall`，PowerShell 使用 `.\install.ps1 -Action ...`。CI/重定向输入没有指定操作时，首次自动安装，已有安装自动修复，**不会自动卸载**。从新解压目录选择修复会使用当前目录源码，并把命令切换到当前目录；旧目录的数据保留。安装、修复完成后首次使用或配置损坏仍会打开账号向导，普通查询可跳过 AI 模型配置。

<details>
<summary>安装器如何配置 Python、命令入口和日志</summary>

第一次需要联网下载依赖。安装器自动检测可复用的 64 位 Python 3.10–3.13；没有兼容环境时，在项目内准备 Python 3.12。Windows 11 ARM 自动使用 x64 兼容环境。已有不兼容的 `.venv` 会备份。安装器注册**用户级 PATH**，不需要管理员权限，不替换系统 Python，保留 FOFA 配置和报告。安装完成后新开终端，在任意目录输入 `fofamap` 即可打开。

安装结束先做不消耗 FOFA/模型额度的 **2.0.3 版本、实际源码和 37 个 MCP 工具**自检，再注册并实际验证短命令。交互安装遇到首次使用或损坏的配置，会直接打开账号配置，保存后通过 FOFA 账号接口验证，再引导配置可选的 AI 模型。密码输入不会写入安装日志。日志保存在 `results/install/`。普通查询不要求模型，扫描才需要另装 Nuclei。

Windows 命令入口为 `%LOCALAPPDATA%\FofaMap\bin\fofamap.exe`，由 pip 生成的虚拟环境启动器复制而来，不是源码 ZIP 自带的独立程序。安装器写入当前用户 PATH 并通知系统刷新。macOS/Linux 使用 `~/.local/bin/fofamap`，自动配置 `.zshrc`、`.zprofile`、`.bashrc`、`.profile` 以及已有的 Bash 登录配置；Fish 用户同步配置 Fish。重复安装会更新入口，不会重复追加同一 PATH。原先打开的终端如果还找不到命令，请新开一个终端窗口。请保留安装目录，移动源码后重新执行安装器修复入口。

</details>

### 确认版本与 Python

排错时先看实际正在运行的环境。

```bash
fofamap --version
python --version
```


### 查看当前版本的完整帮助

不用配置 Key 就能查看。下方是长帮助输出的真实首屏。

```bash
fofamap --help
```


<a id="troubleshooting"></a>

## 14. 常见问题

<details>
<summary>找不到 fofamap / command not found</summary>

一键安装成功后重新打开终端。Windows 用 `where.exe fofamap`，PowerShell 用 `Get-Command fofamap -All`；macOS/Linux 用 `command -v fofamap` 检查入口。找不到时重新运行本目录安装器，修复用户 PATH 与启动器。临时也可以使用 `start.bat` / `start.command` / `bash start.sh`；手动安装尚未注册命令时先激活 `.venv`。不要混用系统 Python 与虚拟环境。

</details>

<details>
<summary>版本还是旧的</summary>

看 --version、--check 的 python/server_entry，再用发行期望版本+源码指纹硬校验；重装同一环境并刷新宿主。

</details>

<details>
<summary>-700 / auth_failed</summary>

确认 FOFA Key，不是模型 Key；在 init 中更新，不贴到聊天。额度/权限错误不是账号一定失效。

</details>

<details>
<summary>权限不足 / permission_denied</summary>

先看 account。注册用户无 Host/Stats，个人和教育无 Stats；改普通查询或明确选择有权限字段。

</details>

<details>
<summary>语法拒绝 / invalid_query</summary>

检查英文引号、悬空 &&、未知字段；产品先查 rules，语法查 syntax。不把错误当 0 结果。

</details>

<details>
<summary>40070 / cursor_expired</summary>

重新开始精确查询，不能把 page1 当续页；保留下游去重，及时续游标。

</details>

<details>
<summary>429 / rate_limited / 45012</summary>

按退避重试；降低并发，协调其他进程，Host/Stats 使用各自速率。

</details>

<details>
<summary>模型调用失败</summary>

核对 base_url、protocol、实际模型 ID、api_key_env 和运行模式；本机接口需保持服务运行。

</details>

<details>
<summary>表格有 Total 却没有同样多行</summary>

Total 是匹配总体；检查 size/pages/max-records、去重、会员字段和样本标记。

</details>

<details>
<summary>导出找不到</summary>

看 -o / --outdir、当前工作目录、命令最后的实际路径；--no-save 就不会导出。

</details>

<details>
<summary>MCP 没工具 / unknown tool</summary>

先 --check 硬校验；确认宿主已重连和完整加载，再调用。重启窗口内不要盲目重复有副作用的操作。

</details>

<details>
<summary>Skill 内容旧</summary>

运行 integrate --check-stale；用当前包重导入同一宿主，再检哈希。

</details>

<details>
<summary>计划一直不执行</summary>

保存不会启动 worker；查看 heartbeat、next_run、时区、enabled/stop状态和独立 worker 进程。

</details>

<details>
<summary>扫描 0 命中</summary>

看模板是否加载、请求统计、DNS/TLS/代理告警；fake-IP 会影响判断，0不证明无漏洞。

</details>

<details>
<summary>自定义参数 rate_limit=10 被拒</summary>

使用 Nuclei CLI flags 语法 -rl 10 -c 3；不能覆盖目标/输出，也不能执行 shell。

</details>

### 区分错误与空结果

这条命令故意留下悬空 &&。程序应提示语法错误，不应把失败当成零条命中。

```bash
fofamap -q 'title="x" &&' --no-save --size 1 --pages 1 --max-records 1
```


<a id="cli-reference"></a>

## 15. 完整命令行参数速查

下面按用途列出当前 Click 入口的全部参数。表格是参数速查，不表示应将所有开关同时使用；具体完整命令见前文各操作步骤。`--help` 是你已安装版本的最终依据。

### 查询与范围

| 参数 | 含义 |
|---|---|
| `-ai` / `--ai-query` | AI 智能侦察（兼容 2.0） |
| `-q` / `--query` | FOFA 标准查询（兼容 2.0） |
| `-hq` / `--host-query` | 主机聚合画像（兼容 2.0） |
| `--host-detail` / `--no-host-detail` | Host 聚合是否返回端口详情（官方 detail 参数） |
| `--rule` | 按 FOFA 规则库名称生成 app= 查询，例如 ThinkPHP / 致远OA |
| `--rule-categories` | 配合 rules 列出全部分类与数量，不查询资产 |
| `--rule-category` | 配合 rules 按分类精确筛选，例如 工业控制 / 人工智能 / OA系统 |
| `-cq` / `--count-query` | 统计聚合查询（兼容 2.0） |
| `-ico` / `--icon-query` | 计算网站图标哈希并反查 |
| `--icon-file` | 计算本地图标文件哈希并反查（最大 4 MiB） |
| `-bq` / `--bat-query` | 每行一条查询语句的 TXT 文件 |
| `-f` / `--query-fields` | 逗号分隔的返回字段；与 --smart-fields 同时出现时以智能选择为准 |
| `--smart-fields` / `--no-smart-fields` | 按账号等级和任务智能选择返回字段与字段数；AI 模式默认开启 |
| `--ai-fields` | 让配置的模型在用户上限内选择字段和页数 |
| `--field-intent` | 普通搜索搭配 `--ai-fields` 使用，向模型描述表格需求 |
| `-p` / `--pages` | 最大查询页数 |
| `--size` | 检索每页条数；统计聚合时为每个维度 Top N（官方默认 5） |
| `--max-records` | 本次最多返回记录数 |
| `--batch-group-size` | 批量 IP/域名每组组合成一条 OR 查询；1 表示不组合 |
| `--full` / `--no-full` | 是否查询历史数据（默认跟随配置） |
| `--dedupe-by` | 明确的逗号分隔去重键 |
| `-k` / `--key-word` | 在本地结果中筛选关键词，逗号表示任一匹配；-q 与 -ai 均支持 |
| `-i` / `--include` | 仅保留指定状态码，例如 200,403；-q 与 -ai 均支持 |
| `--check-alive` / `--no-check-alive` | 开启或关闭 HTTP(S) / TCP 存活检测。关闭时状态筛选仅使用索引 |

### 展示与导出

| 参数 | 含义 |
|---|---|
| `-o` / `--outfile` | 完整结果导出路径 |
| `--outdir` | 默认导出目录 |
| `--export-format` | 导出文件格式 |
| `--save` / `--no-save` | 自动保存完整结果（默认开启） |
| `--display-rows` | 每页终端展示行数；默认显示本页全部返回行，可显式设置较小的预览上限 |
| `--output-format` | 终端输出格式 |
| `--json` | 等价于 --output-format json |
| `--report` / `--no-report` | 自动生成报告：AI 任务生成 Markdown/HTML；统计聚合与主机画像（含非 AI 的 `-cq`/`-hq`）生成 Markdown/HTML/Excel |
| `--report-file` | 指定报告路径，支持 .md、.html 或 .htm；统计聚合与主机画像同时生成同名 Excel |
| `--report-lang` | 可选 `zh`、`en` 或 `both`，默认跟随界面语言。详见[报告文件](#reports)。 |

### 扫描与兼容

| 参数 | 含义 |
|---|---|
| `-V` / `--version` | 显示已安装的 FofaMap 版本并退出 |
| `-init` / `--init` | 启动安全初始化向导（兼容旧用法） |
| `--setup` | 打开账号与模型分步引导，保存后立即验证 |
| `models --configure` | 读取所选提供商的模型目录并自动匹配参数 |
| `-n` / `--nuclei` | 查询后生成精确 Nuclei 计划并请求执行审批 |
| `--scan-ai-dedupe` / `--no-scan-ai-dedupe` | 审批前由 AI 按任务筛选和去重候选；保留审计理由 |
| `--nuclei-id` | 覆盖 AI 方案的 Nuclei 模板 ID，可重复；输入 all 使用全部已安装模板 |
| `--nuclei-protocol` | Nuclei 模板协议，可重复；非 Web 目标保留真实端口 |
| `--nuclei-headless` | 在审批方案中启用 Headless 模板 |
| `--nuclei-code` | 在审批方案中启用可信 Code 模板 |
| `--nuclei-file` | 在审批方案中启用 File 模板 |
| `--nuclei-oast` | 在审批方案中启用 OAST 外带交互 |
| `--severity` | Nuclei 严重级别，例如 medium,high,critical；输入 all 使用全部级别 |
| `--scan-max-targets` | 单次审批最多扫描目标数 |
| `--deepseek-search` / `--no-deepseek-search` | 本次是否调用 DeepSeek Search。交互式 AI 任务每次询问，默认跟随初始化设置；命令行未指定时也跟随配置里的 search_enabled。 |
| `-batch` / `--batch` | 兼容 2.0 无人值守标记（不会跳过扫描审批） |
| `--update` | 检查 GitHub 最新正式版并自动更新 FofaMap |
| `-up` / `--update-nuclei` | 更新 Nuclei 与模板 |

### 安装与集成

| 参数 | 含义 |
|---|---|
| `--agent` | 安装目标；all 表示全部支持的智能体 |
| `--scope` | 用户级或项目级 |
| `--export-skill` | 导出可导入的 .skill 包 |
| `--import-skill` | 仅向指定宿主导入 .skill |
| `--check-stale` | 只读核对已安装 Skill 的版本和内容哈希；不一致时非零退出 |
| `--list` | 列出 MCP 与 Skill 支持情况 |
| `--uninstall` | 仅移除 FofaMap 管理的配置与文件 |
| `--dry-run` | 只显示将发生的集成变更 |
| `--server-command` | 覆盖宿主启动 MCP 的命令；默认自动写入当前 Python 与 mcp_server.py 的绝对路径 |
| `--project-root` | 项目级安装时的项目根目录 |
| `--force` | 备份后替换同名、非 FofaMap 管理的 Skill/插件 |

### 计划任务

| 参数 | 含义 |
|---|---|
| `--schedule-action` | menu/create/update/list/pause/resume/stop/delete/history/run-due |
| `--schedule-name` | 计划任务名称 |
| `--schedule-task` | 计划任务测绘需求 |
| `--schedule-when` | 例如每10分钟、每天早上8点、每周一9点、明天15:00 |
| `--schedule-timezone` | IANA 任务时区 |
| `--schedule-query` | 固定 FOFA 查询，可重复；用于跨期可比 |
| `--schedule-id` | 暂停、恢复或查看历史的任务 ID |
| `--schedule-spec` | 完整计划任务 JSON |

退出码：0 完成；1/2 参数、查询、配置或执行失败；130 用于部分取消路径。后台任务必须读取自身 status/error，不能只看第一次调用的退出码。

<a id="configuration"></a>

## 16. 配置文件、密钥和进阶偏好

单独更改偏好时，进入 **设置与维护 → 使用偏好**。完整配置可使用 `fofamap init`。手动修改 YAML 前请先备份，含密钥的文件应仅自己可读，并从版本控制中排除。环境变量需由终端或部署工具显式加载。

配置文件查找：显式 `FOFAMAP_CONFIG` → 工作目录的 `config/settings.yaml` → 用户配置文件 → 旧布局兼容回退。用户目录：macOS `~/Library/Application Support/FofaMap/settings.yaml`；Linux `$XDG_CONFIG_HOME/fofamap/settings.yaml`（默认 `~/.config`）；Windows `%APPDATA%/FofaMap/settings.yaml`。

以下是**配置结构示例，不含可用密钥**。字段参考 [settings.example.yaml](../config/settings.example.yaml)。

```yaml
system:
  language: zh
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

| 环境变量 | 用途 |
|---|---|
| `FOFA_API_KEY / FOFA_KEY` | 首选 Key / 旧别名 |
| `FOFA_EMAIL` | FOFA 邮箱 |
| `FOFAMAP_LANGUAGE` | 本次运行界面语言：zh / en |
| `FOFAMAP_CONFIG` | 显式 YAML 路径 |
| `FOFAMAP_STATE_DIR` | 稳定服务状态根目录 |
| `FOFAMAP_DATABASE_URL` | SQLite/PostgreSQL 任务库 |
| `FOFAMAP_PROVIDERS_JSON` | 覆盖 provider 配置 |
| `MODEL_API_KEY / provider api_key_env` | 你自己选择的模型密钥变量名 |
| `FOFAMAP_BIND_HOST / FOFAMAP_PORT / FOFAMAP_MCP_PORT` | 绑定地址 / REST端口 / MCP端口 |
| `FOFAMAP_SERVICE_TOKEN` | REST/MCP HTTP 的静态 bearer 鉴权 |
| `FOFAMAP_JWT_PUBLIC_KEY / FOFAMAP_JWT_ISSUER / FOFAMAP_JWT_AUDIENCE` | JWT 校验 |
| `FOFAMAP_MCP_ISSUER_URL / FOFAMAP_MCP_RESOURCE_URL` | 非回环 MCP HTTP 保护资源元数据 |
| `FOFAMAP_ENABLE_SCANNING / FOFAMAP_SCAN_APPROVAL_SECRET` | 服务扫描开关 / 一次性审批签名密钥 |
| `FOFAMAP_NUCLEI / FOFAMAP_NUCLEI_TEMPLATE_ALLOWLIST / FOFAMAP_NUCLEI_ID_ALLOWLIST` | 引擎路径 / 自定义模板路径 / 额外模板ID |
| `FOFAMAP_ALLOW_PRIVATE_NETWORK` | 内网/loopback访问策略覆盖 |
| `FOFAMAP_ARTIFACT_RETENTION_DAYS` | 服务产物保留期 |

FOFA 凭据优先级：环境中的 FOFA_API_KEY/旧 FOFA_KEY → 系统 Keyring → 本地 YAML 兼容。新查询会重新加载；进程外更改环境变量仍需重启对应服务。模型通常使用 api_key_env 指定的变量或 Keyring；显式本地 YAML 存储只应在向导确认后使用。服务状态根目录与 CLI 输出目录不一定相同，排错以 `--check` 的实际路径为准。

<details>
<summary>完整初始化、账号验证和会员能力表</summary>

### 首次启动安全初始化

先选择界面语言，再填 FOFA 邮箱和 API Key；不使用本地 Agent 时选择“暂不配置 AI”。密钥只在自己的终端输入。

```bash
fofamap init
```


FOFA 账号在 [fofa.info](https://fofa.info/) 注册；API 权限、字段和额度见 [官方 API](https://fofa.info/api/introd) 与 [会员说明](https://fofa.info/vip)。在你自己的终端安全输入 Key，不要贴到聊天、Issue、命令行参数或截图中。程序优先使用系统钥匙串；只有经过你确认才写本地 YAML。Linux 无可用 Keyring 时，按向导提示选择私有存储方案。

**FOFA Key 和模型 Key 互不替代。**已经订阅某个聊天产品，不代表其 API 一定可用。模型协议由提供商实际接口决定：`openai_responses`、`openai_chat`、`anthropic_messages`、`ollama_native`。LM Studio 使用 OpenAI-compatible Chat；本地服务是否需要 Key 取决于你的服务设置。模型 ID 用服务端真实提供的名称，本文不编造“最新模型”。

### 验证 FOFA 登录、会员和额度

账号状态显示会员能力。登录成功不代表所有 API 都有权限。

```bash
fofamap account
```


| vip_level | 账号        | Host 聚合 | Stats 统计 |
| --------- | --------- | :-----: | :------: |
| 0         | 注册用户      |    否    |     否    |
| 1 / 11    | 普通 / 订阅个人 |    是    |     否    |
| 2 / 12    | 高级 / 订阅专业 |    是    |     是    |
| 13        | 商业        |    是    |     是    |
| 5         | 企业        |    是    |     是    |
| 22        | 教育（不是商业版） |    是    |     否    |

表格是程序内置映射，以实时账号响应和 FOFA 当前规则为准。`-1` 是上游哨兵值，不表示无限额度。Host 至少间隔 1 秒，Stats 至少间隔 5 秒；多个独立进程共用账号时仍需协调总速率。

</details>

<a id="rest-api"></a>

## 17. REST API 与 OpenAPI

### 真实 REST 服务：启动 → 请求 → 返回 1 条

示例脚本在随机 loopback 端口启动真实 FastAPI 服务，读取 OpenAPI，再 POST 一个最多 1 条的真实 FOFA 查询，完成后关闭。

```bash
python scripts/readme_demo.py rest --language zh --output results/readme-demo/rest-zh
```


日常服务入口是 `fofamap-api`（等价 `fofamap serve`），默认 `127.0.0.1:8000`。Swagger UI 位于 `/docs`，原始 schema 为 `/openapi.json`。启动服务的终端保持运行，用另一个终端、Swagger 或程序发请求。设置 `FOFAMAP_PORT` 可换端口。

| 方法 | 路径 | 作用 |
|---|---|---|
| GET | `/v1/health` | 仅检查本服务进程并返回版本 |
| POST | `/v1/liveness/summary` | 本地汇总已有存活状态，不接受待测地址 |
| POST | `/v1/inventory/quality` | 本地复核台账重复项、责任人冲突和证据时效 |
| POST | `/v1/fields/selection` | 根据权限和用户上限校验字段及页数方案 |
| GET | `/v1/account` | 账号与额度 |
| GET | `/v1/fields` | 字段目录 |
| GET | `/v1/syntax` | 语法 |
| GET | `/v1/rules?keyword=Redis` | 规则查询 |
| POST | `/v1/search` | 页码查询 |
| POST | `/v1/search/next` | 游标续取 |
| GET | `/v1/hosts/{host}` | 主机聚合 |
| POST | `/v1/stats` | 聚合统计 |
| POST | `/v1/exports` | 后台导出 |
| GET | `/v1/jobs/{job_id}` | 任务状态 |
| GET | `/v1/artifacts/{job_id}` | 下载产物 |
| POST | `/v1/agent/runs` | Agent（请求中完成） |
| POST | `/v1/scans/plans` | 审批方案 |
| POST | `/v1/scans/{plan_id}/execute` | 执行扫描（请求中完成） |

REST 搜索请求体的基本字段为 `query`、`fields`、`size`、`page`，续页还需 `cursor`。导出使用 `search`、`format` 和可选的 `filename`。文件名只能是普通名称。每个任务独立保存，下载时保留指定名称。仅已完成且未过期的任务能下载产物。

**离线汇总示例**　向 `POST /v1/liveness/summary` 传入已有的检测结果。最多 10,000 项，每项计一次。需要按目标去重时，请先在数据源去重。本地拦截统一传 `Blocked`。带星号的 HTTP 状态保留独立计数，`429` 和 `429*` 均计入限流，`429*` 同时计入证书未验证的响应。

```json
{"statuses":[200,403,429,"Open","Timeout","TLS","DNS","Blocked","Deferred","N/A"]}
```

示例中已测 7 项，4 项有响应，其中 1 项 HTTP 成功、1 项 HTTP 限流。另有 1 项未响应、2 项结果未定。其余 3 项分别为本地拦截、暂停和不适用。

**字段选择与台账复核**　`/v1/fields/selection` 接受与 [MCP 示例](../agent-kit/skills/fofamap/references/tool-catalog.md#language-and-fields)相同的参数，去掉 `section`，直接返回 `status`、`constraints`、`feedback` 和 `selection`。需要配置的模型代选时，在 `/v1/agent/runs` 中启用 `ai_fields`，用 `size`、`max_pages` 和 `max_records` 设上限。`/v1/inventory/quality` 接受 `as_of` 日期和最多 10,000 条 `records`，返回统计及示例行号。

**鉴权和错误**　Swagger 可通过 Authorize 输入服务令牌或 JWT。匿名调用要求绑定地址和客户端都在回环，且没有鉴权配置。JWT 可单独启用，需公钥、签发者、匹配的受众和有效期。服务鉴权失败返回 401，FOFA 上游鉴权失败返回 502。参数无效返回 422，限流或额度不足返回 429。Agent 接口仍同步执行，请同时检查 `run.error` 和任务状态。详见[安全策略](SECURITY.md)与[安装说明](AI_INSTALL.md)。

更多目录用途见 [发行包目录说明](RELEASE_CONTENTS.md)。

<details>
<summary>示例、配图和平台验证说明</summary>

<a id="evidence"></a>

## 示例说明

终端截图展示 macOS 上的实际程序与本地服务自检。浏览器截图来自发行包自带的中文 HTML 示例，使用虚构机构和记录。

- 域名查询示例使用百度与 Bing 的公开域名 `baidu.com`、`bing.com`；在线操作仅限授权范围。索引数据会随时间变化。
- 附带扫描示例脚本只允许本机临时 HTTP 靶标；公共范围的操作需要另行授权并核对方案。
- 账号、邮箱、余额和凭据已脱敏；原始密钥、审批令牌不出现在示例中。`[hidden]` 或星号是脱敏标记，不是可用账号。
- 在「设置与维护 → 界面语言」切换语言。原始字段、来源标题和模型输出保留原语言。
- 支持 Windows、macOS 和 Linux；本页终端配图保留实际采集平台的输出。


</details>

<a id="community"></a>

## Hx0 工作室与社区

FofaMap 由 **Hx0 工作室**开发维护。欢迎通过 [Issue](https://github.com/asaotomo/FofaMap/issues)反馈使用问题，通过 Pull Request 参与改进，或用 Star 支持项目。


[工作室官网](https://hx0studio.com) · [项目仓库](https://github.com/asaotomo/FofaMap)

### 支持项目

如果 FofaMap 帮你节省了时间，欢迎请我们喝杯咖啡。感谢每一位测试、反馈与支持者。

<img src="https://github.com/user-attachments/assets/02868aed-357e-4740-983a-d5a8ea05bdbf" width="500" height="400" alt="支持 Hx0 工作室：打赏码" />

### 特别鸣谢

感谢 **渊龙 Sec 团队**、**FOFA 共创者计划**，以及所有贡献者与社区朋友。

<img src="https://user-images.githubusercontent.com/67818638/167256183-7c485b4c-1e5f-4bbe-a8de-3cf267ebd5ec.jpg" width="318" alt="渊龙 Sec / Yuanlong Sec" />

<img src="https://user-images.githubusercontent.com/67818638/210543196-b76f6808-b5dd-4933-9451-0c3217dca8f5.png" width="318" alt="FOFA" />

### 关注工作室动态

<img src="https://user-images.githubusercontent.com/67818638/149507366-4ada14db-a972-4071-bbb6-197659f61ced.png" width="318" alt="Hx0 工作室公众号" />

请仅在合法授权范围内使用。FOFA 命中和模型总结不等于已确认归属或漏洞，扫描结果需复核。反馈问题时附上版本、系统和脱敏命令，不上传密钥、审批令牌或私人资产清单。
