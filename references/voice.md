# 阿里云配音

配音读取同一份私有配置，默认位于 `~/.lesson-to-video/.env` 和 `config.json`。进程中的 `DASHSCOPE_API_KEY`、`DASHSCOPE_BASE_URL` 优先。音色选择仅把 `model`、`voice`、`voice_kind`、`voice_region` 写入 `config.json`。凭据由 `settings.py` 管理。

## 首次选择与后续复用

先补齐 HTML 的截图，并取得用户对这份文件的明确录制批准。正式出片时，用户已明确指定音色或提出新克隆的，直接执行对应操作；其余情况运行 `resolve`。

1. 已保存的系统音色直接使用。已保存的克隆音色先查询其状态和绑定模型，成功后继续。
2. 没有本地选择时，`resolve` 只读查询账号音色。只有一个兼容且可用的克隆音色时自动保存并复用。存在多个候选时向用户展示并询问一次，再运行 `select` 保存选择。
3. 没有兼容克隆时，引导用户选择系统音色或提供自己的清晰录音创建克隆。用户选择“用默认”后，直接采用普通话预设龙安风悦，保存选择后继续。

```powershell
python scripts/voice.py status
python scripts/voice.py list --compatible
python scripts/voice.py resolve
python scripts/voice.py select --kind preset --model qwen-audio-3.1-tts-plus --voice longanfengyue_v3.1
python scripts/voice.py select --kind cloned --model cosyvoice-v3-plus --voice "已有音色ID"
python scripts/voice.py clone --audio "清晰录音.wav" --prefix teacher --model qwen-audio-3.1-tts-plus
python scripts/voice.py audition --output "样音试听.mp3"
```

自定义配置位置时，把 `--config <config.json路径>` 放在子命令前。用户想比较时，可提供龙安风悦、许南川等官方试听。[Qwen-Audio 系统音色与试听](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-voice-list)

克隆样本使用 WAV、MP3 或 M4A，建议 10～45 秒、包含至少 5 秒连续清晰朗读。`voice.py clone` 默认使用 FFmpeg 自动裁剪首尾静音、限制在 45 秒内并转为 24kHz 单声道 WAV 后上传（可加 `--no-preprocess` 跳过预处理）。创建请求返回的音色 ID 会立即保存，等待部署失败或超时后先查询已保存 ID，避免重复创建。首次启用新克隆音色建议先用 `voice.py audition` 试听确认再整片渲染。[音色复刻指南](https://help.aliyun.com/zh/model-studio/voice-cloning-user-guide)

## 地域、模型与调用

北京和新加坡使用各自的 API Key 和音色。Base URL 可使用原生 `/api/v1` 地址或业务空间专属域名。克隆绑定的模型必须与合成使用的模型一致。当前脚本支持 Qwen-Audio 3.1/3.0、对应地域的 CosyVoice，以及 Qwen3-TTS-Flash 系统音色。系统音色也必须匹配模型。[地域与域名](https://help.aliyun.com/zh/model-studio/regions) · [非实时合成的模型范围](https://help.aliyun.com/zh/model-studio/non-realtime-tts-user-guide)

```powershell
python scripts/render.py --html "课程.html" --output "新交付目录"
```

合成按句请求 WAV，以每句实际 PCM 采样数确定字幕起止时间，再拼接旁白。字幕为句级对齐。配音失败时保留错误信息并停止出片，处理配置或网络后重新运行。脚本缓存按教案旁白、服务地址、模型和音色区分。[Qwen-Audio HTTP 合成接口](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-http-api) · [CosyVoice HTTP 合成接口](https://help.aliyun.com/zh/model-studio/cosyvoice-tts-http-api)

音色查询与创建采用 `voice-enrollment` 接口，系统音色与克隆音色共用同一合成流程。[音色管理 HTTP 接口](https://help.aliyun.com/zh/model-studio/voice-clone-design-http-api)

## 当前验证范围

已完成真实阿里云百炼（`cn-beijing`）鉴权、声音克隆、非实时流式 WAV 合成（按实际 PCM 字节数反推采样数，避开流式 WAV 头占位帧数）、句级字幕对齐、HTML 截帧 → FFmpeg 烧录字幕与柔和转场 → 剪映草稿输出的全链路验证。

## 配音时间轴如何驱动画面

`voice.py` 按句（。！？；和换行）逐句合成，记录每句在 PCM 里的起止采样点并写入缓存旁的 JSON。`render.py` 把这些真实时间当作画面时钟：句内再按逗号和字数分配小句时间，决定要点何时出现、何时划重点、何时推镜。所以讲稿里一句一个动作、少用超长句，画面就会更跟手。缓存键包含讲稿、Base URL、模型和音色，只改了某几页时，其余页直接复用，不重复计费。
