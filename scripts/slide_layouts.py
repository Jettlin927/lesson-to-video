"""Semantic slide compositions shared by all visual themes."""

import html
import re

TEXT_LAYOUTS = {
    "statement",
    "editorial",
    "steps",
    "process",
    "comparison",
    "checklist",
    "summary",
    "section",
    "table",
    "formula",
}
VISUAL_LAYOUTS = {"visual-split", "visual-focus", "visual-caption"}
LAYOUTS = TEXT_LAYOUTS | VISUAL_LAYOUTS | {"cover"}

CSS = """
.slide:not(.cover) h1 { max-height:none; line-height:1.26; margin:18px 0 20px; }
.slide .content-layout { display:grid; flex:1; min-height:0; gap:22px; }
.slide .content-layout .point { min-width:0; margin:0; background:none; border:0;
  box-shadow:none; border-radius:0; padding:0; font-size:27px; line-height:1.48;
  display:block; flex:initial; }
.slide .content-layout .item { min-width:0; min-height:0; }
.slide .content-layout .item-label { display:block; color:var(--muted); font-size:16px;
  font-weight:700; letter-spacing:.03em; line-height:1.35; margin-bottom:10px; }
.slide .content-layout .item-number { display:block; font-size:18px; color:var(--muted);
  font-variant-numeric:tabular-nums; margin-bottom:12px; font-weight:700; }

/* Statement: single strong thesis */
.slide.layout-statement .content-layout { align-content:center; max-width:1040px; gap:20px; }
.slide.layout-statement .point { font-size:48px; line-height:1.34; letter-spacing:-.8px; }

/* Editorial: asymmetric lead + supporting notes */
.slide.layout-editorial .content-layout { grid-template-columns:1.2fr 1fr; grid-template-rows:repeat(auto-fit, minmax(0, 1fr)); align-content:center; gap:24px 36px; }
.slide.layout-editorial .item:first-child { grid-row:1 / -1; padding:18px 34px 18px 0;
  border-right:1px solid var(--muted); display:flex; flex-direction:column; justify-content:center; }
.slide.layout-editorial .item:first-child .point { font-size:38px; line-height:1.38; }
.slide.layout-editorial .item:not(:first-child) { padding:14px 0; align-self:center;
  border-top:1px solid color-mix(in srgb, var(--muted) 35%, transparent); }
.slide.layout-editorial .item:nth-child(2) { border-top:0; }
.slide.layout-editorial .item:last-child:nth-child(2) { grid-row:1 / -1; }

/* Steps: vertical ordered sequence */
.slide.layout-steps .content-layout { align-content:center; gap:0; }
.slide.layout-steps .item { display:grid; grid-template-columns:64px 1fr; column-gap:22px;
  padding:16px 0; border-top:1px solid color-mix(in srgb, var(--muted) 45%, transparent); align-items:start; }
.slide.layout-steps .item:first-child { border-top-width:2px; border-top-color:currentColor; }
.slide.layout-steps .item-number { grid-row:1 / 3; font-size:30px; margin:0; line-height:1.2; }
.slide.layout-steps .item-label { margin-bottom:4px; }

/* Process: horizontal stages */
.slide.layout-process .content-layout { grid-template-columns:repeat(var(--count),minmax(0,1fr));
  align-items:stretch; align-content:center; gap:36px; }
.slide.layout-process .item { position:relative; padding:22px 20px; border-top:3px solid currentColor;
  background:var(--image-bg); display:flex; flex-direction:column; justify-content:flex-start; }
.slide.layout-process .item:not(:last-child)::after { content:'→'; position:absolute;
  right:-28px; top:50%; transform:translateY(-50%); color:var(--muted); font-size:22px; }
.slide.layout-process .point { font-size:26px; line-height:1.45; }

/* Comparison: two-column contrast */
.slide.layout-comparison .content-layout { grid-template-columns:1fr 1fr; gap:38px; align-items:stretch; }
.slide.layout-comparison .item { padding:28px 28px; border-top:3px solid currentColor;
  background:var(--image-bg); display:flex; flex-direction:column; justify-content:center; }
.slide.layout-comparison .item:nth-child(2) { border-top-style:double; border-top-width:6px; }
.slide.layout-comparison .point { font-size:32px; line-height:1.42; }

/* Checklist: compact verification list */
.slide.layout-checklist .content-layout { align-content:center; gap:14px; max-width:1100px; }
.slide.layout-checklist .item { display:grid; grid-template-columns:32px 1fr; column-gap:20px;
  padding:13px 0; border-bottom:1px solid color-mix(in srgb, var(--muted) 45%, transparent); }
.slide.layout-checklist .check-mark { width:22px; height:22px; border:2px solid currentColor;
  margin-top:6px; border-radius:50%; }
.slide.layout-checklist .item-label { grid-column:2; margin-bottom:4px; }
.slide.layout-checklist .point { grid-column:2; font-size:29px; line-height:1.4; }

/* Summary: takeaway hero + supporting grid */
.slide.layout-summary .content-layout { grid-template-columns:1fr 1fr; grid-template-rows:auto 1fr; align-content:center; gap:20px 32px; }
.slide.layout-summary .item:first-child { grid-column:1 / -1; display:flex; flex-direction:column;
  justify-content:center; padding:0 0 22px; border-bottom:2px solid currentColor; }
.slide.layout-summary .item:first-child .point { font-size:38px; line-height:1.35; }
.slide.layout-summary .item:not(:first-child) { padding-top:6px; }

/* Section divider: chapter transition */
.slide.layout-section .content-layout { align-content:center; gap:20px; max-width:1020px; }
.slide.layout-section .section-badge { font-size:20px; font-weight:700; letter-spacing:.12em;
  color:var(--muted); font-variant-numeric:tabular-nums; text-transform:uppercase; }
.slide.layout-section .section-lead { font-size:50px; line-height:1.22; font-weight:700;
  margin:0; letter-spacing:-.8px; }
.slide.layout-section .section-preview { display:flex; flex-wrap:wrap; gap:14px 28px;
  padding-top:18px; border-top:2px solid currentColor; }
.slide.layout-section .section-preview .point { font-size:23px; color:var(--muted); line-height:1.45; }

/* Table: structured comparison matrix */
.slide.layout-table .content-layout { grid-template-rows:minmax(0,1fr) auto; gap:18px; align-content:center; }
.slide.layout-table .table-wrap { overflow:hidden; border:1px solid color-mix(in srgb, var(--muted) 40%, transparent);
  background:var(--image-bg); }
.slide.layout-table table { width:100%; border-collapse:collapse; table-layout:fixed; }
.slide.layout-table th { text-align:left; padding:14px 18px; font-size:19px; font-weight:700;
  border-bottom:2px solid currentColor; background:color-mix(in srgb, var(--ink) 7%, transparent); }
.slide.layout-table td { padding:13px 18px; font-size:19px; line-height:1.42; vertical-align:top;
  border-top:1px solid color-mix(in srgb, var(--muted) 30%, transparent); overflow-wrap:anywhere; }
.slide.layout-table td:first-child { font-weight:700; }
.slide.layout-table .table-notes { display:grid; grid-template-columns:repeat(var(--count),minmax(0,1fr)); gap:18px; }
.slide.layout-table .table-notes .point { font-size:20px; color:var(--muted); line-height:1.4; }

/* Formula / Code: prompt template or command card + breakdown */
.slide.layout-formula .content-layout { grid-template-columns:1.35fr 1fr; gap:30px; align-items:stretch; }
.slide.layout-formula .content-layout.formula-solo { grid-template-columns:1fr; align-content:center; }
.slide.layout-formula .code-card { display:flex; flex-direction:column; min-height:0;
  background:color-mix(in srgb, var(--ink) 8%, var(--paper)); border:1px solid color-mix(in srgb, var(--muted) 45%, transparent);
  border-left:4px solid currentColor; padding:20px 24px; }
.slide.layout-formula .code-head { display:flex; justify-content:space-between; align-items:center;
  font-size:14px; font-weight:700; color:var(--muted); margin-bottom:12px; letter-spacing:.04em; }
.slide.layout-formula pre { margin:0; flex:1; overflow:hidden; white-space:pre-wrap; word-break:break-word;
  font:22px/1.55 Consolas, 'Cascadia Mono', 'Microsoft YaHei', monospace; color:var(--ink); }
.slide.layout-formula .formula-notes { display:flex; flex-direction:column; justify-content:center; gap:16px; min-height:0; }
.slide.layout-formula .formula-notes .item { padding:12px 0; border-top:1px solid color-mix(in srgb, var(--muted) 40%, transparent); }
.slide.layout-formula .formula-notes .item:first-child { border-top:0; }
.slide.layout-formula .formula-notes .point { font-size:24px; line-height:1.45; }

/* Visual layouts */
.slide.layout-visual-split .content-layout { grid-template-columns:1.75fr 1fr; grid-template-rows:minmax(0,1fr); gap:28px; }
.slide.layout-visual-split .layout-notes { display:flex; flex-direction:column; min-height:0; justify-content:center; gap:14px; }
.slide.layout-visual-split .layout-notes .item { padding:10px 0; border-top:1px solid color-mix(in srgb, var(--muted) 45%, transparent); }
.slide.layout-visual-split .layout-notes .item:first-child { border-top:0; }
.slide.layout-visual-split .layout-notes .point { font-size:24px; }
.slide.layout-visual-focus .content-layout { grid-template-rows:minmax(0,1fr) auto; gap:16px; }
.slide.layout-visual-focus .layout-notes { display:grid; grid-template-columns:repeat(var(--count),minmax(0,1fr)); gap:20px; }
.slide.layout-visual-focus .point { font-size:22px; }
.slide.layout-visual-caption .content-layout { grid-template-columns:1fr 1.75fr; grid-template-rows:minmax(0,1fr); gap:32px; }
.slide.layout-visual-caption .layout-notes { grid-column:1; grid-row:1; display:flex;
  flex-direction:column; min-height:0; justify-content:center; gap:14px; }
.slide.layout-visual-caption figure { grid-column:2; grid-row:1; }
.slide.layout-visual-caption .point { font-size:25px; }
.slide .content-layout figure { order:initial; }
.slide .layout-notes .item-label { margin-bottom:5px; font-size:15px; }
.slide .content-layout .layout-notes .item[data-length="long"] .point { font-size:20px; line-height:1.38; }
.slide .content-layout .item[data-length="long"] .point { font-size:24px; }
.slide.layout-statement .content-layout .item[data-length="long"] .point { font-size:38px; }

/* Optional callout strip */
.slide .callout { margin-top:14px; padding:10px 16px; font-size:17px; line-height:1.4;
  border-left:3px solid currentColor; background:color-mix(in srgb, var(--ink) 6%, var(--paper));
  color:var(--ink); flex:none; }
"""


