# lesson-to-video · 从教案到讲解视频

把一份 PDF 或 Word（`.docx`）教案交给 DeepSeek Harness（DSH）、Codex、Claude Code、Antigravity 等能读写本地文件的 Agent。你先在离线引导页预览并选定课件风格、确认简要分镜大纲，再逐页审阅带真实操作截图的可编辑 HTML 课件与讲稿。确认满意后，Agent 用阿里云百炼配音，输出带柔和转场与防遮挡字幕的 MP4、SRT 字幕和可直接打开的剪映草稿。

## 给课程制作人

**先打开引导与风格选型页。** 在浏览器中打开 [assets/style-picker/index.html](assets/style-picker/index.html)（完全离线可用）。页面包含：
- **实时效果对照**：同一段教案文字如何变成结构化课件页与最终交付包；
- **24 套风格工作台**：可切换封面、对比表格、公式模板、操作截图、检查清单等 10 种样页，支持双风格并排对比与一键导出选择回执；
- **三步上手引导**：内置一键复制开场指令。

**开始做自己的课。** 当前自动启动与剪映安装面向 Windows。把技能文件夹与教案放进 Agent 工作区（或安装到客户端的 skills 目录），打开新对话，附上教案，发下面这段话即可：

> 请读取 lesson-to-video 的 SKILL.md，把我附上的教案做成中文讲解视频。先检查环境，帮我按课型整理一份简要分镜大纲，并让我确认风格。整课做好后把可编辑 HTML 发我审阅，等我明确回复可以录制再试听音色并出片。

| 到了哪一步 | 你需要做什么 |
| --- | --- |
| 首次启动 | Agent 自动检查并安装本机依赖。阿里云百炼配置可在录制前再提供（同一业务空间的 API Key 和 Base URL），保存在本机用户目录。 |
| 选风格 + 看大纲 | 打开离线引导页对比 24 套风格，点「选用」后把确认文字或 JSON 回执发回对话，顺便确认分镜大纲。 |
| 浏览器审稿 | 直接在浏览器点击改字、切版式、本地换截图、点「全课讲稿」通读旁白并保存新版。需要登录的截图可自行补图，也可直接说“缺图先跳过”。 |
| 试听与录制 | 明确回复「这版满意，可以录制」。新克隆音色会自动去静音转 24k 单声道并先出 8 秒试听样音，再生成 `final.mp4`、`subtitles.srt` 与 `jianying-draft/`。 |

## 给执行任务的 Agent

先读[技能入口](SKILL.md)。每个新对话从技能目录运行启动器：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/start.ps1 -Workspace "D:\课程\本次课程"
```

1. 后续脚本统一使用报告中的 `python` 完整路径。[环境、命令和输出](references/run.md) · [配置示例](.env.example)
2. 提取教案（自动抽取 PDF/DOCX 内嵌原图），参照[课型蓝图](references/blueprints.md)输出极简分镜大纲，连同离线选型页交给用户一轮确认。
3. 按确认的风格和课型生成整课 HTML，合理使用章节幕封（`section`）、对比表（`table`）、公式/代码卡（`formula`）、提示条（`callout`）和真实操作截图（`capture.py` 自动探测浏览器并防字体挂死）。[风格与构图](references/templates.md)
4. 收到明确批准后用 `review.py` 绑定 HTML 哈希，通过 `voice.py` 复用/克隆并试听音色，再调用 `render.py` 出片并按需安装到本机剪映草稿目录。[配音与声音克隆](references/voice.md)

模板改编、上游许可和示例截图来源见[模板来源](references/templates.md#来源与适配)和[样页素材说明](assets/style-picker/SOURCES.md)。
