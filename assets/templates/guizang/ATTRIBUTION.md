# 归藏视觉系统参考记录

本地的“墨色杂志”和“瑞士蓝”是面向中文课程的原生 PowerPoint 构图实现。文字、分隔线、色块均为可编辑对象，真实截图按原比例嵌入。

视觉原则参考归藏（GitHub 用户 op7418）的 guizang-ppt-skill。来源固定到提交 `93d21bf4a73a851907a6eb00acbf30618236667a`，于 2026-12-02 核对。上游采用 GNU Affero General Public License v3.0，原始许可正文保存在同目录 `LICENSE.upstream.txt`。

- 电子杂志体系参考衬线标题、纸张与墨色、页眉页脚、非对称图文和明暗节奏。[固定源模板](https://github.com/op7418/guizang-ppt-skill/blob/93d21bf4a73a851907a6eb00acbf30618236667a/assets/template.html)
- 瑞士体系参考无衬线文字、网格、单一高饱和锚点色、直角、细线和字号对比。[固定源模板](https://github.com/op7418/guizang-ppt-skill/blob/93d21bf4a73a851907a6eb00acbf30618236667a/assets/template-swiss.html)
- 页面意图与布局关系参考上游布局说明。[杂志布局说明](https://github.com/op7418/guizang-ppt-skill/blob/93d21bf4a73a851907a6eb00acbf30618236667a/references/layouts.md)、[瑞士布局说明](https://github.com/op7418/guizang-ppt-skill/blob/93d21bf4a73a851907a6eb00acbf30618236667a/references/layouts-swiss.md)

本地 `scripts/style_guizang.py` 的绘制代码独立编写。未引入上游 HTML、CSS、JavaScript、图片、示例文案或品牌标志。为适应课程真实操作截图，图片区域使用保比例显示，具体构图与上游网页模板存在调整。上游作者归属指视觉原则来源，本地课程内容和截图分别保留自身来源。
