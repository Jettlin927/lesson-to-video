"""Semantic slide compositions shared by all visual themes."""

import html
import re

TEXT_LAYOUTS = {"statement", "editorial", "steps", "process", "comparison", "checklist", "summary"}
VISUAL_LAYOUTS = {"visual-split", "visual-focus", "visual-caption"}
LAYOUTS = TEXT_LAYOUTS | VISUAL_LAYOUTS | {"cover"}

CSS = """
.slide:not(.cover) h1 { max-height:none; line-height:1.3; }
.slide .content-layout { display:grid; flex:1; min-height:0; gap:28px; }
.slide .content-layout .point { min-width:0; margin:0; background:none; border:0;
  box-shadow:none; border-radius:0; padding:0; font-size:29px; line-height:1.5;
  display:block; flex:initial; }
.slide .content-layout .item { min-width:0; min-height:0; }
.slide .content-layout .item-label { display:block; color:var(--muted); font-size:18px;
  line-height:1.4; margin-bottom:15px; }
.slide .content-layout .item-number { display:block; font-size:18px; color:var(--muted);
  font-variant-numeric:tabular-nums; margin-bottom:18px; }
.slide.layout-statement .content-layout { align-content:center; max-width:1030px; gap:26px; }
.slide.layout-statement .point { font-size:52px; line-height:1.35; letter-spacing:-1px; }
.slide.layout-editorial .content-layout { grid-template-columns:1.25fr 1fr; grid-template-rows:1fr 1fr; }
.slide.layout-editorial .item:first-child { grid-row:1 / -1; padding:28px 38px 28px 0;
  border-right:1px solid var(--muted); display:flex; flex-direction:column; justify-content:center; }
.slide.layout-editorial .item:first-child .point { font-size:43px; }
.slide.layout-editorial .item:not(:first-child) { padding:20px 0; align-self:center; }
.slide.layout-editorial .item:last-child:nth-child(2) { grid-row:1 / -1; }
.slide.layout-steps .content-layout { align-content:center; gap:0; }
.slide.layout-steps .item { display:grid; grid-template-columns:70px 1fr; column-gap:25px;
  padding:23px 0; border-top:1px solid var(--muted); }
.slide.layout-steps .item-number { grid-row:1 / 3; font-size:32px; margin:0; }
.slide.layout-steps .item-label { margin-bottom:5px; }
.slide.layout-process .content-layout { grid-template-columns:repeat(var(--count),minmax(0,1fr));
  align-items:center; gap:48px; }
.slide.layout-process .item { position:relative; padding:28px 0; border-top:3px solid currentColor; }
.slide.layout-process .item:not(:last-child)::after { content:'→'; position:absolute;
  right:-38px; top:50%; color:var(--muted); font-size:26px; }
.slide.layout-process .point { font-size:32px; }
.slide.layout-comparison .content-layout { grid-template-columns:1fr 1fr; gap:58px; align-items:stretch; }
.slide.layout-comparison .item { padding:34px 30px; border-top:3px solid currentColor;
  background:var(--image-bg); display:flex; flex-direction:column; justify-content:center; }
.slide.layout-comparison .item:nth-child(2) { border-top-style:double; border-top-width:6px; }
.slide.layout-comparison .point { font-size:35px; }
.slide.layout-checklist .content-layout { align-content:center; gap:22px; max-width:1100px; }
.slide.layout-checklist .item { display:grid; grid-template-columns:34px 1fr; column-gap:22px;
  padding:16px 0; border-bottom:1px solid var(--muted); }
.slide.layout-checklist .check-mark { width:25px; height:25px; border:2px solid currentColor;
  margin-top:8px; border-radius:50%; }
.slide.layout-checklist .item-label { grid-column:2; margin-bottom:6px; }
.slide.layout-checklist .point { grid-column:2; font-size:33px; }
.slide.layout-summary .content-layout { grid-template-columns:1fr 1fr; grid-template-rows:1.3fr 1fr; }
.slide.layout-summary .item:first-child { grid-column:1 / -1; display:flex; flex-direction:column;
  justify-content:center; padding:0 0 30px; border-bottom:2px solid currentColor; }
.slide.layout-summary .item:first-child .point { font-size:44px; }
.slide.layout-summary .item:not(:first-child) { padding-top:10px; }
.slide.layout-visual-split .content-layout { grid-template-columns:1.7fr 1fr; grid-template-rows:minmax(0,1fr); gap:32px; }
.slide.layout-visual-split .layout-notes { display:flex; flex-direction:column; min-height:0; justify-content:space-evenly; gap:16px; }
.slide.layout-visual-split .layout-notes .item { padding:10px 0; border-top:1px solid var(--muted); }
.slide.layout-visual-split .layout-notes .point { font-size:26px; }
.slide.layout-visual-focus .content-layout { grid-template-rows:minmax(0,1fr) auto; gap:20px; }
.slide.layout-visual-focus .layout-notes { display:grid; grid-template-columns:repeat(var(--count),minmax(0,1fr)); gap:24px; }
.slide.layout-visual-focus .point { font-size:24px; }
.slide.layout-visual-caption .content-layout { grid-template-columns:1fr 1.7fr; grid-template-rows:minmax(0,1fr); gap:38px; }
.slide.layout-visual-caption .layout-notes { grid-column:1; grid-row:1; display:flex;
  flex-direction:column; min-height:0; justify-content:space-evenly; gap:16px; }
.slide.layout-visual-caption figure { grid-column:2; grid-row:1; }
.slide.layout-visual-caption .point { font-size:27px; }
.slide .content-layout figure { order:initial; }
.slide .layout-notes .item-label { margin-bottom:7px; font-size:16px; }
.slide .content-layout .layout-notes .item[data-length="long"] .point { font-size:21px; line-height:1.4; }
.slide .content-layout .item[data-length="long"] .point { font-size:26px; }
.slide.layout-statement .content-layout .item[data-length="long"] .point { font-size:40px; }
"""


