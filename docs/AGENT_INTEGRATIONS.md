# 智能体 MCP 与 Skills 集成

FofaMap 2.0.3 提供一个可回滚的跨宿主安装器、一个通用 Agent Skill，以及兼容 Codex、Claude、Cursor、OpenClaw 和 Grok Build 的插件包。安装器默认把当前 Python 与 `mcp_server.py` 的绝对路径写入 stdio 配置，避免 Cursor 等 GUI 应用因没有继承终端 `PATH` 而出现 `spawn fofamap-mcp ENOENT`；配置中不写入 FOFA 或模型密钥。

## 快速使用

```bash
python -m pip install .
fofamap integrate --list
fofamap integrate --agent all --dry-run
fofamap integrate --agent cursor
```

首次使用源码包时，也可以直接运行 `bash start.sh integrate --agent codex`（macOS/Linux）或 `start.bat integrate --agent codex`（Windows），由启动器先准备本地环境，再完成集成。将 `codex` 替换为实际使用的宿主 ID；`all` 会处理矩阵中全部目标，并非自动检测已安装的宿主。

默认无需手工查找 `fofamap-mcp`。如果宿主必须使用另一套已安装环境，可显式覆盖命令：

```bash
fofamap integrate --agent codex --server-command /absolute/path/to/fofamap-mcp
```

项目级安装写入当前目录；也可以显式指定根目录：

```bash
fofamap integrate --agent claude --scope project --project-root /path/to/project
```

卸载只移除名为 `fofamap` 的 MCP 项和带 `.fofamap-managed.json` 的 Skill/插件：

```bash
fofamap integrate --agent claude --uninstall
```

## 支持矩阵

| 宿主 | MCP | Skills | 安装方式与限制 |
|---|---|---|---|
| Cursor | 原生 | 原生 | 合并 `mcp.json`，安装 Cursor Skill |
| Codex | 原生 | 原生 | 在 `config.toml` 写入带边界标记的 MCP block，安装通用 Skill |
| Claude Code | 原生 | 原生 | 合并 `.mcp.json`/`.claude.json`，安装 Claude Skill |
| OpenCode | 原生 | 原生 | 使用当前 v2 `mcp.servers.fofamap` / `disabled: false`；优先修改已有 `.opencode` 或 JSONC 配置，安装 OpenCode Skill |
| ZCode | 原生 | 原生 | 合并 `config.json` 的 `mcp.servers`，安装 `.zcode/skills` |
| WorkBuddy Code / Enterprise | 原生 | 原生 | 遵循官方 `.codebuddy` 配置优先级合并 `mcpServers`，安装 `.codebuddy/skills`；其他 WorkBuddy 客户端可用通用导入 |
| Pi | 需 MCP 桥接扩展 | 原生 | 安装 Pi Skill，并导出 stdio JSON；Pi 官方无内置 MCP 客户端，CLI 可直接使用，MCP 需自行选择扩展 |
| generic | 通用导入 | 便携包 | 导出 stdio JSON 和 Skill，按目标宿主文档导入；不宣称已连接 |
| DeepSeek Harness | Tools + Resources | 原生 | 使用当前 0.4 的原生 MCP client 配置；不支持 MCP Prompt 模板，生成 Cordis patch 与 Skill |
| LM Studio | 原生 | 兼容层 | 合并 `~/.lmstudio/mcp.json` 并输出官方 `lmstudio://add_mcp` deeplink；官方没有 Agent Skills loader |
| OpenClaw | 兼容 Bundle（原生加载） | 兼容 Bundle（原生加载） | user scope 优先调用官方插件生命周期，安装包含 `mcpServers` 与 `skills` 的 Codex-compatible bundle |
| Hermes Agent | 原生 | 原生 | 合并 `~/.hermes/config.yaml`，默认将 server 设为 `trust: untrusted` |
| Grok Build | Claude 兼容插件 | 原生插件 | 安装到 `.grok/plugins`；Grok 自动读取 Claude-compatible MCP/plugin bundle |

