"""Semantic slide compositions shared by all visual themes."""

import html
import re

TEXT_LAYOUTS = {
    "statement",
    "quote",
    "editorial",
    "steps",
    "process",
    "comparison",
    "checklist",
    "summary",
    "section",
    "table",
    "formula",
    "metrics",
}
VISUAL_LAYOUTS = {"visual-split", "visual-focus", "visual-caption"}
LAYOUTS = TEXT_LAYOUTS | VISUAL_LAYOUTS | {"cover"}

CSS = """
.slide:not(.cover) h1 { max-height:none; line-height:1.22; margin:16px 0 18px; }
.slide .content-layout { display:grid; flex:1; min-height:0; gap:22px; position:relative; z-index:1; }
.slide .content-layout .point { min-width:0; margin:0; background:none; border:0;
  box-shadow:none; border-radius:0; padding:0; font-size:26px; line-height:1.48;
  display:block; flex:initial; }
.slide .content-layout .item { min-width:0; min-height:0; }
.slide .content-layout .item-label { display:inline-block; color:var(--accent, var(--muted));
  font:700 13px/1.2 var(--font-mono, Consolas, 'Microsoft YaHei UI', monospace);
  letter-spacing:.08em; text-transform:uppercase; margin-bottom:10px; }
.slide .content-layout .item-number { display:block; font:700 22px/1 var(--font-mono, Consolas, monospace);
  color:var(--accent, var(--muted)); font-variant-numeric:tabular-nums; margin-bottom:12px; }

/* Statement: single strong thesis */
.slide.layout-statement .content-layout { align-content:center; max-width:1040px; gap:18px; }
.slide.layout-statement .point { font-size:46px; line-height:1.32; letter-spacing:-.02em; font-weight:700; }

/* Quote: editorial pull-quote with giant quotation mark */
.slide.layout-quote .content-layout { align-content:center; max-width:1020px; padding-left:44px;
  border-left:4px solid var(--accent, currentColor); position:relative; gap:16px; }
.slide.layout-quote .quote-mark { position:absolute; top:-28px; left:28px; font:700 120px/1 Georgia, serif;
  color:var(--accent, currentColor); opacity:.16; pointer-events:none; user-select:none; }
.slide.layout-quote .point { font-family:var(--font-display, var(--font-body)); font-size:40px;
  line-height:1.42; letter-spacing:-.015em; }

/* Editorial: asymmetric lead + supporting notes */
.slide.layout-editorial .content-layout { grid-template-columns:1.22fr 1fr; grid-template-rows:repeat(auto-fit, minmax(0, 1fr)); align-content:center; gap:20px 32px; }
.slide.layout-editorial .item:first-child { grid-row:1 / -1; padding:26px 32px;
  background:var(--surface, var(--image-bg)); border:1px solid var(--line, color-mix(in srgb, var(--muted) 30%, transparent));
  border-top:4px solid var(--accent, currentColor); border-radius:var(--radius, 8px);
  box-shadow:var(--card-shadow, 0 8px 24px rgba(0,0,0,.05));
  display:flex; flex-direction:column; justify-content:center; }
.slide.layout-editorial .item:first-child .point { font-size:34px; line-height:1.38; font-weight:600; }
.slide.layout-editorial .item:not(:first-child) { padding:18px 22px; align-self:center;
  background:var(--surface, var(--image-bg)); border:1px solid var(--line, color-mix(in srgb, var(--muted) 26%, transparent));
  border-radius:var(--radius, 8px); }
.slide.layout-editorial .item:last-child:nth-child(2) { grid-row:1 / -1; }

/* Steps: vertical ordered sequence */
.slide.layout-steps .content-layout { align-content:center; gap:12px; }
.slide.layout-steps .item { display:grid; grid-template-columns:68px 1fr; column-gap:20px;
  padding:16px 22px; background:var(--surface, var(--image-bg));
  border:1px solid var(--line, color-mix(in srgb, var(--muted) 28%, transparent));
  border-left:4px solid var(--accent, currentColor); border-radius:var(--radius, 8px); align-items:center; }
.slide.layout-steps .item-number { grid-row:1 / 3; font-size:30px; margin:0; line-height:1; }
.slide.layout-steps .item-label { margin-bottom:4px; }

/* Process: horizontal stages */
.slide.layout-process .content-layout { grid-template-columns:repeat(var(--count),minmax(0,1fr));
  align-items:stretch; align-content:center; gap:28px; }
.slide.layout-process .item { position:relative; padding:24px 22px;
  background:var(--surface, var(--image-bg));
  border:1px solid var(--line, color-mix(in srgb, var(--muted) 28%, transparent));
  border-top:4px solid var(--accent, currentColor); border-radius:var(--radius, 8px);
  box-shadow:var(--card-shadow, 0 8px 24px rgba(0,0,0,.05));
  display:flex; flex-direction:column; justify-content:flex-start; }
.slide.layout-process .item-number { font-size:36px; margin-bottom:14px; }
.slide.layout-process .item:not(:last-child)::after { content:'→'; position:absolute;
  right:-22px; top:50%; transform:translateY(-50%); color:var(--accent, var(--muted));
  font:700 20px/1 var(--font-mono, monospace); }
.slide.layout-process .point { font-size:24px; line-height:1.45; }

/* Comparison: two-column contrast */
.slide.layout-comparison .content-layout { grid-template-columns:1fr 1fr; gap:28px; align-items:stretch; }
.slide.layout-comparison .item { padding:30px 28px; border-radius:var(--radius, 8px);
  background:var(--surface, var(--image-bg));
  border:1px solid var(--line, color-mix(in srgb, var(--muted) 30%, transparent));
  border-top:4px solid var(--muted); display:flex; flex-direction:column; justify-content:center;
  box-shadow:var(--card-shadow, 0 8px 24px rgba(0,0,0,.05)); }
.slide.layout-comparison .item:nth-child(2) { border-top-color:var(--accent, currentColor);
  background:var(--accent-soft, var(--surface, var(--image-bg))); }
.slide.layout-comparison .point { font-size:30px; line-height:1.44; }

/* Checklist: compact verification list */
.slide.layout-checklist .content-layout { align-content:center; gap:12px; max-width:1120px; }
.slide.layout-checklist .item { display:grid; grid-template-columns:34px 1fr; column-gap:18px;
  padding:15px 22px; background:var(--surface, var(--image-bg));
  border:1px solid var(--line, color-mix(in srgb, var(--muted) 28%, transparent));
  border-radius:var(--radius, 8px); align-items:center; }
.slide.layout-checklist .check-mark { width:24px; height:24px; border:2px solid var(--accent, currentColor);
  border-radius:6px; position:relative; }
.slide.layout-checklist .check-mark::after { content:'✓'; position:absolute; inset:0;
  display:grid; place-items:center; font:700 14px/1 sans-serif; color:var(--accent, currentColor); }
.slide.layout-checklist .item-label { grid-column:2; margin-bottom:4px; }
.slide.layout-checklist .point { grid-column:2; font-size:27px; line-height:1.38; }

/* Summary: takeaway hero + supporting grid */
.slide.layout-summary .content-layout { grid-template-columns:1fr 1fr; grid-template-rows:auto 1fr; align-content:center; gap:18px 26px; }
.slide.layout-summary .item:first-child { grid-column:1 / -1; display:flex; flex-direction:column;
  justify-content:center; padding:24px 28px; border-radius:var(--radius, 8px);
  background:var(--accent-soft, var(--surface, var(--image-bg)));
  border-left:5px solid var(--accent, currentColor); }
.slide.layout-summary .item:first-child .point { font-size:34px; line-height:1.36; font-weight:700; }
.slide.layout-summary .item:not(:first-child) { padding:18px 22px; background:var(--surface, var(--image-bg));
  border:1px solid var(--line, color-mix(in srgb, var(--muted) 28%, transparent)); border-radius:var(--radius, 8px); }

/* Section divider: dramatic full-bleed chapter transition */
.slide.layout-section { background:var(--section-bg, #15191d) !important; color:var(--section-ink, #f5f5f2) !important; }
.slide.layout-section .topline { color:color-mix(in srgb, var(--section-ink, #fff) 65%, transparent) !important; border-color:color-mix(in srgb, var(--section-ink, #fff) 18%, transparent) !important; }
.slide.layout-section .reference { color:color-mix(in srgb, var(--section-ink, #fff) 50%, transparent) !important; border-color:color-mix(in srgb, var(--section-ink, #fff) 16%, transparent) !important; }
.slide.layout-section .section-watermark { position:absolute; right:52px; bottom:32px;
  font:800 200px/0.85 var(--font-mono, Consolas, monospace); letter-spacing:-.06em;
  color:var(--section-accent, var(--accent, #fff)); opacity:.14; pointer-events:none; user-select:none; z-index:0; }
.slide.layout-section .content-layout { align-content:center; gap:20px; max-width:980px; }
.slide.layout-section .section-badge { display:inline-flex; align-items:center; gap:10px;
  font:700 15px/1 var(--font-mono, Consolas, monospace); letter-spacing:.14em;
  color:var(--section-accent, #7dd3fc); text-transform:uppercase; }
.slide.layout-section .section-badge::before { content:''; width:28px; height:2px; background:currentColor; }
.slide.layout-section .section-lead { font-family:var(--font-display, var(--font-body));
  font-size:56px; line-height:1.18; font-weight:700; margin:0; letter-spacing:-.025em;
  color:var(--section-ink, #fff); }
.slide.layout-section .section-preview { display:flex; flex-wrap:wrap; gap:12px 28px;
  padding-top:20px; border-top:1px solid color-mix(in srgb, var(--section-ink, #fff) 24%, transparent); }
.slide.layout-section .section-preview .point { font-size:21px;
  color:color-mix(in srgb, var(--section-ink, #fff) 78%, transparent); line-height:1.45; }

/* Metrics: big KPI stat cards */
.slide.layout-metrics .content-layout { grid-template-rows:minmax(0,1fr) auto; gap:20px; align-content:center; }
.slide.layout-metrics .metrics-grid { display:grid; grid-template-columns:repeat(var(--metric-count, 3), minmax(0,1fr)); gap:22px; align-items:stretch; }
.slide.layout-metrics .metric-card { padding:26px 24px; background:var(--surface, var(--image-bg));
  border:1px solid var(--line, color-mix(in srgb, var(--muted) 28%, transparent));
  border-top:4px solid var(--accent, currentColor); border-radius:var(--radius, 8px);
  box-shadow:var(--card-shadow, 0 10px 26px rgba(0,0,0,.06));
  display:flex; flex-direction:column; justify-content:center; gap:10px; }
.slide.layout-metrics .metric-value { font:800 54px/1.05 var(--font-mono, Consolas, 'Microsoft YaHei UI', monospace);
  color:var(--accent, currentColor); letter-spacing:-.03em; font-variant-numeric:tabular-nums; }
.slide.layout-metrics .metric-label { font-size:20px; font-weight:700; color:var(--ink); line-height:1.3; }
.slide.layout-metrics .metric-detail { font-size:16px; color:var(--muted); line-height:1.45; }
.slide.layout-metrics .metrics-notes { display:grid; grid-template-columns:repeat(var(--count),minmax(0,1fr)); gap:18px; }
.slide.layout-metrics .metrics-notes .point { font-size:20px; color:var(--muted); line-height:1.4; }

/* Table: structured comparison matrix */
.slide.layout-table .content-layout { grid-template-rows:auto auto; gap:20px; align-content:center; }
.slide.layout-table .table-wrap { overflow:hidden; border-radius:var(--radius, 8px);
  border:1px solid var(--line, color-mix(in srgb, var(--muted) 34%, transparent));
  background:var(--surface, var(--image-bg)); box-shadow:var(--card-shadow, 0 10px 26px rgba(0,0,0,.06)); }
.slide.layout-table table { width:100%; border-collapse:collapse; table-layout:fixed; }
.slide.layout-table th { text-align:left; padding:16px 22px; font-size:18px; font-weight:700;
  color:var(--ink); border-bottom:2px solid var(--accent, currentColor);
  background:var(--accent-soft, color-mix(in srgb, var(--ink) 6%, transparent)); }
.slide.layout-table td { padding:16px 22px; font-size:19px; line-height:1.45; vertical-align:top;
  border-top:1px solid var(--line, color-mix(in srgb, var(--muted) 22%, transparent)); overflow-wrap:anywhere; }
.slide.layout-table tbody tr:nth-child(even) td { background:color-mix(in srgb, var(--ink) 2.5%, transparent); }
.slide.layout-table td:first-child { font-weight:700; color:var(--accent, var(--ink)); }
.slide.layout-table .table-notes { display:grid; grid-template-columns:repeat(var(--count),minmax(0,1fr)); gap:18px; }
.slide.layout-table .table-notes .point { font-size:19px; color:var(--muted); line-height:1.4; }

/* Formula / Code: authentic editor-styled card + breakdown */
.slide.layout-formula .content-layout { grid-template-columns:1.38fr 1fr; gap:28px; align-items:center; align-content:center; }
.slide.layout-formula .content-layout.formula-solo { grid-template-columns:1fr; align-content:center; }
.slide.layout-formula .code-card { display:flex; flex-direction:column; min-height:0; overflow:hidden;
  background:var(--surface, var(--image-bg));
  border:1px solid var(--line, color-mix(in srgb, var(--muted) 35%, transparent));
  border-left:4px solid var(--accent, currentColor); border-radius:var(--radius, 8px);
  box-shadow:var(--card-shadow, 0 10px 28px rgba(0,0,0,.07)); }
.slide.layout-formula .code-head { display:flex; justify-content:space-between; align-items:center;
  padding:12px 22px; font:700 12.5px/1 var(--font-mono, Consolas, monospace);
  color:var(--muted); letter-spacing:.06em; border-bottom:1px solid var(--line, color-mix(in srgb, var(--muted) 24%, transparent));
  background:var(--accent-soft, color-mix(in srgb, var(--ink) 4%, transparent)); }
.slide.layout-formula .code-lang { padding:3px 8px; border-radius:999px; background:var(--accent, currentColor); color:var(--paper, #fff); font-size:11px; }
.slide.layout-formula pre { margin:0; padding:24px 26px; overflow:hidden; white-space:pre-wrap; word-break:break-word;
  font:21px/1.68 var(--font-mono, 'Cascadia Mono', Consolas, 'Microsoft YaHei UI', monospace); color:var(--ink); }
.slide.layout-formula .formula-notes { display:flex; flex-direction:column; justify-content:center; gap:14px; min-height:0; }
.slide.layout-formula .formula-notes .item { padding:16px 20px; background:var(--surface, var(--image-bg));
  border:1px solid var(--line, color-mix(in srgb, var(--muted) 26%, transparent)); border-radius:var(--radius, 8px); }
.slide.layout-formula .formula-notes .point { font-size:22px; line-height:1.45; }

/* Visual layouts + Window Frame */
.slide .window-frame { flex:1; min-height:0; display:flex; flex-direction:column; overflow:hidden;
  border-radius:var(--radius, 10px); border:1px solid var(--line, color-mix(in srgb, var(--muted) 35%, transparent));
  background:var(--surface, var(--image-bg)); box-shadow:var(--window-shadow, 0 18px 42px rgba(0,0,0,.14)); }
.slide .window-bar { height:28px; flex:none; padding:0 12px; display:flex; align-items:center; gap:10px;
  background:var(--chrome-bg, color-mix(in srgb, var(--ink) 6%, var(--paper)));
  border-bottom:1px solid var(--line, color-mix(in srgb, var(--muted) 24%, transparent)); }
.slide .window-dots { display:flex; gap:6px; align-items:center; }
.slide .window-dots i { width:9px; height:9px; border-radius:50%; display:block;
  background:color-mix(in srgb, var(--muted) 42%, transparent); }
.slide .window-dots i:first-child { background:#e56b55; opacity:.8; }
.slide .window-dots i:nth-child(2) { background:#e8b347; opacity:.8; }
.slide .window-dots i:nth-child(3) { background:#59b36b; opacity:.8; }
.slide .window-url { font:11.5px/1 var(--font-mono, Consolas, monospace); color:var(--muted);
  overflow:hidden; text-overflow:ellipsis; white-space:nowrap; max-width:75%; }
.slide .window-frame .image-field { flex:1; min-height:0; border:0 !important; box-shadow:none !important;
  border-radius:0 !important; padding:6px !important; background:var(--image-bg); }
.slide.layout-visual-split .content-layout { grid-template-columns:1.75fr 1fr; grid-template-rows:minmax(0,1fr); gap:28px; }
.slide.layout-visual-split .layout-notes { display:flex; flex-direction:column; min-height:0; justify-content:center; gap:14px; }
.slide.layout-visual-split .layout-notes .item { padding:14px 18px; background:var(--surface, var(--image-bg));
  border:1px solid var(--line, color-mix(in srgb, var(--muted) 26%, transparent));
  border-left:3px solid var(--accent, currentColor); border-radius:var(--radius, 8px); }
.slide.layout-visual-split .layout-notes .point { font-size:22px; }
.slide.layout-visual-focus .content-layout { grid-template-rows:minmax(0,1fr) auto; gap:16px; }
.slide.layout-visual-focus .layout-notes { display:grid; grid-template-columns:repeat(var(--count),minmax(0,1fr)); gap:16px; }
.slide.layout-visual-focus .layout-notes .item { padding:12px 16px; background:var(--surface, var(--image-bg));
  border:1px solid var(--line, color-mix(in srgb, var(--muted) 26%, transparent));
  border-top:3px solid var(--accent, currentColor); border-radius:var(--radius, 8px); }
.slide.layout-visual-focus .point { font-size:20px; }
.slide.layout-visual-caption .content-layout { grid-template-columns:1fr 1.75fr; grid-template-rows:minmax(0,1fr); gap:28px; }
.slide.layout-visual-caption .layout-notes { grid-column:1; grid-row:1; display:flex;
  flex-direction:column; min-height:0; justify-content:center; gap:14px; }
.slide.layout-visual-caption .layout-notes .item { padding:14px 18px; background:var(--surface, var(--image-bg));
  border:1px solid var(--line, color-mix(in srgb, var(--muted) 26%, transparent));
  border-left:3px solid var(--accent, currentColor); border-radius:var(--radius, 8px); }
.slide.layout-visual-caption figure { grid-column:2; grid-row:1; }
.slide.layout-visual-caption .point { font-size:23px; }
.slide .content-layout figure { order:initial; }
.slide .layout-notes .item-label { margin-bottom:5px; font-size:12px; }
.slide .content-layout .layout-notes .item[data-length="long"] .point { font-size:19px; line-height:1.38; }
.slide .content-layout .item[data-length="long"] .point { font-size:22px; }
.slide.layout-statement .content-layout .item[data-length="long"] .point { font-size:36px; }

/* Optional callout strip */
.slide .callout { margin-top:12px; padding:10px 16px; font-size:16px; line-height:1.4;
  border-left:4px solid var(--accent, currentColor); border-radius:0 var(--radius, 6px) var(--radius, 6px) 0;
  background:var(--accent-soft, color-mix(in srgb, var(--ink) 6%, var(--paper)));
  color:var(--ink); flex:none; position:relative; z-index:1; }
.slide .callout::before { content:'✦ '; color:var(--accent, currentColor); font-weight:700; }
"""


