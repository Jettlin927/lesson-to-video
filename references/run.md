# 安装与运行

把整个 lesson-to-video 文件夹解压到 DSH 对应用户的 skills 目录，或项目的 .agents/skills/。每次新对话，在技能目录执行启动检查。

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/start.ps1 -Workspace "本次教案目录"
```

启动器查找 Python 3.10 及以上版本，缺少时通过 winget 安装 Python 3.12。它在用户目录 ~/.lesson-to-video/runtime 创建专用虚拟环境，补 pip，逐项安装缺少或实际功能检查失败的依赖，再启动浏览器并检查 FFmpeg。后续所有 Python 命令都使用输出中 python 字段给出的完整路径，PowerShell 使用调用运算符，例如 `& "$runtimePython" scripts/extract.py 教案.pdf 制作目录`，其中变量应设置为报告中的路径。

重复运行会复用同一个环境，兼容版本且实际功能通过的包保持现有版本。空环境优先安装够用的 PyMuPDF 1.x，已有可用 2.x 则直接复用。检查没有通过时继续处理报告中的具体失败项，安装完成后重新检查。缺少 Python 且 winget 也不存在时，安装官方 Python 3.12 后重试。用 `-CheckOnly` 可只检查已有运行环境。不要把 ~/.lesson-to-video/runtime 放进发行包。

直接使用已有 Python 的环境仍可运行 `python scripts/doctor.py --workspace "教案目录" --fix`。安装失败会显示包管理器的错误摘要。浏览器优先复用可启动的 Edge 或 Chrome，均不可用时才下载 Chromium。网页取图和录制请使用检查报告指定的 `--channel` 及 FFmpeg 路径。登录页面在用户可操作的浏览器中完成登录并截图。

首次配置缺什么就向用户要什么。用户直接把 Key 发来后，由 agent 保存到本机用户目录的私有 `.env`，只回报检查结果。示例文件中的空值或含占位符的地址不能用于实际请求。Base URL 使用当前业务空间的百炼原生 API 根地址，可在控制台确定本空间所在地域。[阿里云业务空间接口地址说明](https://help.aliyun.com/zh/model-studio/voice-clone-design-http-api)

agent 可启动 `python scripts/doctor.py --configure-stdin`，通过进程的标准输入传一个 JSON 对象，字段为 `api_key`、`base_url`，只传用户这次给出的字段。脚本会合并写入并复查。若用户希望自己在本机输入，则用 `python scripts/doctor.py --configure` 的隐藏输入提示。普通运行的配置读取优先级为当前进程环境变量、用户目录下的私有 `.env`、已有 `config.json`。

## 展示风格与制作 HTML

打开随包的 [风格选型页](../assets/style-picker/index.html)，或运行以下命令把页面放入课程目录。选型页可离线打开，36 套风格展示相同的样稿，并可切换同一张截图的三种图文编排，可按类别筛选、切换页型或并排对比；「放大」后左侧是全部样页的缩略图，点哪页看哪页（↑ ↓ 也能翻）。

```powershell
python scripts/style_picker.py "D:/课程/选模板.html"
```

如有教案，先摘取有代表性的几页做成独立的 sample.json，字段同 lesson.json，保留图片相对路径。生成命令加 `--sample 样稿目录/sample.json`，各风格即使用该课题的相同样页；此时只制作小样。

请用户在页面明确选用风格，把复制的选择发回对话，或上传下载的 JSON 回执。取得本课选择后，提取文案、准备逐页讲稿和截图，再生成整课。

```powershell
python scripts/extract.py "D:/课程/教案.pdf" "D:/课程/制作"
python scripts/html_deck.py "D:/课程/制作/lesson.json" "D:/课程/制作/课程.html" --selection "D:/课程/课程风格选择.json"
```

`extract.py` 会按顺序导出 `教材.md`，同时自动抽取 PDF / DOCX 内嵌原图到 `extracted-images/`。用户在对话中明确指定了风格时，可将 `--selection` 换为 `--template` 加[对应风格 ID](templates.md)。网页取图使用 `capture.py URL 输出.png --channel auto --dismiss --aspect 16:9`（重交互站点卡骨架屏时加 `--headed`），已内置字体超时保护和 CDP 截图兜底。暂缺图也先交 HTML 并列出补图清单；用户要求跳过缺图时可加 `--skip-missing` 降级为纯文字页。

## 出片：老用户直出 vs 审稿后出片

- **老用户复用（本机已有有效百炼配置和已保存音色，且课件无待补截图）**：选完风格生成 HTML 后，可直接加 `--direct` 一步出片，无需再多停一轮确认：

```powershell
python scripts/render.py --html "$reviewedHtml" --output "D:/课程/成片-v1" --direct --install-jianying
```

- **首次使用 / 缺配置或音色 / 用户要求先审稿**：先交付 HTML 请用户审阅并补齐配置与音色，收到用户对当前完整版本的明确批准后，由 agent 把用户的实际答复传入记录命令，再正式出片：

```powershell
python scripts/review.py approve --html "$reviewedHtml" --confirmation "$userReply"
python scripts/review.py check --html "$reviewedHtml"
python scripts/render.py --html "$reviewedHtml" --output "D:/课程/成片-v1" --install-jianying
```

`--direct` 仅在本机已同时存在有效 `api_key`、`base_url`、`model`、`voice` 且 HTML 无缺图占位时允许运行；首次使用仍受审稿与音色确认门禁保护。批准记录绑定该 HTML 的文件内容。复用已保存的克隆音色，首次使用新音色前先运行 `voice.py audition` 生成短样音确认，再按[阿里云配音](voice.md)完成录制。

录制使用 HTML 内的逐页讲稿。阿里云逐句合成，每句的真实采样时长就是画面的时钟：句子再按逗号拆成小句，与页面上的要点、表格行、公式行、提醒条按顺序匹配，讲到哪条揭示哪条，截图页按 `focus` 框或方位词推镜。浏览器按这些状态逐个绘制不同画面，FFmpeg 按精确帧数拼接，旁白按采样点放到每页的固定位置，所以同一份课件每次出片一致、音画不漂移。

输出目录：

| 文件 | 内容 |
| --- | --- |
| `final.mp4` | 1920×1080、25 fps、H.264 + AAC 的成片，字幕已烧录（模板正文字体） |
| `subtitles.srt` | 与成片一致的字幕，可上传到平台做外挂字幕 |
| `storyboard.jpg` | 分镜联系表：每页最多 6 个停留画面，标注时间和停留秒数，交付前先看这张 |
| `timeline.json` | 每页时长、每句落在哪条要点、节拍列表、最长静止时间、字幕垫底情况 |
| `delivery.json` | 汇总、`warnings`（节奏或字幕提醒）、`draft_error`（剪映草稿降级或失败原因） |
| `media/` | 分页旁白 MP3、`narration.wav` 合成音轨、`picture-clean.mp4`（无字幕动画画面） |
| `jianying-draft/` | 剪映草稿：无字幕动画画面一条、分页旁白、可编辑字幕；动画片段导入失败时自动退回每页静帧 |

常用开关：

```powershell
# 配音前免费预演：不调用 TTS、不需要批准记录、不出草稿，按每秒约 4.4 字估算节奏
python scripts/render.py --html "$reviewedHtml" --output "D:/课程/预演-v1" --preview
# 只检查讲稿节奏（不开浏览器，几秒）
python scripts/motion.py check "D:/课程/制作/lesson.json" --detail
# 稳定性兜底：静态翻页 / 不烧字幕 / 硬切 / 指定并行绘制进程数
python scripts/render.py --html "$reviewedHtml" --output "D:/课程/成片-v2" --motion off --subtitles none --transition none --workers 1
```

耗时参考：每个不同画面约 50–70 ms，6 分钟课约 2000–3000 张不同画面；4 核以上的电脑默认 2–3 个浏览器进程并行，整片绘制与编码通常在课程时长的 0.5–1 倍之内完成（不含配音）。`--keep-frames` 会保留中间帧方便排查，默认出片后自动清理。交付整个输出目录，包含 HTML、`final.mp4`、`subtitles.srt`、`storyboard.jpg`、`media/` 与 `jianying-draft/`。