def choose_layout(page, index, previous=None):
    """Use the author's teaching intent, with compatible defaults for old lessons."""
    if page.get("layout"):
        return page["layout"]
    visual = bool(page.get("screenshot") or page.get("missing_screenshot"))
    if index == 0 and not visual:
        return "cover"
    if page.get("table") and not visual:
        return "table"
    if page.get("code") and not visual:
        return "formula"
    title = page["title"]
    points = page.get("points", [])
    count = len(points)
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


def _render_items(page, layout):
    labels = page.get("labels", [])
    items = []
    for index, point in enumerate(page.get("points", [])):
        label = (
            f'<span class="item-label" data-field="label" data-index="{index}" contenteditable="true">'
            + html.escape(labels[index])
            + "</span>"
            if labels
            else ""
        )
        number = f'<span class="item-number">{index + 1:02d}</span>' if layout in {"steps", "process"} else ""
        check = '<span class="check-mark" aria-hidden="true"></span>' if layout == "checklist" else ""
        length = "long" if len(point) > 40 else "short"
        items.append(
            f'<div class="item" data-length="{length}">'
            + number
            + check
            + label
            + f'<p class="point" data-field="point" data-index="{index}" contenteditable="true">'
            + html.escape(point)
            + "</p></div>"
        )
    return items


