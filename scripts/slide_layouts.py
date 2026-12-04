"""Semantic slide compositions shared by all visual themes.

The markup is deliberately stable: every text item always carries its number,
check mark, optional label and point, so switching layouts in the browser
(editorial ⇄ steps ⇄ process ⇄ checklist ⇄ summary) only changes CSS classes.
Shared CSS lives in assets/compositions/_base.css and _layouts.css; each style
adds its own assets/compositions/<template-id>.css on top.
"""

import html
import re
from pathlib import Path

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
    "metric",
}
VISUAL_LAYOUTS = {"visual-split", "visual-focus", "visual-caption"}
LAYOUTS = TEXT_LAYOUTS | VISUAL_LAYOUTS | {"cover"}

_COMPOSITIONS = Path(__file__).resolve().parent.parent / "assets" / "compositions"
BASE_CSS = (_COMPOSITIONS / "_base.css").read_text(encoding="utf-8")
CSS = (_COMPOSITIONS / "_layouts.css").read_text(encoding="utf-8")

CIRCLED = "①②③④⑤⑥⑦⑧⑨⑩"
BIG_TEXT_LAYOUTS = {"statement", "comparison", "editorial", "summary", "section"}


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


def text_length(text):
    """Visual length: CJK characters count 1, Latin letters/digits count about half."""
    total = 0.0
    for ch in text:
        total += 0.55 if ord(ch) < 0x2E80 else 1.0
    return total


def length_class(text, short=18, long=34):
    size = text_length(text)
    if size <= short:
        return "short"
    if size <= long:
        return "medium"
    return "long"


PHRASE_END = set("，。、；：？！…）」』》,;:?!")


def phrased(text):
    """Wrap clauses in inline-block spans so big Chinese type breaks at punctuation or spaces,
    not in the middle of a word. Plain text (textContent) is unchanged, so editing still works."""
    chunks, current = [], ""
    for ch in text:
        if ch.isspace():
            if current:
                chunks.append(current)
            current = ""
            if chunks and chunks[-1] != " ":
                chunks.append(" ")
            continue
        current += ch
        if ch in PHRASE_END:
            chunks.append(current)
            current = ""
    if current:
        chunks.append(current)
    words = [c for c in chunks if c != " "]
    # Only lock clauses together when every clause is short; a long clause must stay
    # breakable, otherwise balanced wrapping would leave a stub line ("把声音、" / …).
    if len(words) < 2 or max(text_length(w) for w in words) > 12:
        return html.escape(text)
    return "".join(" " if c == " " else '<span class="ph">' + html.escape(c) + "</span>" for c in chunks)


METRIC_VALUE = re.compile(r"^(\D*?)([+\-−]?\d[\d,.]*)(.*)$")


def metric_markup(label):
    """Split a big-number label such as "26 秒" or "×4" into prefix / number / unit spans."""
    match = METRIC_VALUE.match(label.strip())
    if not match:
        return html.escape(label)
    prefix, number, unit = match.groups()
    return ((f'<span class="m-pre">{html.escape(prefix)}</span>' if prefix else "")
            + f'<span class="m-num">{html.escape(number)}</span>'
            + (f'<span class="m-unit">{html.escape(unit)}</span>' if unit else ""))


def metric_width(label):
    """Rough rendered width of a metric label in em, so CSS can shrink long numbers to fit their column."""
    match = METRIC_VALUE.match(label.strip())
    if not match:
        return max(1.0, text_length(label) * 0.62)
    prefix, number, unit = match.groups()
    width = sum(0.42 if ch in ",." else 0.64 for ch in number)
    for ch in prefix + unit:
        width += 0.1 if ch.isspace() else (0.34 if ord(ch) > 0x2E80 else 0.2)
    return round(width + (0.16 if unit else 0) + (0.1 if prefix else 0) + 0.06, 2)


def _render_items(page, layout):
    labels = page.get("labels", [])
    items = []
    for index, point in enumerate(page.get("points", [])):
        label = (
            f'<span class="item-label" data-field="label" data-index="{index}" contenteditable="true"'
            + (f' style="--mw:{metric_width(labels[index])}"' if layout == "metric" else "") + ">"
            + (metric_markup(labels[index]) if layout == "metric" else html.escape(labels[index]))
            + "</span>"
            if labels
            else ""
        )
        items.append(
            f'<div class="item" data-length="{length_class(point)}">'
            f'<span class="item-number" aria-hidden="true">{index + 1:02d}</span>'
            '<span class="check-mark" aria-hidden="true"></span>'
            + label
            + f'<p class="point" data-field="point" data-index="{index}" contenteditable="true">'
            + (phrased(point) if layout in BIG_TEXT_LAYOUTS else html.escape(point))
            + "</p></div>"
        )
    return items