`gork`、`claude-code`、`deepseek`、`dsh`、`lm-studio`、`z-code`、`work-buddy`、`codebuddy`、`pi-agent` 和 `stdio` 是命令行别名。

## 默认路径

| 宿主 | user scope | project scope |
|---|---|---|
| Cursor | `~/.cursor/mcp.json`, `~/.cursor/skills/fofamap` | `.cursor/mcp.json`, `.cursor/skills/fofamap` |
| Codex | `~/.codex/config.toml`, `~/.agents/skills/fofamap` | `.codex/config.toml`, `.agents/skills/fofamap` |
| Claude Code | `~/.claude.json`, `~/.claude/skills/fofamap` | `.mcp.json`, `.claude/skills/fofamap` |
| OpenCode | `~/.config/opencode/opencode.json`, `~/.config/opencode/skills/fofamap` | `opencode.json`, `.opencode/skills/fofamap` |
| ZCode | `~/.zcode/cli/config.json`, `~/.zcode/skills/fofamap` | `.zcode/config.json`, `.zcode/skills/fofamap` |
| WorkBuddy Code | `~/.codebuddy/.mcp.json`, `~/.codebuddy/skills/fofamap` | `.mcp.json`, `.codebuddy/skills/fofamap` |
| Pi | `~/.pi/agent/fofamap-mcp.json`（导出）, `~/.pi/agent/skills/fofamap` | `.pi/fofamap-mcp.json`（导出）, `.pi/skills/fofamap` |
| generic | `~/.config/fofamap/integrations/mcp.json`, 同目录 `skills/fofamap` | `.fofamap/integrations/mcp.json`, 同目录 `skills/fofamap` |
| DeepSeek Harness | `$DSH_HOME/cordis.patch.yml`, `$DSH_HOME/skills/fofamap`，默认 `~/.dsh` | Git 项目根目录 `.dsh/fofamap.cordis.yml`, `.dsh/skills/fofamap` |
| LM Studio | `~/.lmstudio/mcp.json`, `~/.lmstudio/skills/fofamap` | LM Studio 配置仍为用户级 |
| OpenClaw | `~/.openclaw/extensions/fofamap` | `.openclaw/extensions/fofamap` |
| Hermes Agent | `~/.hermes/config.yaml`, `~/.hermes/skills/fofamap` | MCP 配置仍为用户级，Skill 使用 `.agents/skills/fofamap` |
| Grok Build | `~/.grok/plugins/fofamap` | `.grok/plugins/fofamap` |

DeepSeek Harness 的 project scope 生成独立 overlay，启动时传入输出中给出的 `--patch` 路径。LM Studio 和 Hermes 的 MCP 配置本身是用户级，因此 project scope 只改变其 Skill 的发现范围（LM Studio 没有官方 Skill 发现机制）。

