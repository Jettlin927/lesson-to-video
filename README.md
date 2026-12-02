# lesson-to-video · 从教案到讲解视频

把一份 PDF 或 Word 教案交给 DSH、Codex 等能读写本地文件的 agent。你先选课件风格，再逐页审阅带真实操作截图的 HTML 和讲稿。确认满意后，agent 用阿里云百炼配音，生成 MP4、字幕和可继续编辑的剪映草稿。制作可以从一份教案开始，无需准备真人录像。

## 给课程制作人

**先看效果。** 下载并解压技能安装包，在浏览器打开 `assets/style-picker/index.html`。页面可以离线使用，包含 24 套风格。先看「两项对照」，再切到「操作截图」，把喜欢的两套加入对比，就能看到同一段文字、同一张图在不同风格里的实际排版。[下载正式安装包 lesson-to-video.zip](https://github.com/Jettlin927/lesson-to-video/releases/latest/download/lesson-to-video.zip)

**开始做自己的课。** 当前启动和录制流程面向 Windows。把解压后的文件夹和教案放进 agent 能访问的工作区，打开新对话，附上教案，发下面这段话即可。也可以把仓库安装到客户端的技能目录，通过 `lesson-to-video` 调用。

> 请读取这个项目里的 SKILL.md，使用 lesson-to-video 把我附上的教案做成中文讲解视频。先检查环境，让我看样页选风格。整课做好后，把可编辑 HTML 和逐页讲稿发给我。缺图请列出页码和需要的界面，等我确认最终版可以录制，再配音出片。

| 到了哪一步 | 你需要做什么 |
| --- | --- |
| 首次启动 | agent 会检查并安装本机依赖。若提示缺百炼配置，提供同一业务空间的 API Key 和 Base URL。配置保存在本机用户目录。 |
| 选风格 | 打开选型页。点「选用这套风格」后，把确认文字或下载的选择文件发回对话。 |
| 审课件 | 看标题、讲稿和操作截图。agent 会优先寻找真实中文界面；需要登录的界面，可以在自己的浏览器登录或补一张截图。 |
| 录制 | 明确回复「这版满意，可以录制」。已有可用克隆音色会复用；首次选音色可以用预设，也可以按引导提供获授权的清晰样音。 |

交付目录里有 `final.mp4`、`subtitles.srt`、定稿 HTML、`media/` 和 `jianying-draft/`。移交剪映工程时一起保留素材目录。阿里云配音使用你自己的百炼账号。

## 给执行任务的 agent

先读[技能入口](SKILL.md)。每个新对话从技能目录运行启动器，将下面的示例路径换成用户教案所在目录。

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/start.ps1 -Workspace "D:\课程\本次课程"
```

1. 读取检查结果。后续脚本使用报告中 `python` 的完整路径，浏览器渠道和 FFmpeg 路径也取自报告。缺凭据时只索取缺项，按示例字段写入用户目录的私有配置，再复查。[环境、命令和输出](references/run.md) · [配置示例](.env.example)
2. 默认由当前 agent 独立制作。先给风格小样，收到本课明确选择后再生成整课。根据教学目的组织观点、对照、流程、检查和图文页。课件正文与口语讲稿分别编写。[风格与构图](references/templates.md)
3. 为需要演示的动作准备带来源的实际截图。暂缺时交付 HTML 初稿与逐页补图清单。用户反馈修改后，重新提交本版审阅。
4. 收到用户对当前版本的明确批准后，用 `review.py` 记录实际回复。批准绑定 HTML 文件内容。随后解析已有音色或引导首次选择，再调用 `render.py` 生成视频、字幕和剪映工程。[配音与声音克隆](references/voice.md)

模板改编、上游许可和示例截图来源见[模板来源](references/templates.md#来源与适配)和[样页素材说明](assets/style-picker/SOURCES.md)。
