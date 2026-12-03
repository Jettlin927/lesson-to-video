# HTML 风格与逐页构图

先展示[离线选型页](../assets/style-picker/index.html)。当前共有 24 套可直接生成的风格，按清晰商务、纸感编辑、深色技术、温暖叙事和鲜明图形分组。让用户比较同一份教学内容在封面、纯文字、步骤、对比与截图页里的实际效果，再确认本课方向。

每套风格都有独立的封面、文字和图文构图。比如同一张操作截图，在新闻演播中和底部标题条配合，在日式静谧中搭配右侧标题和图下讲解。逐页构图依据教学内容选择，允许同一风格下使用封面（`cover`）、章节幕封（`section`）、观点主张（`statement`）、主次说明（`editorial`）、步骤（`steps`）、流程（`process`）、两项对照（`comparison`）、对比表格（`table`）、公式/代码卡（`formula`）、检查清单（`checklist`）、总结（`summary`）和三种图文页（`visual-focus` / `visual-split` / `visual-caption`），并可在任意页附加 `callout` 重点提示条。整理教案时先参照[课型蓝图](blueprints.md)确定结构，再压缩屏幕文字并写口语旁白。

相邻页面留意阅读节奏，关键结论可以只留一句，操作步骤可以分解，比较内容并列呈现，练习和总结可以改用清单。保留同一课程的视觉一致性；实际截图的控件和状态应保持清楚。

| 分类 | 风格 | 模板 ID | 构图与视觉特点 |
| --- | --- | --- | --- |
| 清晰商务 | 电蓝技术编辑 | awesome-tech | 电蓝分隔、细网格与大幅操作画面。 |
| 纸感编辑 | 米白极简品牌 | awesome-luxury | 米白纸色、细棕线与疏朗的衬线标题。 |
| 纸感编辑 | 归藏 · 墨色杂志 | guizang-magazine | 黑白杂志分栏，窄栏说明配大幅证据图。 |
| 清晰商务 | 归藏 · 瑞士蓝 | guizang-swiss | 蓝白对照、粗标题和瑞士网格对齐。 |
| 深色技术 | 深蓝工程图 | studio-blueprint | 深蓝网格、工程图框线与分步讲解。 |
| 温暖叙事 | 奶油马卡龙 | studio-pastel | 低饱和卡片、柔和边角与轻快阅读节奏。 |
| 清晰商务 | 珊瑚白教学 | alizarin | 珊瑚色横幅与浅底正文，适合明亮投屏。 |
| 深色技术 | 深蓝青绿教学 | midnight-blue | 深底青绿强调，白色操作截图容易辨认。 |
| 鲜明图形 | 包豪斯几何 | studio-bauhaus | 原色、粗线与错位分区，适合强调概念关系。 |
| 清晰商务 | 商务白蓝 | studio-corporate-clean | 白底蓝色侧栏，步骤、对照与成果层级清楚。 |
| 纸感编辑 | 日式静谧 | studio-japanese-minimal | 大留白、细线和朱红标记，强调少量关键句。 |
| 纸感编辑 | 暖纸书刊 | studio-editorial-serif | 纸色底、衬线标题与细密分隔，适合阅读和方法解释。 |
| 鲜明图形 | 明黄硬边 | studio-neo-brutalism | 黄黑配色、粗描边和硬阴影，重点强烈。 |
| 深色技术 | 终端绿字 | studio-terminal-green | 等宽字、细边框与终端式标题，适合技术流程。 |
| 纸感编辑 | 学术讲义 | studio-academic-paper | 书刊式标题、下划分隔与宽正文区，适合严谨解释。 |
| 鲜明图形 | 大胆杂志 | studio-magazine-bold | 粗标题、黑白强对照和大块强调，适合短句主张。 |
| 温暖叙事 | 复古工作室 | studio-midcentury | 橄榄绿、焦糖色和不对称分栏，适合故事与复盘。 |
| 清晰商务 | 新闻演播 | studio-news-broadcast | 深色标题条和高对比信息区，适合规则与关键结论。 |
| 深色技术 | 北境灰蓝 | studio-nord | 冷灰蓝底、柔和边界和安静层次，适合长课。 |
| 鲜明图形 | 孟菲斯拼贴 | studio-memphis-pop | 彩色边框、斜向装饰和轻快模块，适合练习与回顾。 |
| 纸感编辑 | 纸感手记 | awesome-paper-notes | 纸色、细线批注与不对称留白，适合讲思路。 |
| 温暖叙事 | 蓝橙编辑 | awesome-blue-orange | 蓝橙分区、细节注释和非对称标题，适合方法教学。 |
| 温暖叙事 | 柔和浮雕 | awesome-soft-relief | 圆角、低饱和色和轻浮雕层次，适合入门练习。 |
| 纸感编辑 | 朱印留白 | awesome-vermilion | 朱红竖标、书写式标题与空白，适合概念和总结。 |

## 来源与适配

- HTML PPT Studio 新增十二款主题保留其 MIT 样式与授权，并追加本技能的字体、画面和多版式适配。原始文件地址保存在风格注册表，各款可以离线使用。[新增主题来源](../assets/templates/themes/SOURCES.md)
- Awesome 参考款共六种。本地独立实现其编辑、纸感、蓝橙、浮雕和日式留白的视觉原则，来源版本未声明再分发许可，包内保留本地实现与来源记录。[原有参考记录](../assets/templates/awesome/SOURCES.md)
- 归藏两款继续保留杂志与瑞士网格的视觉参考及上游许可记录。[归藏来源](../assets/templates/guizang/ATTRIBUTION.md)
- 已有工程图与马卡龙保留 MIT 作者和适配说明。[HTML PPT Studio 来源](../assets/templates/studio/NOTICE.md)
- 珊瑚白和深蓝青绿继续保留 Jun NOGATA 原模板的 CC0 来源记录。

选型引导参考 Impeccable 的设计上下文、字体与构图原则。展示完整的小型教学片段，让用户能比较结构与阅读节奏，并在接受方向后开始整课制作。[Impeccable](https://github.com/pbakaus/impeccable)
