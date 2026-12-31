# 炼蜜转写总结 · agent 安装引导（给用户的 agent 读）

> 用户对自己的 agent 说「帮我配好炼蜜」，agent 按这份指引带着用户走。
> 本文件不含任何开发方私有信息；所有 key 一律用户自备，程序绝不内置。

## 一、前置：先有 agent 框架

本项目面向有 AI / agent 基础设施的用户。没有 agent 框架的，先学会挂一个 agent（如 OpenClaw、Claude Code 等任意能执行 shell 命令、能读写文件的 agent），再回来配炼蜜。这是门槛，不是缺陷。

## 二、申请 DeepSeek key（一把 key 通所有）

1. 去 `https://platform.deepseek.com` 注册账号（邮箱即可）。
2. 登录后进「API Keys」页面，点「创建 API Key」，复制形如 `sk-xxxxxxxx` 的字符串（只显示一次，立刻存好）。
3. 充值：按量付费，日常用量很小（见下方成本参考）。
4. 把 key 填进配置文件 `config.yaml` 的 `deepseek.api_key`（同时会用作搜索、ASR、OCR）。

验证生效：

```bash
curl -s https://api.deepseek.com/v1/tools/search \
  -H "Authorization: Bearer 你的key" -H "Content-Type: application/json" \
  -d '{"query":"test"}' | head -c 200
```

返回 JSON（哪怕是空结果）即 key 有效；返回 401 即 key 错。

## 三、ASR 三路线：agent 引导时要问一句「想要哪种」

| 路线 | 适合谁 | 要注册什么 | 成本 |
|------|--------|-----------|------|
| A 免费路线 | 不想花钱、愿意多注册一步 | Cloudflare 账号（cloudflare.com，免费） | 0 元；每天 1 万 Neurons ≈ 约 3.5 小时音频，超额自动兜底 DeepSeek |
| B 怕麻烦路线 | 什么都不想多注册 | 只用 DeepSeek key | 按量付费：日常一天几毛到 1 块；重度（每天 1.5 小时以上）半价期约 6 毛/天、原价约 1 块 2/天 |
| C 本地部署路线 | 不想把声音出网（隐私/离线） | 什么都不用注册，本机装工具 | 0 元；**音频不出本机** |

- 选 A：把 Cloudflare 的 Account ID 和 API Token 填进 `config.yaml` 的 `cloudflare` 段（Cloudflare 控制台 → Workers AI 页面可查）。超额后程序自动切 DeepSeek 并明确告知。
- 选 B：什么都不用多配，DeepSeek key 已够。
- 选 C：见下方硬件参考表，按用户机器情况推荐装哪个。

## 四、C 路线硬件参考表（agent 按用户机器情况推荐）

| 方案 | 模型体积 | 最低硬件 | 大致速度 | 备注 |
|------|----------|----------|----------|------|
| whisper.cpp tiny | 75MB | 纯 CPU 就能跑 | 慢，但能用 | 入门级，准确率一般 |
| whisper.cpp base | 142MB | 纯 CPU 就能跑 | 中等 | 平衡选择 |
| whisper.cpp small | 466MB | 纯 CPU 能跑，建议 8G+ 内存 | 较快 | 准确率明显提升 |
| Vosk 中文 small-cn | ~42MB | 纯 CPU 就能跑 | 实时 | 模型最小，中文日常用语 95%+ |
| sherpa-onnx SenseVoice-small | ~50MB | 纯 CPU 就能跑 | 实时 | 中文最准、最快、最省 |
| Fun-ASR-Nano + SenseVoice | ~200MB | 建议 GPU（CPU 也能跑但慢） | GPU 下极快（RTFx 340x） | 重度使用推荐 |

隐私边界：选 C 路线 = 音频不出本机。

## 五、配置与验证

1. `cp config.example.yaml config.yaml`，按上面填好 key。
2. 跑启动自检：`python3 lianmi.py "测试一下" ` —— 缺哪把 key 会提示，对应段在报告里标明，不会静默跳过。
3. 拿一个真实音频/链接出报告，确认三段论＋核实标记都出来了。

## 六、agent 引导清单（照着问）

- [ ] 用户有没有 agent 框架？没有 ⇒ 先教这个。
- [ ] DeepSeek key 申请了吗？没有 ⇒ 带用户走第二节。
- [ ] 问：ASR 想要哪种路线（A 免费 / B 怕麻烦 / C 本地）？⇒ 按第三节引导。
- [ ] C 路线 ⇒ 按第四节硬件表推荐方案并帮装。
- [ ] 全部配完 ⇒ 跑第五节验证。