def choose_layout(page, index, previous=None):
    """Use the author's teaching intent, with compatible defaults for old lessons."""
    if page.get("layout"):
        return page["layout"]
    visual = bool(page.get("screenshot") or page.get("missing_screenshot"))
    if index == 0 and not visual:
        return "cover"
    title = page["title"]
    count = len(page["points"])
    if visual:
        choices = ["visual-split", "visual-focus", "visual-caption"]
        return choices[index % len(choices)]
    if count == 1:
        return "statement"
    if re.search("对比|区别|误区|常见错误|正确.*错误", title) and count == 2:
        return "comparison"
    if re.search("流程|路径|顺序|从.*到", title):
        return "process"
    if re.search("步骤|操作|如何|怎么", title):
        return "steps"
    if re.search("检查|核对|准备|注意|练习|验收", title):
        return "checklist"
    if re.search("总结|回顾|记住|小结|收获", title):
        return "summary"
    # These compositions preserve unordered meaning while changing emphasis.
    return "summary" if previous == "editorial" else "editorial"


def render_layout(page, layout, figure=""):
    labels = page.get("labels", [])
    items = []
    for index, point in enumerate(page["points"]):
        label = ('<span class="item-label" contenteditable="true">' + html.escape(labels[index]) + '</span>') if labels else ""
        number = f'<span class="item-number">{index + 1:02d}</span>' if layout in {"steps", "process"} else ""
        check = '<span class="check-mark" aria-hidden="true"></span>' if layout == "checklist" else ""
        length = "long" if len(point) > 40 else "short"
        items.append(f'<div class="item" data-length="{length}">' + number + check + label + '<p class="point" contenteditable="true">' + html.escape(point) + '</p></div>')
    contents = ''.join(items)
    if figure:
        contents = figure + '<div class="layout-notes">' + contents + '</div>'
    return '<div class="body content-layout" style="--count:' + str(len(items)) + '">' + contents + '</div>'
