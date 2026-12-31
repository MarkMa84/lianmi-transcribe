# 炼蜜转写总结 · agent 安装引导（给用户的 agent 读）

> 用户对自己的 agent 说「帮我配好炼蜜」时，按这份指引带用户走完。
> 所有 key 一律用户自备；本文件不含开发方私有信息。

## 0. 前置

需要一台能运行 Python 3.10+ 和命令行、能读写文件的机器；处理视频或超长音频还要安装 `ffmpeg`。核心代码只用标准库，不需要 `pip install`。用户最好已经有一个能执行 shell、能读写文件的 agent（如 OpenClaw、Claude Code），没有的话先帮用户挂一个。

## 1. 申请并配置 DeepSeek key

1. 到 `https://platform.deepseek.com` 注册、登录。
2. 进「API Keys」创建 key（形如 `sk-xxxxxxxx`，只显示一次，让用户存好）；按量计费，先确认账户可用。
3. 填进 `config.yaml`：
   - `deepseek.api_key`：DeepSeek key（用于路线 B ASR、OCR，也可作为 LLM 回退 key）。
   - `search.api_key`：同样填这把 DeepSeek key。**当前版本搜索 key 单独读取，不填则事实段全部标【未核实】**。
   - `llm.api_key`：可留空，自动沿用 `deepseek.api_key`；若用其他 OpenAI 兼容接口，再改 `llm.api_base/model/api_key`。
   - 也可以直接 `export DEEPSEEK_API_KEY=...`，让 DeepSeek 与搜索共用这一把。

验证 key（返回 JSON 即通；401 是 key 错）：

```bash
curl -s https://api.deepseek.com/v1/tools/search \
  -H "Authorization: Bearer 你的key" -H "Content-Type: application/json" \
  -d '{"query":"test"}' | head -c 200
```

如果这个接口暂时不可用，先检查 DeepSeek 账号权限和网络；不要编造搜索结果。

## 2. 选 ASR 路线（问用户一句）

| 路线 | 适合谁 | 要注册/准备什么 | 音频去向 |
|------|--------|-----------------|----------|
| A 免费云 | 不想按量付费、愿意注册 Cloudflare | Cloudflare 账号 + Account ID + API Token | 送 Cloudflare；超额/失败自动切 DeepSeek 兜底 |
| B DeepSeek 云 | 不想多注册其他平台 | 只要 DeepSeek key | 送 DeepSeek |
| C 本地部署 | 希望音频尽量不出本机 | 本机装下面任一本地方案及模型 | 本地成功不出本机；失败会按当前代码回落到 A/B（若配有 key） |

- 选 A：把 Cloudflare 的 Account ID 和 API Token 填进 `cloudflare` 段；免费额度与是否超额以 Cloudflare 当期规则为准。
- 选 B：`asr.route: B`，DeepSeek key 已配好即可。
- 选 C：`asr.route: C`，按下一节准备本地工具和模型。若用户要求“绝对不出网”，提醒当前版本在本地失败时会回落云端，需要自行关闭云端 key 或改回退逻辑。

## 3. C 路线当前支持的本地工具

代码按以下顺序尝试；只有检测到可执行文件和模型才会用。

| 工具 | 安装/可执行文件 | 默认模型位置 |
|------|------------------|--------------|
| whisper.cpp | `whisper-cli` 在 PATH，或 `~/whisper.cpp/build/bin/main` | `~/whisper.cpp/models/ggml-base.bin` |
| Vosk | `pip install vosk` | 目录 `~/.cache/vosk-model-small-cn-0.22` |
| sherpa-onnx | `pip install sherpa-onnx` | 目录 `~/.cache/sherpa-onnx-sense-voice`，内有 `model.onnx`、`tokens.txt` |

当前版本的模型路径是固定的；要换模型，改 `transcribe_layer.py` 里的路径或按默认目录放置。三种都没有时，路线 C 会失败并按上面的规则回落。

## 4. 配置与验证

1. `cp config.example.yaml config.yaml`，按第 1 节填 key；按第 2 节设 `asr.route`；选 A 时补 `cloudflare`。
2. 先做无网络输入自检：`python3 lianmi.py "测试一下" -o report.md`。缺 LLM key 时报告会明确写未生成；缺搜索 key 时事实会逐条标【未核实】。
3. 再用一份真实输入跑：文章 URL、本地音视频或图片/PDF，确认转写/正文、三段论和核实标记都有输出。
4. 把结果给用户看，并说明实际使用的路线和任何缺失/回退提示。

## 5. 给 agent 的检查清单

- [ ] 机器有 Python 3.10+；要处理视频/长音频时有 `ffmpeg`。
- [ ] 用户已有一个可执行命令的 agent 环境。
- [ ] `deepseek.api_key` 与 `search.api_key` 都填了同一把 DeepSeek key（或用 `DEEPSEEK_API_KEY` 环境变量）。
- [ ] 问清 ASR 路线（A / B / C），按路线补配置。
- [ ] C 路线：确认本地工具和模型路径，并向用户说明失败回落行为。
- [ ] 先跑自检，再跑真实输入；报告缺哪个 key 必须如实告诉用户。