def _code_markup(content):
    """Keep the plain text (and its newlines) intact for editing; only wrap markers for styling."""
    lines = []
    for line in content.split("\n"):
        match = re.match(r"^(\s*)([" + CIRCLED + r"]|\d{1,2}[.、)]|[-*•])(\s*)(.*)$", line)
        if not match:
            lines.append(html.escape(line))
            continue
        lead, mark, gap, rest = match.groups()
        key_match = re.match(r"^([^：:]{1,10})([：:])(.*)$", rest)
        if key_match:
            rest_html = (
                '<span class="code-key">' + html.escape(key_match.group(1) + key_match.group(2)) + "</span>"
                + html.escape(key_match.group(3))
            )
        else:
            rest_html = html.escape(rest)
        lines.append(html.escape(lead) + '<span class="code-mark">' + html.escape(mark) + "</span>"
                     + html.escape(gap) + rest_html)
    return "\n".join(lines)


def _table_density(table):
    rows, cols = len(table["rows"]), len(table["headers"])
    longest = max((text_length(cell) for row in table["rows"] for cell in row), default=0)
    if rows >= 5 or (rows >= 4 and cols >= 4) or longest > 26 or (cols >= 5 and longest > 14):
        return "dense"
    return "comfortable"


def render_layout(page, layout, figure=""):
    items = _render_items(page, layout)
    count = max(1, len(items))
    has_labels = "1" if page.get("labels") else "0"
    if layout == "section":
        badge_text = page.get("section_number") or page.get("section", "")
        kind = "num" if badge_text and re.fullmatch(r"[0-9A-Za-z.·\-\s]{1,5}", badge_text) else "text"
        badge = (
            f'<div class="section-badge" data-kind="{kind}" data-field="section_number" contenteditable="true">'
            + html.escape(badge_text)
            + "</div>"
            if badge_text
            else ""
        )
        lead = (
            f'<p class="section-lead" data-length="{length_class(page["title"], 10, 18)}" data-field="title" contenteditable="true">'
            + phrased(page["title"])
            + "</p>"
        )
        preview = (
            f'<div class="section-preview" style="--count:{count}">' + "".join(items) + "</div>"
            if items else ""
        )
        return (f'<div class="body content-layout" data-labels="{has_labels}" style="--count:{count}">'
                + '<div class="section-head">' + badge + lead + "</div>" + preview + "</div>")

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
            f'<div class="table-wrap" data-density="{_table_density(table)}" '
            f'style="--rows:{len(table["rows"])};--cols:{len(table["headers"])}"><table><thead><tr>'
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
        return (f'<div class="body content-layout" data-labels="{has_labels}" style="--count:{count}">'
                + table_markup + notes + "</div>")

    if layout == "formula":
        code = page["code"]
        if isinstance(code, str):
            code = {"content": code}
        code_title = code.get("title") or "公式 / 模板"
        code_lang = code.get("language") or ""
        head = (
            '<div class="code-head"><span class="code-dots" aria-hidden="true"><i></i><i></i><i></i></span>'
            f'<span class="code-title" data-field="code-title" contenteditable="true">{html.escape(code_title)}</span>'
            + (f'<span class="code-lang">{html.escape(code_lang)}</span>' if code_lang else "")
            + "</div>"
        )
        card = (
            '<div class="code-card">'
            + head
            + '<pre data-field="code-content" contenteditable="true">'
            + _code_markup(code["content"])
            + "</pre></div>"
        )
        solo_class = "" if items else " formula-solo"
        notes = f'<div class="formula-notes" style="--count:{count}">' + "".join(items) + "</div>" if items else ""
        return (f'<div class="body content-layout{solo_class}" data-labels="{has_labels}" style="--count:{count}">'
                + card + notes + "</div>")

    contents = "".join(items)
    if figure:
        contents = figure + f'<div class="layout-notes" style="--count:{count}">' + contents + "</div>"
    return (f'<div class="body content-layout" data-labels="{has_labels}" '
            f'style="--count:{count};--rest:{max(1, count - 1)}">' + contents + "</div>")