def choose_layout(page, index, previous=None):
    """Use the author's teaching intent, with compatible defaults for old lessons."""
    if page.get("layout"):
        return page["layout"]
    visual = bool(page.get("screenshot") or page.get("missing_screenshot"))
    if index == 0 and not visual:
        return "cover"
    if page.get("metrics") and not visual:
        return "metrics"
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
        watermark_num = re.search(r"\d+(?:[-.]\d+)?", badge_text)
        watermark = watermark_num.group(0) if watermark_num else "§"
        badge = (
            '<div class="section-badge" data-field="section_number" contenteditable="true">'
            + html.escape(badge_text)
            + "</div>"
            if badge_text
            else ""
        )
        lead = '<p class="section-lead" data-field="title" contenteditable="true">' + html.escape(page["title"]) + "</p>"
        preview = '<div class="section-preview">' + "".join(items) + "</div>" if items else ""
        return (
            f'<div class="section-watermark" aria-hidden="true">{html.escape(watermark)}</div>'
            '<div class="body content-layout">' + badge + lead + preview + "</div>"
        )

    if layout == "quote":
        return '<div class="body content-layout"><span class="quote-mark" aria-hidden="true">“</span>' + "".join(items) + "</div>"

    if layout == "metrics":
        metrics = page["metrics"]
        cards = []
        for idx, m in enumerate(metrics):
            detail = (
                f'<div class="metric-detail" data-field="metric-detail" data-index="{idx}" contenteditable="true">'
                + html.escape(m["detail"])
                + "</div>"
                if m.get("detail")
                else ""
            )
            cards.append(
                '<div class="metric-card">'
                f'<div class="metric-value" data-field="metric-value" data-index="{idx}" contenteditable="true">{html.escape(m["value"])}</div>'
                f'<div class="metric-label" data-field="metric-label" data-index="{idx}" contenteditable="true">{html.escape(m["label"])}</div>'
                + detail
                + "</div>"
            )
        grid = f'<div class="metrics-grid" style="--metric-count:{len(cards)}">' + "".join(cards) + "</div>"
        notes = (
            f'<div class="metrics-notes" style="--count:{len(items)}">' + "".join(items) + "</div>"
            if items
            else ""
        )
        return '<div class="body content-layout">' + grid + notes + "</div>"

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
            + (f'<span class="code-lang">{html.escape(code_lang)}</span>' if code_lang else "")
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