DeepSeek Harness 的安装格式与官方最新发布 [v0.4.0-rc.1](https://github.com/deepseek-ai/deepseek-harness/releases/tag/dsh-v0.4.0-rc.1) 对齐。用户级安装遵循 `DSH_HOME`，空值或全空格使用默认 `~/.dsh`；项目级 Skill 遵循最近的 `.git` 根目录，没有 Git 根时使用指定项目目录。MCP 采用官方仍支持的固定部署入口 `@deepseek-ai/dsh-mcp-client`，保留其他 patch 与 Cordis 表达式，发现同名非托管服务器时停止，避免重复注册。新配置设 30 秒启动上限并沿用官方非致命启动失败策略；修复安装保留用户已有超时与失败策略。

```bash
fofamap integrate --agent deepseek-harness
# 用户级 patch 对各 profile 生效；重启现有会话后由宿主检查工具是否加载。
fofamap integrate --agent deepseek-harness --scope project --project-root /path/to/repository
# 项目级按安装输出的实际路径加载 overlay：
dsh --profile web --patch /path/to/repository/.dsh/fofamap.cordis.yml
```

该入口提供模型可调用工具；新版 Settings 的 MCP Manager 是另一种管理入口。需要在 Manager 中编辑服务器时，可按其官方文档导入对应 stdio 参数，避免同时保留两个名为 `fofamap` 的注册。`fofamap-mcp --check` 验证 FofaMap 的真实 stdio 握手；宿主是否已加载 Skill 和工具还需在当前 DSH 会话确认。

OpenCode 检测到 `.opencode/opencode.json(c)` 时优先修改该文件，否则修改根目录已有的 `opencode.json(c)`，不另建会被覆盖的低优先级文件。新配置采用当前 v2 格式；旧版 v1 客户端应先升级。WorkBuddy Code 按官方顺序使用已经存在的用户级 `.codebuddy/.mcp.json`、`.codebuddy/mcp.json`、`.codebuddy.json`；项目级优先 `.mcp.json`，其次 `mcp.json`。JSONC 注释和尾逗号可以安全解析，保存时规范化为 JSON；原始格式与注释保存在修改前备份中。

Pi 导出的 `fofamap-mcp.json` 不是 Pi 设置文件，也不会被 Pi 自动读取。原生 Skill 提供 [CLI 回退指引](../agent-kit/skills/fofamap/references/cli-fallback.md)。如需 MCP 工具，先安装并验证用户自行选择的 MCP 桥接扩展，再按其说明导入 stdio 项。`generic` 同样仅准备可导入内容，用户需在目标宿主完成加载检查。

OpenClaw CLI 可用时，user scope 会调用 `openclaw plugins install/uninstall`，因此 bundle 带安装来源与信任记录；CLI 不可用或使用 project scope 时，安装器退回 OpenClaw 官方支持的扩展发现目录。

## 分发资产

- 通用 Skill：`agent-kit/skills/fofamap/`
- 跨宿主插件：`agent-kit/plugins/fofamap/`
- Codex manifest：`.codex-plugin/plugin.json`
- Claude manifest：`.claude-plugin/plugin.json`
- Cursor manifest：`.cursor-plugin/plugin.json`
- OpenClaw manifest：`openclaw.plugin.json`

Grok Build 会直接读取插件内的 Claude 格式；无需维护第二套 MCP 声明。

## 在报告中查看组织与资产关系图谱

可先打开[虚构数据示例](../examples/reports/security-review.html#relationships)，在图谱右上角选择“全屏”。全屏会在一张画布上展示报告中的所有记录。可滚轮或双指缩放、拖动画布，点击“适应全图”回到全景。按 Esc 返回报告。

宿主用已有记录生成报告时，`fofa_render_report` 在 `data` 中返回报告信息。对于已完成的委托任务，读取 `fofa_job_status` 的 `data.result.report`。若有 `relationships_anchor`，将其值附加到对应的 HTML 链接即可定位图谱。缺少可用组织信息时，报告可能没有图谱。组织与域名的字段匹配仅用于归类，仍需单独核实资产归属。详见 [Skill 图谱说明](../agent-kit/skills/fofamap/references/report-map.md)。

## 安全与恢复

- 安装器只写 MCP command/args，不读取或复制 `FOFA_API_KEY`、模型密钥或 bearer token。
- 默认 command/args 固定为执行安装器的 Python 环境和同一安装包中的 MCP 入口；虚拟环境路径不会被解析成缺少依赖的基础 Python。
- 写入配置前会确认当前环境包含 FofaMap 2.0.3 所需的 MCP 2.x SDK；依赖不完整时明确停止，避免产生路径正确但进程无法启动的假成功配置。
- 已存在的配置文件首次修改前备份为 `<name>.fofamap.bak`，之后不会覆盖该备份。
- JSON/YAML 无法安全解析时立即停止，不猜测或重写损坏配置。
- 同名 Skill/插件如果没有 FofaMap 管理标记，默认拒绝覆盖；`--force` 会先移动到 `.fofamap.bak`。
- active Nuclei 扫描仍受 FofaMap MCP 的计划、精确范围和一次性审批机制约束。安装 Skill 不会开启扫描。

## 验证

```bash
fofamap integrate --agent all --dry-run --output-format json
fofamap integrate --agent codex
codex mcp list
fofamap integrate --agent codex --uninstall
```

不同宿主通常需要重启会话或刷新 MCP/插件列表。LM Studio 也可以打开安装器输出的 deeplink；Hermes 可在会话中运行 `/reload-mcp`。

如果早期 2.0.1 配置中仍是 `"command": "fofamap-mcp"`，直接重跑相同的 `integrate` 命令即可升级；安装器会保留其他 MCP 服务和用户配置。

## 上游能力依据

- [Codex MCP](https://developers.openai.com/codex/mcp) 与 [Codex Skills](https://developers.openai.com/codex/skills)
- [Cursor MCP](https://cursor.com/docs/mcp)、[Cursor Skills](https://cursor.com/docs/skills) 与 [Cursor Plugins](https://cursor.com/docs/plugins)
- [Claude Code MCP](https://code.claude.com/docs/en/mcp) 与 [Claude plugins](https://code.claude.com/docs/en/plugins)
- [OpenCode MCP](https://opencode.ai/docs/mcp-servers/) 与 [OpenCode Skills](https://opencode.ai/docs/skills/)
- [ZCode MCP](https://zcode.z.ai/en/docs/mcp-services) 与 [ZCode Skill](https://zcode.z.ai/en/docs/skill)
- [WorkBuddy Code MCP](https://cloud.tencent.com.cn/document/product/1831/137039) 与 [Skills](https://cloud.tencent.com.cn/document/product/1831/137020)
- [Pi 官方能力边界](https://github.com/earendil-works/pi/tree/main/packages/coding-agent#philosophy) 与 [Pi Skills](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/skills.md)
- [DeepSeek Harness MCP schema](https://github.com/deepseek-ai/deepseek-harness/blob/dsh-v0.4.0-rc.1/packages/mcp/mcp-client/src/config.ts)、[MCP 能力](https://github.com/deepseek-ai/deepseek-harness/blob/dsh-v0.4.0-rc.1/packages/mcp/mcp-client/README.md)、[Skill 根目录](https://github.com/deepseek-ai/deepseek-harness/blob/dsh-v0.4.0-rc.1/packages/skill/skill-filesystem/README.md) 与 [CLI patch 层级](https://github.com/deepseek-ai/deepseek-harness/blob/dsh-v0.4.0-rc.1/apps/cli/reference/README.md)
- [LM Studio MCP deeplink](https://lmstudio.ai/docs/app/mcp/deeplink)
- [OpenClaw plugin manifest](https://github.com/openclaw/openclaw/blob/main/docs/plugins/manifest.md)
- [Hermes MCP config](https://hermes-agent.nousresearch.com/docs/reference/mcp-config-reference)
- [Grok Build skills, plugins and marketplaces](https://docs.x.ai/build/features/skills-plugins-marketplaces)

## AI 全程安装与 .skill 分发

[官方复制提示词及通用宿主接入](AI_INSTALL.md) 支持让当前 AI 完成下载、环境、账号引导、当前宿主配置与实际加载检查。专用安装器的支持范围仍以本文矩阵和 `fofamap integrate --list` 为准。

MCP 服务支持 stdio、旧 SSE 和 Streamable HTTP；`http` 是 Streamable HTTP 别名。使用 `fofamap-mcp --check` 检查真实 stdio 握手，使用 `--check-url` 检查已经启动的 HTTP/SSE 服务。检查不会调用 FOFA 或模型。

通用 Skill 分发包位于 [agent-kit/fofamap.skill](../agent-kit/fofamap.skill)。可运行 `fofamap integrate --export-skill ./fofamap.skill` 导出；`fofamap integrate --agent codex --import-skill ./fofamap.skill` 仅导入 Skill，不修改 MCP。原生导入 UI 取决于宿主；LM Studio 使用兼容层，OpenClaw/Grok 使用插件包。
