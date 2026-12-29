# 模型目录与离线预设 · Model catalogs and offline presets

## 快速配置

1. 在交互终端执行 `fofamap models --configure`。它无需先验证 FOFA 账号。主菜单中的「设置与维护 → AI 模型配置」和 `fofamap init` 也使用同一套选择器。
2. 选择服务。新配置可直接接受预设地址。检查接口域名后输入模型 Key，留空沿用该服务既有凭据。选择器只读取该接口的元数据。不会生成回答、发送业务内容、拉取本地模型或向第三方模型库转发 Key。
3. 用方向键或输入名称筛选模型，回车确认。已有 ID 优先保留。新配置优先推荐有可比日期的较新对话模型。没有日期时优先展示当前账号能用的内置候选，再沿用接口顺序。模型编号大小与发布时间无必然关系。显式标为非对话、弃用或计划下线的模型不进入推荐列表，仍可手填 ID。
4. 回车确认自动参数。选「调整参数和可选功能」可以自定义预算及接口公开的档位。保存后会设为默认服务，单独指定其他服务的角色和回退策略保留。按 Esc 取消选择。只打开菜单不会改写配置。

`fofamap models` 和 `fofamap models --json` 只读已配置的服务。每次查看或配置时重新获取目录，无后台切换。模型目录不等于生成权限。若接口没有目录、返回空列表或暂时不可用，向导提供原有 ID、离线预设和手填入口。自定义网关和本地服务不套用云服务的候选列表。兼容服务的目录地址通常是配置地址加 `/models`，具体由服务端决定。

## 如何解释参数

- `context_window` 表示接口公开的上下文长度，某些接口只提供输入上限。它和单次最大输出不同。支持的输出上限显示在目录里。新配置的请求预算默认不超过 32,768，若接口上限或已设预算更低则取更低值。可手调至接口上限，应用最多接受 524,288。
- 支持的思考强度从目录读取。强制思考的预设优先选 `low`，如果没有该档则选可用的第一档。保留已选且有效的档位。未公开的能力显示为未知。目录里的 `preset_fields` 标识由预设补充的字段。图像输入、联网检索默认不自动开启。
- `sampling_defaults` 记录服务端公开的 temperature、top_p、top_k 等默认值。让服务端采用其默认采样设置，避免跨协议提交不支持的参数。Ollama 目录对前 16 个本地模型补查详情，详情失败仍保留名称。LM Studio 默认本机服务优先读取原生元数据。
- 目录请求每家最长 12 秒，最多 32 页。遇到重复页标或分页不完整时不声称已经获取完整列表。只向配置的服务请求目录，不跟随重定向。
- 新输入的 Key 用于本次目录读取。留空时保留已有环境变量、系统钥匙串或配置中的凭据。自定义地址不会自动继承原厂 Key。环境变量仍优先于已保存的凭据。设置了 `FOFAMAP_PROVIDERS_JSON` 时请直接在对应环境中管理模型配置。

## 当前预设与官方资料

以下为离线候选，不代表每个账号都有权限。实际可用模型以该账号返回的目录和供应商说明为准。部分服务只公开 ID，部分信息来自模型说明页。

内置候选用于目录暂时不可用时手动选择。保存配置前请以服务商当前目录核对模型 ID、思考档位和输出上限；程序保留已有模型与较低的输出预算。

| 服务 | 首个离线候选 | 凭据变量 | 官方说明 |
|---|---|---|---|
| DeepSeek | `deepseek-flash` | `DEEPSEEK_API_KEY` | [目录与思考档位](https://api-docs.deepseek.com/api/list-models/) |
| OpenAI | `gpt-6.3-astra` | `OPENAI_API_KEY` | [模型目录](https://developers.openai.com/api/reference/resources/models/methods/list/) · [Astra 参数](https://developers.openai.com/api/docs/models/gpt-6.3-astra) · [Sol 参数](https://developers.openai.com/api/docs/models/gpt-6.2-sol) |
| Anthropic | `claude-opus-5-6` | `ANTHROPIC_API_KEY` | [模型目录](https://platform.claude.com/docs/en/api/models/list) · [模型 ID](https://platform.claude.com/docs/en/models/overview) |
| xAI | `grok-4.7` | `XAI_API_KEY` | [目录字段](https://docs.grok.com/developers/rest-api-reference/inference/models) · [模型参数](https://docs.grok.com/developers/models/grok-4.7) |
| Gemini | `gemini-4-carbon` | `GEMINI_API_KEY` | [模型说明](https://aistudio.google.com/docs/models) · [原生目录与限制](https://aistudio.google.com/api-reference/models) |
| Kimi | `kimi-k3.1-pro` | `MOONSHOT_API_KEY` | [模型说明](https://platform.kimi.com/docs/api/models-overview) |
| MiniMax | `MiniMax-M4` | `MINIMAX_API_KEY` | [模型对比](https://platform.minimax.cn/docs/guides/text-models-matrix) · [目录](https://platform.minimax.cn/docs/api-reference/models/openai/list-models) |
| 小米 MiMo | `mimo-v2.6-pro` | `MIMO_API_KEY` | [目录](https://mimo.mi.com/docs/en-US/api/model/list-models-get) · [参数](https://mimo.mi.com/docs/en-US/api/guidance/model-hyperparameters) |
| GLM / 智谱 | `glm-5.4` | `ZHIPU_API_KEY` | [模型升级说明](https://docs.bigmodel.cn/cn/guide/start/migrate-to-glm-new) |
| 硅基流动 | `deepseek-ai/DeepSeek-V4.1-Flash` | `SILICONFLOW_API_KEY` | [官方使用示例](https://docs.siliconflow.cn/docs/usercases/use-siliconcloud-in-clusterflow) |
| Ollama | 读取本机目录 | 默认无 | [模型详情](https://docs.ollama.com/capabilities/thinking) |
| LM Studio | 读取本机目录 | 默认无 | [本地目录](https://lmstudio.ai/docs/developer/rest/list) |

## English

Use `fofamap models --configure` to select a provider and load its live catalog. Press Enter to keep an existing selection or use the suggestion for a new profile. Review and accept the suggested settings or adjust them manually. The wizard prefers dated chat models and falls back to preset order and server order when dates are absent. Catalog access does not prove generation access. Model changes require confirmation.

`fofamap models --json` shows the raw limits, optional sampling defaults and any fields supplied by presets. The initial output budget is capped at 32,768 tokens or a lower published or saved limit. Custom gateways can use a manual ID. Listing models never generates a completion.