def render_layout(page, layout, figure=""):
    items = _render_items(page, layout)
    if layout == "section":
        badge_text = page.get("section_number") or page.get("section", "")
        badge = (
            '<div class="section-badge" data-field="section_number" contenteditable="true">'
            + html.escape(badge_text)
            + "</div>"
            if badge_text
            else ""
        )
        lead = '<p class="section-lead" data-field="title" contenteditable="true">' + html.escape(page["title"]) + "</p>"
        preview = '<div class="section-preview">' + "".join(items) + "</div>" if items else ""
        return '<div class="body content-layout">' + badge + lead + preview + "</div>"

    if layout == "table":
        table = page["table"]
        headers = "".join(
            f'<th data-field="table-header" data-col="{c}" contenteditable="true">{html.escape(cell)}</th>'
            for c, cell in enumerate(table["headers"])
        )
        rows_html = []
        for r, row in enumerate(table["rows"]):
            cells = "".join(
                f'<td data-field="table-cell" data-row="{r}" data-col="{c}" contenteditable="true">{html.escape(cell)}</td>'
                for c, cell in enumerate(row)
            )
            rows_html.append(f"<tr>{cells}</tr>")
        table_markup = (
            '<div class="table-wrap"><table><thead><tr>'
            + headers
            + "</tr></thead><tbody>"
            + "".join(rows_html)
            + "</tbody></table></div>"
        )
        notes = (
            f'<div class="table-notes" style="--count:{len(items)}">' + "".join(items) + "</div>"
            if items
            else ""
        )
        return '<div class="body content-layout">' + table_markup + notes + "</div>"

    if layout == "formula":
        code = page["code"]
        if isinstance(code, str):
            code = {"content": code}
        code_title = code.get("title") or "公式 / 模板"
        code_lang = code.get("language") or ""
        head = (
            '<div class="code-head">'
            f'<span data-field="code-title" contenteditable="true">{html.escape(code_title)}</span>'
            + (f"<span>{html.escape(code_lang)}</span>" if code_lang else "")
            + "</div>"
        )
        card = (
            '<div class="code-card">'
            + head
            + '<pre data-field="code-content" contenteditable="true">'
            + html.escape(code["content"])
            + "</pre></div>"
        )
        solo_class = "" if items else " formula-solo"
        notes = '<div class="formula-notes">' + "".join(items) + "</div>" if items else ""
        return f'<div class="body content-layout{solo_class}">' + card + notes + "</div>"

    contents = "".join(items)
    if figure:
        contents = figure + '<div class="layout-notes">' + contents + "</div>"
    return '<div class="body content-layout" style="--count:' + str(max(1, len(items))) + '">' + contents + "</div>"
