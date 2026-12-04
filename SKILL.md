---
name: lesson-to-video
description: 收到 PDF、Word 教案后先拆解大纲并让用户从 36 套风格中选型；若本机已有百炼配置和已保存音色（含声音克隆），选完风格后直接复用音色输出配好音的动效讲解视频、字幕和剪映草稿；首次使用或缺配置/音色/截图时，先交付可编辑 HTML 课件待用户确认并补齐后再出片。适合批量替代人工录课。
---

# 从教案到讲解视频

默认由当前 agent 独立完成一次课程制作。仅当用户明确要求多人协作时才调用子代理。相同页面的截图、讲稿与配音缓存可复用；检查截图用缩略图联系表定位，再放大检查难辨的操作区域，避免无意义地逐张反复目检几十张同质页面。

## 每次新对话的第一个动作

在 Windows 上，从技能所在目录运行 `powershell -NoProfile -ExecutionPolicy Bypass -File scripts/start.ps1 -Workspace "本次教案所在目录"`。新对话都运行一次。后续 Python 命令统一使用报告中的 python 完整路径，包括配置、提取、生成和录制。

1. 启动器检查并补齐所需组件。通过后直接进入教案提取与选型，已有配置和音色自动复用。
2. 检查仍失败时，按[安装说明](references/run.md)处理具体报错，使用报告中的浏览器渠道和 FFmpeg 路径。
3. 缺阿里云配置，可先做课件审稿，录制前再向用户索取缺的字段（或按用户节奏随时写入）。API Key 和 Base URL 需属于同一个百炼业务空间。用户已给出就由 agent 保存，照着 [.env.example](.env.example) 写入当前用户的 `~/.lesson-to-video/.env`，优先通过 `doctor.py --configure-stdin` 写入。避免把 Key 放进命令行参数、课件目录、回复或发行包。
4. 写入或修复后重新运行同一个检查。区分本机配置已就绪和云端已经实际合成。失败时根据具体错误修复；已有有效配置不再询问。

## 教案提取、大纲确认与风格选型

1. 先执行 `python scripts/extract.py 教案.pdf 工作目录`（支持 PDF 和 DOCX）。脚本会按阅读顺序提取文本到 `教材.md`，扫描页导出 PNG，并**自动抽取文档中的内嵌原图**到 `extracted-images/`。逐页核读，提取不完整时补读原件。
2. 参照[课型蓝图与分工模板](references/blueprints.md)判断课型（工具实操 / 方法论 / 案例复盘），先整理一份**极简分镜大纲表**（章节、预计页数、主要页型、计划截图）。
3. 把[离线引导与风格选型页](assets/style-picker/index.html)交给用户打开（已有教案且时间充裕时，也可用 `style_picker.py --sample` 做课题小样）。在同一轮回复中：① 点出 2–3 套贴合本课气质的风格并说明理由（保留全部 36 套自由选择）；② 附上极简分镜大纲，请用户选风格时顺便确认大纲节奏；③ 告知用户点击「选用」后把确认文字或 JSON 回执发回对话。本课已有明确选择就直接沿用。

## 制作 HTML 课件

为教案建工作目录，保留 `教材.md`、`extracted-images/`、`lesson.json` 和实操截图。按教材内容讲解涉及交易、发布或上传样音的操作；课件可采用已有结果或合适的界面示例。

1. **优先复用可靠截图，严控抓图耗时**：
   - 先检查 `extracted-images/` 里是否已有教案自带的清晰原图。
   - 教案没图时，为需要画面的知识点列出控件清单，用 `python scripts/capture.py URL 工作目录/assets/文件.png --channel auto --dismiss --aspect 16:9` 截取真实中文界面。
   - 遇到无头模式卡骨架屏的站点（如可灵等重交互 SPA），直接加 `--headed`；`capture.py` 已内置浏览器自动探测、字体超时保护和 CDP 截图兜底，不要反复手写一次性抓取脚本。
   - 遇到登录墙、付费墙或本机未安装的桌面软件（如剪映客户端）时，**不要死磕伪造**，如实记为 `missing_screenshot`（或仅使用官网公开页并如实注明），把补图清单交给用户决定补图还是跳过。
   - 打开抓到的图片目视核对清晰度、裁切和控件状态；只讲画面里真实看得见的控件，界面已改版时如实同步旁白。
