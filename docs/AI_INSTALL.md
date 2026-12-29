# 让 Agent 安装 FofaMap 2.0.3

把下面提示词交给具备终端、文件修改和本机宿主配置权限的 Agent。它可以下载并安装主程序、MCP 和 Skill；能否全程自动完成取决于宿主权限及实际支持程度。没有文件或终端能力的聊天客户端需要用户协助。

Codex、Cursor、Claude Code、OpenCode、LM Studio、WorkBuddy、ZCode、Pi、DeepSeek Harness 等客户端的方式与限制见[兼容矩阵](AGENT_INTEGRATIONS.md)。Pi 的 MCP 需要另选桥接扩展，LM Studio 没有原生 Skill 加载器。**生成配置、服务握手、宿主实际加载是三个不同的检查步骤。**

## 官方复制提示词

```text
请为我安装 FofaMap 2.0.3 主程序、当前宿主的 MCP 和配套 Skill。
官方仓库：https://github.com/asaotomo/FofaMap

先阅读官方 README、docs/AI_INSTALL.md、docs/AGENT_INTEGRATIONS.md 和
agent-kit/skills/fofamap/SKILL.md。确认操作系统、具体客户端和安装位置；
有歧义时向我确认。先检查已有安装，避免重复环境和重复 MCP 项。
从官方 2.0.3 Release 下载完整源码，使用项目启动器或独立虚拟环境安装，
不修改系统 Python，不下载第三方改包。

保留现有 MCP 配置和密钥，写入前备份。运行 fofamap integrate --list，
只安装当前宿主；先 --dry-run 预览，再实际执行。默认使用安装器生成的
绝对 Python/服务路径。未明确支持的宿主先查官方 MCP 与 Skill 文档，
不猜配置位置，不把兼容目录或桥接配置说成原生支持。
如果要另装桥接扩展或需要手动加载，请说明具体步骤再继续。

没有 FOFA 账号时引导我到 https://fofa.info/ 注册并了解 API 与会员能力。
让我在本机 fofamap --setup 向导输入 Key，不要让我在聊天里发送密钥，
不要把密钥写入命令参数、公共 MCP 配置、日志或版本库。
普通查询不要求模型 Key；宿主模型自行分析时也不另配模型 Key。
只有我选择 FofaMap 内置 Agent 时，再引导配置模型服务。

先运行 fofamap --version，确认 2.0.3；再运行
fofamap-mcp --check --expect-version 2.0.3，验证不消耗 FOFA 额度的握手。
核对实际 Python、服务入口、工具数和源码来源，检查已安装 Skill 的版本与内容。
在当前宿主实际列出 MCP 工具，调用 fofa_validate_query 和 fofa_fields。
FOFA 配置完成后可检查 fofa_account；在线查询前向我确认授权表达式与额度，
最多返回1条，关闭存活检测，不扩展范围。

安装过程不要自动扫描、不要公开服务端口、不要修改其他宿主。
如果之后需要 Nuclei，请单独说明依赖及授权要求。
最后汇报主程序版本、MCP 配置位置、传输方式、Skill 位置、实际工具加载，
分别列出完成、失败和需我操作的步骤，不把未通过的检查报告为成功。
```

## 已有程序：一条命令安装当前宿主

在 FofaMap 安装目录使用本地启动器，或注册短命令后运行：

```bash
fofamap integrate --list
fofamap integrate --agent codex --dry-run
fofamap integrate --agent codex
fofamap-mcp --check --expect-version 2.0.3
fofamap integrate --agent codex --check-stale
```

将 `codex` 替换为 `integrate --list` 中当前客户端的标识。Windows 未注册命令时使用 `.\start.bat integrate ...`；macOS/Linux 使用 `bash start.sh integrate ...`。只做项目级集成时增加 `--scope project --project-root /path/to/project`，注意部分客户端的 MCP 配置始终是用户级。

安装器会保留已有其他服务并备份修改的配置；无法安全解析时停止。同名非托管 Skill 不会默认覆盖。安装后刷新或重启当前宿主，再验证实际加载。详细恢复、卸载与客户端边界见[集成文档](AGENT_INTEGRATIONS.md)。

## 选择 MCP 传输

| 方式 | 启动方式 | 宿主接入 |
| --- | --- | --- |
| stdio，本机默认 | `fofamap-mcp` | 宿主启动安装器生成的绝对 Python / 服务路径 |
| Streamable HTTP | `fofamap-mcp --transport streamable-http --host 127.0.0.1 --port 8001` | `http://127.0.0.1:8001/mcp` |
| 旧版 SSE | `fofamap-mcp --transport sse --host 127.0.0.1 --port 8002` | `http://127.0.0.1:8002/sse` |

`http` 是 Streamable HTTP 的别名。HTTP 服务启动后可在另一个终端运行：

```bash
fofamap-mcp --check-url http://127.0.0.1:8001/mcp
```

这些检查不替代宿主加载验证或 FOFA 鉴权。远程监听需要配置服务鉴权，详见[传输与安全](USER_GUIDE.md#transports)。

## 通用 .skill 包

[下载 fofamap.skill](../agent-kit/fofamap.skill)。包内只有 Skill、引用资料与元数据，不含配置或密钥；原生导入按钮取决于宿主。也可导出或只导入 Skill：

```bash
# 导出目标文件必须不存在
fofamap integrate --export-skill ./fofamap.skill
fofamap integrate --agent codex --import-skill ./fofamap.skill --dry-run
fofamap integrate --agent codex --import-skill ./fofamap.skill
```

不支持 `.skill` 导入的宿主按其官方目录规则安装。LM Studio 需扩展加载 Skill；Pi 的原生 Skill 与 MCP 桥接是不同能力。

## 升级后核验

一键安装器安装的环境使用 `fofamap --update`；手动 pip 安装沿用原包管理方式。更新后重新连接 MCP 并检查 Skill 是否过期：

```bash
fofamap-mcp --check --expect-version 2.0.3 --expect-build-date 2026-12-29
fofamap integrate --agent codex --check-stale --json
```

更换宿主标识后可核对其他安装；检查失败时按输出修复，不要忽略内容哈希不一致或将旧版服务视为已更新。
