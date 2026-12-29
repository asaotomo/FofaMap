# 发行包目录说明 / Release contents

FofaMap 2.0.3 发行包包含完整应用、安装与更新入口、MCP / Skill、示例和中英文说明。首次下载后请完整解压；不要只复制单个启动脚本。

The FofaMap 2.0.3 archive includes the application, installers and updater, MCP / Skill assets, examples and bilingual documentation. Extract the entire archive before launching.

| 文件或目录 / Path | 用途 / Purpose |
| --- | --- |
| `fofamap.py` | 命令行、交互向导与账号配置 / CLI, wizard and setup |
| `mcp_server.py` | MCP 工具、资源与传输 / MCP tools, resources and transports |
| `config/` | 配置加载与默认模板 / Configuration and default templates |
| `core/`、`providers/`、`service/`、`utils/` | 查询、模型、报告、服务与界面 / Application modules |
| `agent-kit/` | Skill、插件和通用 `.skill` 包 / Skills, plugins and import package |
| `scripts/` | 安装修复、自检、命令注册、更新和操作示例 / Installation support, checks and tutorials |
| `start.*`、`install.*` | 各平台启动与安装管理入口 / Launchers and installation managers |
| `README.md`、`README_EN.md` | 产品首页与快速开始 / Overview and quick start |
| `docs/` | 手册、集成指南、安全说明与图片 / Guides, policies and images |
| `examples/` | 示例报告、查询与计划输入 / Sample reports, queries and schedule inputs |
| `pyproject.toml` | 包版本、依赖与命令入口 / Package metadata and entry points |
| `.env.example`、`.gitignore`、`LICENSE` | 环境参数参考、忽略规则与许可证 / Environment reference, ignore rules and license |

`agent-kit` 内的 Skill 目录、插件内副本与 `.skill` 文件用于不同宿主和导入方式，请完整保留。HTML 示例报告使用虚构数据；无需账号即可离线查看。

The Skill directory, plugin copies and `.skill` archive serve different host installation methods and should remain together. Sample HTML reports use synthetic records and work offline without an account.

发行页面提供 `SHA256SUMS`，用于核对下载文件完整性。发布包不包含用户账号、密钥、个人配置、数据库、查询记录或用户报告。运行后生成的这些数据仅属于你的本地环境，分享前请自行脱敏。

Use the release's `SHA256SUMS` to check download integrity. The archive includes no user accounts, secrets, personal settings, databases, query history or user reports. Redact locally generated data before sharing it.

通过安装管理器安装的环境可用 `fofamap --update` 更新。更新保留现有配置、密钥、结果、数据库与虚拟环境；具体行为见[更新说明](USER_GUIDE.md#upgrade)。

Installations made through the manager can use `fofamap --update`. Existing configuration, secrets, results, databases and the virtual environment are retained; see [maintenance](USER_GUIDE_EN.md#upgrade).