2. **按课型蓝图与语义页型编排**（详见[课型蓝图](references/blueprints.md)与[风格与构图](references/templates.md)）：
   - 长课（超过 12 页）必须用 `section`（章节幕封）划分节奏，避免 30+ 页单调铺平。
   - 工具对比/参数对照用 `table`；提示词公式/命令模板用 `formula`；误区与正确做法用 `comparison`；要点底部可加 `callout` 避坑口诀；实操界面用 `visual-focus` / `visual-split` / `visual-caption`。
   - 严格区分画面短句与口语旁白：投影只留结论、关键词与图，旁白按[分工模板](references/blueprints.md)写成自然口语，禁止照念 PPT。
   - 关键数字用 `metric`（数据大字报）；截图页给要点写方位词或 `focus` 框，出片时镜头会推近讲到的区域。
   - **旁白要让画面跟得上**：按页面要点顺序讲、复用要点里的原词、一句一个动作，整页 3–6 句、15–30 秒（写法见[课型蓝图第四节](references/blueprints.md#四让画面跟着旁白走出片动效的写法)）。写完先运行 `python scripts/motion.py check 工作目录/lesson.json`，几秒内给出每页估算时长、每句对应哪条要点和“画面 X 秒不变”等提醒，按提示改到没有警告再生成 HTML。
3. **生成并交付审阅**：
   - 执行 `python scripts/html_deck.py 工作目录/lesson.json 工作目录/课程.html --selection 回执.json`（或 `--template 风格ID`）。
   - 生成后抽查代表性页面（封面、章节、表格/公式、截图、结尾），把实际 HTML 文件交给用户逐页审阅。浏览器内支持直接改字（自动回写元数据）、切版式、本地换截图、查看全课讲稿并另存新版；重建前保留用户手工修改。
   - 暂缺截图的页面保留占位并附待补截图清单。若用户明确表示“缺图直接跳过/先录”，直接加 `--skip-missing` 重建纯文字降级版，同步调整对应旁白使讲解符合无图画面，再送审或按用户明确批准继续。

## 生成课件后的分支：直接出片 vs 阶段性交付 HTML

运行 `python scripts/voice.py status` 检查本机是否**同时具备**：① 有效的百炼配置（`api_key_configured: true` 且 `base_url` 非空）；② 已保存且可用的音色（`voice` 与 `model` 非空，克隆音色优先默认复用）。

- **路径 A · 已有本地音色与配置（老用户批量直出）**：
  - 若课件**没有待补截图占位**，且用户**没有明确要求“先审 HTML 暂不录制”**，则**不要停在 HTML 等审批**——直接在同一轮复用已保存的音色与配置，调用 `python scripts/render.py --html 课程.html --output 新交付目录 --direct --install-jianying` 出片，本轮直接向用户交付完整讲解视频（`final.mp4`、`subtitles.srt`、`storyboard.jpg`、可编辑 `课程.html` 与 `jianying-draft/`）。
  - 交付时告知用户：若看完视频想改某几页，直接改 HTML 或告诉 agent 改哪页重录，未改动页面的配音全部命中缓存、不重复计费。
- **路径 B · 首次使用 / 缺配置或音色 / 有待补截图 / 用户要求先审稿**：
  - 阶段性停在 HTML，交付可打开的 `课程.html`（及待补截图清单），邀请用户审阅画面、截图与「全课讲稿」，并一次性向用户索取所缺的百炼配置、音色选择（预设或克隆录音）或缺图处理意见。
  - 待缺图已补齐（或用户明确跳过并用 `--skip-missing` 降级）且用户明确表示“这版满意，可以录制”或等效意思后，用 `review.py approve` 记录批准（绑定 HTML 内容 SHA-256），再完成选音色/试听与正式出片。

## 逐页数据 (`lesson.json`)

顶层为 `title` 和 `slides`。每页必填 `title`（≤36 字）、`narration`（口语旁白）、`reference`（出处），以及按版式选用的字段：

- `section`：章节名；`layout`：`cover` / `section` / `statement` / `editorial` / `steps` / `process` / `comparison` / `checklist` / `summary` / `table` / `formula` / `metric` / `visual-split` / `visual-focus` / `visual-caption`。
- `points`：常规页 1–3 条短句（`steps`/`checklist`/`process` 支持 1–4 条，`section`/`table`/`formula` 支持 0–3 条），单条 ≤75 字；可选 `labels`（与 `points` 等长）。`metric` 页必须给 `labels`，每个是 ≤12 字的大数字（如 "8 秒"、"98.6%"、"×4"）。
- `table`：`{"headers": [...], "rows": [[...], ...]}`（2–5 列，1–6 行）；`code`：`{"title": "...", "language": "...", "content": "..."}`；`callout`：单条重点/避坑提示（≤80 字）；`section_number`：章节号（如 `"01"`、`"9-2"`）。
- 已配图：`screenshot`（相对 `lesson.json` 路径）、`source`（URL 或教案页码）、`caption`（≤90 字）；待补图：`missing_screenshot`。
- 可选 `focus`：与 `points` 等长，每项为截图上的比例框 `[x, y, 宽, 高]`（0–1，左上角为原点）或 `null`；讲到该要点时镜头推近并加聚光框。看着截图估计即可，框住控件和它的文字标签。

## 选音色、试听与录制

- **路径 A（本机已有保存音色与配置）**：无需重新询问音色或索要 Key，直接运行 `render.py --html 课程.html --output 新交付目录 --direct --install-jianying`（脚本内部仍会通过 `resolve_voice` 校验云端音色状态）。
- **路径 B（首次使用或经审稿门禁）**：先按[运行说明](references/run.md)用 `review.py` 记录对当前 HTML 的明确批准，再按以下顺序处理声音（命令与细节见[阿里云配音](references/voice.md)）：

1. 用户已指定或本机已记住可用的克隆/预设音色，直接复用匹配的模型和地域。
2. 本机没有选择，运行 `voice.py resolve` 查询当前百炼账号可用的兼容克隆。只有一个可用就自动记住并复用；多个时运行 `voice.py list --compatible` 列出清晰摘要让用户选一次。
3. 没有可复用音色时才问一次：“这次用预设讲解音色，还是用你自己的声音？” 选新克隆时，引导提供本人或已获授权、单人无背景音乐的 WAV/MP3/M4A 录音，告知将上传到阿里云。`voice.py clone` 会自动裁剪首尾静音、限制在 45 秒内并转 24kHz 单声道后创建，且立即保存音色 ID。
4. **首次使用新克隆音色或新选音色时，先用 `voice.py audition` 生成 5–8 秒试听 MP3 发给用户**（可同时启动或确认后启动整片渲染），避免跑完 20 分钟才发现音色不对。
5. 用已批准的 HTML 执行 `render.py --html 课程.html --output 新交付目录`（若本机装有剪映可加 `--install-jianying`）。脚本按阿里云返回的逐句真实时长规划画面：讲到哪条就揭示哪条、讲过的变淡，表格逐行、公式逐行、清单打勾、数字计数，截图页按 `focus` 或方位词推镜；页间 0.4 秒溶解，字幕用模板自己的正文字体放在页脚带。每个不同画面只绘制一次再由 FFmpeg 按精确帧数拼接，同一份课件每次出片一致。输出 `final.mp4`、`subtitles.srt`、`storyboard.jpg`（分镜联系表）、`timeline.json`（每句落点与节拍）、`delivery.json`、`media/` 与 `jianying-draft/`（无字幕动画画面 + 分页旁白 + 可编辑字幕）。
6. 交付前看 `storyboard.jpg` 和 `delivery.json` 的 `warnings`：提示“画面有 X 秒没有变化”或“旁白没有讲到任何要点”的页，按[写法](references/blueprints.md#四让画面跟着旁白走出片动效的写法)改讲稿或补 `focus`，重新送审后再录；未改动页面的配音走缓存，不重复计费。`draft_error` 非空时说明剪映草稿降级或失败，成片不受影响，如实告诉用户。
7. 想在配音前先看节奏，可随时运行 `render.py --html 课程.html --output 预演目录 --preview`：不调用配音、不需要批准记录、不出剪映草稿，按每秒约 4.4 字估算时长，输出左下角带「预演」标记的无声 `preview.mp4` 和分镜联系表。批量量产时每类新课型先预演一次即可。
8. 稳定性开关：`--motion off` 出静态翻页版（仍有字幕与溶解）；`--subtitles none` 不烧字幕；`--transition none` 硬切；`--workers N` 设并行绘制进程数（默认按 CPU 自动取 1–3）。出错时先保留输出目录里的 `delivery.json`/报错信息再重试新目录。

## 不生成 AI 配图

实操课以真实界面截图为准，不用文生图填充画面；画面节奏靠逐句揭示、划重点、推镜和数据大字报来补。只有用户明确要求、且内容是示意性插图（不冒充真实界面）时，才另行讨论生成配图。
