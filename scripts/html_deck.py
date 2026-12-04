"""Build a self-contained, editable 16:9 HTML lesson with embedded screenshots."""

import argparse
import base64
from datetime import datetime
import html
import json
import mimetypes
from pathlib import Path
import re
import struct

from cover_layouts import cover_css
from lesson_data import load_lesson, write_missing_report
from style_catalog import STYLES
from slide_layouts import BASE_CSS, CSS as LAYOUT_CSS, choose_layout, length_class, phrased, render_layout


ROOT = Path(__file__).resolve().parent.parent
COMPOSITIONS = ROOT / "assets" / "compositions"

RUNTIME = """
const metadataElement = document.querySelector('#lesson-metadata');
const lessonMetadata = JSON.parse(metadataElement.textContent);
const slides = [...document.querySelectorAll('section.slide[data-slide]')];
const pageBadge = document.querySelector('#page-badge');
const layoutPicker = document.querySelector('#layout-picker');
const imageInput = document.querySelector('#replace-image-input');
const replaceImageBtn = document.querySelector('#replace-image');
const LAYOUT_LABELS = {
  cover:'封面', section:'章节幕封', statement:'观点主张', editorial:'主次说明',
  steps:'分步操作', process:'流程阶段', comparison:'两项对照', checklist:'检查清单',
  summary:'阶段总结', table:'对比表格', formula:'公式/代码', metric:'数据大字报',
  'visual-split':'图文分栏', 'visual-focus':'大图聚焦', 'visual-caption':'左侧说明'
};
const TEXT_SWAP = ['editorial','steps','process','checklist','summary'];
const VISUAL_SWAP = ['visual-focus','visual-split','visual-caption'];
let current = 0;

function persistMetadata() {
  metadataElement.textContent = JSON.stringify(lessonMetadata, null, 2).replaceAll('<', '\\\\u003c');
}
function fit() {
  document.documentElement.style.setProperty('--scale', Math.min(innerWidth/1280, innerHeight/720));
}
function updateLayoutPicker() {
  const slideData = lessonMetadata.slides[current];
  const layout = slideData.layout;
  let options = [layout];
  if (VISUAL_SWAP.includes(layout)) options = VISUAL_SWAP;
  else if (TEXT_SWAP.includes(layout)) options = TEXT_SWAP;
  else if (layout === 'comparison' && (slideData.points || []).length === 2) options = ['comparison', ...TEXT_SWAP];
  layoutPicker.replaceChildren();
  options.forEach(opt => layoutPicker.add(new Option(LAYOUT_LABELS[opt] || opt, opt)));
  layoutPicker.value = layout;
  layoutPicker.disabled = options.length <= 1;
  const hasFigure = !!slides[current].querySelector('figure');
  replaceImageBtn.hidden = !hasFigure;
}
window.showSlide = function(index) {
  current = Math.max(0, Math.min(slides.length - 1, Number(index)));
  slides.forEach((slide, i) => slide.classList.toggle('active', i === current));
  document.querySelector('#previous').disabled = current === 0;
  document.querySelector('#next').disabled = current === slides.length - 1;
  if (pageBadge) pageBadge.textContent = (current + 1) + ' / ' + slides.length;
  updateLayoutPicker();
};
document.querySelector('#previous').onclick = () => showSlide(current - 1);
document.querySelector('#next').onclick = () => showSlide(current + 1);
layoutPicker.onchange = () => {
  const slideEl = slides[current];
  const slideData = lessonMetadata.slides[current];
  const nextLayout = layoutPicker.value;
  slideEl.classList.remove('layout-' + slideData.layout);
  slideEl.classList.add('layout-' + nextLayout);
  slideData.layout = nextLayout;
  persistMetadata();
};
replaceImageBtn.onclick = () => imageInput.click();
imageInput.onchange = () => {
  const file = imageInput.files && imageInput.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = () => {
    const figure = slides[current].querySelector('figure');
    const field = figure && figure.querySelector('.image-field');
    if (!field) return;
    let shot = field.querySelector('.shot');
    if (!shot) { shot = document.createElement('div'); shot.className = 'shot'; field.replaceChildren(shot); }
    shot.classList.remove('is-missing');
    const bar = shot.querySelector('.shot-bar');
    const img = document.createElement('img');
    img.setAttribute('data-screenshot', '');
    img.onload = () => {
      if (img.naturalWidth && img.naturalHeight) figure.style.setProperty('--ar', (img.naturalWidth / img.naturalHeight).toFixed(4));
    };
    img.src = reader.result;
    img.alt = lessonMetadata.slides[current].caption || lessonMetadata.slides[current].title || '';
    shot.replaceChildren(...(bar ? [bar, img] : [img]));
    delete lessonMetadata.slides[current].missing_screenshot;
    if (!lessonMetadata.slides[current].source) lessonMetadata.slides[current].source = '本地替换截图：' + file.name;
    persistMetadata();
  };
  reader.readAsDataURL(file);
  imageInput.value = '';
};
document.querySelector('#stage').addEventListener('input', event => {
  const target = event.target;
  if (!target.isContentEditable) return;
  const section = target.closest('section.slide[data-slide]');
  if (!section) return;
  const idx = Number(section.dataset.slide);
  const slideData = lessonMetadata.slides[idx];
  const field = target.dataset.field;
  const text = target.textContent.trim();
  if (field === 'title') slideData.title = text;
  else if (field === 'point' && Array.isArray(slideData.points)) slideData.points[Number(target.dataset.index)] = text;
  else if (field === 'label' && Array.isArray(slideData.labels)) slideData.labels[Number(target.dataset.index)] = text;
  else if (field === 'caption') slideData.caption = text;
  else if (field === 'callout') slideData.callout = text;
  else if (field === 'section_number') slideData.section_number = text;
  else if (field === 'table-header' && slideData.table) slideData.table.headers[Number(target.dataset.col)] = text;
  else if (field === 'table-cell' && slideData.table) slideData.table.rows[Number(target.dataset.row)][Number(target.dataset.col)] = text;
  else if (field === 'code-title' && slideData.code && typeof slideData.code === 'object') slideData.code.title = text;
  else if (field === 'code-content') {
    if (typeof slideData.code === 'object' && slideData.code) slideData.code.content = target.textContent;
    else slideData.code = target.textContent;
  }
  persistMetadata();
});
addEventListener('keydown', event => {
  if (event.target.isContentEditable || ['TEXTAREA', 'INPUT', 'SELECT'].includes(event.target.tagName)) return;
  if (document.querySelector('dialog[open]')) return;
  if (['ArrowRight', 'PageDown', ' '].includes(event.key)) { event.preventDefault(); showSlide(current + 1); }
  if (['ArrowLeft', 'PageUp'].includes(event.key)) { event.preventDefault(); showSlide(current - 1); }
  if (event.key === 'Home') showSlide(0);
  if (event.key === 'End') showSlide(slides.length - 1);
});
const notes = document.querySelector('#notes');
const narration = document.querySelector('#narration');
const narrationStats = document.querySelector('#narration-stats');
function updateNarrationStats() {
  const chars = narration.value.replace(/\\s+/g, '').length;
  const secs = Math.max(1, Math.round(chars / 4.2));
  narrationStats.textContent = `当前第 ${current + 1} 页 · 约 ${chars} 字 · 预计 ${secs} 秒`;
}
narration.addEventListener('input', updateNarrationStats);
document.querySelector('#edit-notes').onclick = () => {
  narration.value = lessonMetadata.slides[current].narration || '';
  updateNarrationStats();
  notes.showModal();
};
document.querySelector('#save-notes').onclick = () => {
  lessonMetadata.slides[current].narration = narration.value;
  persistMetadata();
  notes.close();
};
document.querySelector('#close-notes').onclick = () => notes.close();
const allScripts = document.querySelector('#all-scripts');
const scriptList = document.querySelector('#script-list');
const scriptSummary = document.querySelector('#script-summary');
document.querySelector('#view-all-scripts').onclick = () => {
  scriptList.replaceChildren();
  let totalChars = 0;
  lessonMetadata.slides.forEach((s, i) => {
    const text = (s.narration || '').trim();
    totalChars += text.replace(/\\s+/g, '').length;
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'script-row';
    const title = document.createElement('strong');
    title.textContent = `第 ${i + 1} 页 · ${s.title}`;
    const body = document.createElement('span');
    body.textContent = text;
    btn.append(title, body);
    btn.onclick = () => { allScripts.close(); showSlide(i); };
    scriptList.append(btn);
  });
  const mins = (totalChars / 250).toFixed(1);
  scriptSummary.textContent = `共 ${lessonMetadata.slides.length} 页 · 约 ${totalChars} 字 · 预计成片约 ${mins} 分钟（点击任意页可跳转）`;
  allScripts.showModal();
};
document.querySelector('#close-all-scripts').onclick = () => allScripts.close();
document.querySelector('#save-html').onclick = () => {
  document.querySelectorAll('dialog[open]').forEach(d => d.close());
  persistMetadata();
  const blob = new Blob(['<!DOCTYPE html>\\n' + document.documentElement.outerHTML], {type: 'text/html;charset=utf-8'});
  const link = document.createElement('a');
  link.href = URL.createObjectURL(blob); link.download = document.title + '.html'; link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
};
addEventListener('resize', fit);
fit(); showSlide(0);
"""

CN_DIGITS = "零一二三四五六七八九"


def cn_number(n):
    """1 → 一, 12 → 十二, 40 → 四十 (used by seal-style folios)."""
    if n < 10:
        return CN_DIGITS[n]
    if n < 20:
        return "十" + (CN_DIGITS[n % 10] if n % 10 else "")
    if n < 100:
        return CN_DIGITS[n // 10] + "十" + (CN_DIGITS[n % 10] if n % 10 else "")
    return str(n)


def image_size(data):
    """Return (width, height) for PNG, JPEG or WebP bytes using only the standard library."""
    try:
        if data[:8] == b"\x89PNG\r\n\x1a\n":
            return struct.unpack(">II", data[16:24])
        if data[:2] == b"\xff\xd8":
            i = 2
            while i + 9 < len(data):
                if data[i] != 0xFF:
                    i += 1
                    continue
                marker = data[i + 1]
                if marker in (0xD8, 0x01, 0xFF) or 0xD0 <= marker <= 0xD7:
                    i += 1 if marker == 0xFF else 2
                    continue
                length = struct.unpack(">H", data[i + 2:i + 4])[0]
                if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                    height, width = struct.unpack(">HH", data[i + 5:i + 9])
                    return width, height
                i += 2 + length
        if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
            chunk = data[12:16]
            if chunk == b"VP8 ":
                width, height = struct.unpack("<HH", data[26:30])
                return width & 0x3FFF, height & 0x3FFF
            if chunk == b"VP8L":
                b = data[21:25]
                width = 1 + (((b[1] & 0x3F) << 8) | b[0])
                height = 1 + (((b[3] & 0x0F) << 10) | (b[2] << 2) | ((b[1] & 0xC0) >> 6))
                return width, height
            if chunk == b"VP8X":
                return 1 + int.from_bytes(data[24:27], "little"), 1 + int.from_bytes(data[27:30], "little")
    except (struct.error, IndexError):
        return None
    return None


SHOT_BAR = '<span class="shot-bar" aria-hidden="true"><i></i><i></i><i></i></span>'


def image_markup(page, source, extra_class=""):
    ratio = 16 / 9
    if page.get("screenshot"):
        path = (source.parent / page["screenshot"]).resolve()
        raw = path.read_bytes()
        size = image_size(raw)
        if size and size[0] and size[1]:
            ratio = size[0] / size[1]
        mime = mimetypes.guess_type(path.name)[0] or "image/png"
        data = base64.b64encode(raw).decode("ascii")
        content = (f'<div class="shot">{SHOT_BAR}<img data-screenshot src="data:{mime};base64,{data}" '
                   f'alt="{html.escape(page.get("caption", page["title"]), quote=True)}"></div>')
    else:
        content = ('<div class="shot is-missing">' + SHOT_BAR + '<div class="missing" data-missing-screenshot>'
                   '<strong>待补截图</strong><span contenteditable="true">'
                   + html.escape(page["missing_screenshot"]) + '</span></div></div>')
    caption = ('<figcaption data-field="caption" contenteditable="true">' + html.escape(page.get("caption", ""))
               + '</figcaption>') if page.get("caption") else ""
    cls = f' class="{extra_class}"' if extra_class else ""
    return f'<figure{cls} style="--ar:{ratio:.4f}"><div class="image-field">' + content + '</div>' + caption + '</figure>'


def callout_markup(text):
    match = re.match(r"^([^：:]{1,8})([：:])(.+)$", text)
    if match:
        inner = ('<b class="callout-tag">' + html.escape(match.group(1)) + '</b><span class="callout-text">'
                 + html.escape(match.group(3).strip()) + '</span>')
    else:
        inner = '<span class="callout-text">' + html.escape(text) + '</span>'
    return '<div class="callout" data-field="callout" contenteditable="true">' + inner + '</div>'


def style_css(template):
    return (COMPOSITIONS / (template + ".css")).read_text(encoding="utf-8")


def build(source, output, template, skip_missing=False):
    source, output = Path(source).resolve(), Path(output).resolve()
    lesson = load_lesson(source, skip_missing=skip_missing)
    theme = STYLES[template]
    css = BASE_CSS + LAYOUT_CSS + cover_css(template) + style_css(template)
    sections = []
    metadata = {"title": lesson["title"], "template": {"id": template, **theme}, "slides": []}
    previous_layout = None
    total = len(lesson["slides"])
    for index, page in enumerate(lesson["slides"]):
        has_visual = bool(page.get("screenshot") or page.get("missing_screenshot"))
        classes = "slide" + (" active" if index == 0 else "")
        layout = choose_layout(page, index, previous_layout)
        previous_layout = layout
        classes += " layout-" + layout
        cover = layout == "cover"
        if cover:
            classes += " cover"
        header = (
            '<div class="topline"><span class="kicker">' + html.escape(page.get("section", "")) + '</span>'
            f'<span class="folio" data-cn="{cn_number(index + 1)}"><b>{index + 1:02d}</b><i>/</i><em>{total:02d}</em></span></div>'
        )
        heading = '' if layout == "section" else (
            f'<h1 data-field="title" data-length="{length_class(page["title"], 14, 22)}" contenteditable="true">'
            + phrased(page["title"]) + '</h1>')
        evidence = None
        if cover:
            evidence = next((item for item in lesson["slides"] if item.get("screenshot")), None)
            objective_text = ''.join(
                f'<p class="cover-objective" data-field="point" data-index="{i}" contenteditable="true">' + html.escape(point) + '</p>'
                for i, point in enumerate(page["points"])
            )
            heading = ""
            course_parts = lesson["title"].split("·", 1)
            if len(course_parts) == 2:
                course_title = ('<span class="course-prefix">' + html.escape(course_parts[0].strip()) + '</span>'
                                '<span class="course-name">' + phrased(course_parts[1].strip()) + '</span>')
                name_text = course_parts[1].strip()
            else:
                course_title = '<span class="course-name">' + html.escape(lesson["title"]) + '</span>'
                name_text = lesson["title"]
            title = (f'<h1 data-length="{length_class(name_text, 9, 16)}" contenteditable="true">'
                     + course_title + '</h1>')
            subtitle = '<p class="cover-subtitle" data-field="title" contenteditable="true">' + phrased(page["title"]) + '</p>'
            goal_class = "cover-objectives compact" if sum(map(len, page["points"])) > 66 else "cover-objectives"
            goals = f'<div class="{goal_class}" style="--count:{len(page["points"])}">' + objective_text + '</div>'
            if evidence:
                figure = image_markup(evidence, source, "cover-evidence")
                body = '<div class="cover-content"><div class="cover-copy">' + title + subtitle + '</div>' + goals + figure + '</div>'
            else:
                body = '<div class="cover-content no-evidence"><div class="cover-copy">' + title + subtitle + '</div>' + goals + '</div>'
        elif has_visual:
            body = render_layout(page, layout, image_markup(page, source))
        else:
            body = render_layout(page, layout)
        callout_html = callout_markup(page["callout"]) if page.get("callout") else ""
        footer = '<div class="reference">' + html.escape(page["reference"]) + '</div>'
        parts = [header, heading, body, callout_html, footer]
        style = f"--progress:{(index + 1) / total:.4f}"
        sections.append(f'<section class="{classes}" data-slide="{index}" style="{style}">\n'
                        + '\n'.join(p for p in parts if p) + '\n</section>')
        meta_keys = ("title", "narration", "reference", "source", "caption", "missing_screenshot",
                     "points", "labels", "callout", "section_number", "table", "code", "focus")
        metadata["slides"].append({key: page[key] for key in meta_keys if key in page})
        metadata["slides"][-1]["layout"] = layout
        if cover and evidence:
            metadata["slides"][-1]["cover_visual_source"] = {
                key: evidence[key] for key in ("source", "caption", "reference") if key in evidence}
    serialized = json.dumps(metadata, ensure_ascii=False, indent=2).replace("<", "\\u003c")
    document = (
        '<!DOCTYPE html>\n<html lang="zh-CN">\n<head>\n<meta charset="UTF-8">\n'
        '<meta name="viewport" content="width=device-width,initial-scale=1">\n<title>'
        + html.escape(lesson["title"] + " · " + theme["title"]) + '</title>\n'
        f'<!-- lesson-to-video · {template} · {html.escape(theme.get("lineage", ""))} -->\n'
        '<style>\n' + css + '\n</style>\n</head>\n'
        f'<body class="style-{template}">\n<main id="stage">\n' + '\n'.join(sections) + '\n</main>\n' + '''<nav class="toolbar" aria-label="课件操作">
<button id="previous">上一页</button><span class="page-badge" id="page-badge">1 / 1</span><button id="next">下一页</button>
<select id="layout-picker" aria-label="切换本页版式"></select>
<button id="replace-image" hidden>换截图</button><input id="replace-image-input" type="file" accept="image/png,image/jpeg,image/webp" hidden>
<button id="edit-notes">讲稿</button><button id="view-all-scripts">全课讲稿</button><button id="save-html">保存 HTML</button>
</nav>
<dialog id="notes"><h2>本页旁白</h2><div class="dialog-meta" id="narration-stats"></div><label for="narration">编辑后保存讲稿，再点工具栏「保存 HTML」另存新版</label>
<textarea id="narration"></textarea><div class="dialog-actions"><button id="save-notes">保存讲稿</button><button id="close-notes">关闭</button></div></dialog>
<dialog id="all-scripts"><h2>全课讲稿总览</h2><div class="dialog-meta" id="script-summary"></div><div class="script-list" id="script-list"></div><div class="dialog-actions"><button id="close-all-scripts">关闭</button></div></dialog>
''' + '<script id="lesson-metadata" type="application/json">\n' + serialized + '\n</script>\n<script>\n' + RUNTIME
        + '\n</script>\n</body>\n</html>\n')
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(document, encoding="utf-8")
    return {"html": str(output), "slides": len(lesson["slides"]), "template": template,
            **write_missing_report(lesson, output)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lesson", type=Path)
    parser.add_argument("output", type=Path)
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument("--template", choices=STYLES,
                           help="Style explicitly chosen by the user")
    selection.add_argument("--selection", type=Path,
                           help="Confirmed style-selection receipt downloaded from the preview gallery")
    parser.add_argument("--skip-missing", action="store_true",
                        help="Downgrade missing_screenshot placeholders to text slides when the user skips them")
    args = parser.parse_args()
    template = args.template
    if args.selection:
        try:
            receipt = json.loads(args.selection.read_text(encoding="utf-8-sig"))
            if not isinstance(receipt, dict) or receipt.get("schema") != "lesson-to-video/style-selection/v1":
                raise ValueError("Unsupported style-selection receipt schema")
            template = receipt.get("template")
            if template not in STYLES:
                raise ValueError("Style receipt names an unsupported template")
            datetime.fromisoformat(receipt.get("confirmed_at", "").replace("Z", "+00:00"))
        except (OSError, ValueError, AttributeError) as error:
            parser.error("Invalid style-selection receipt: " + str(error))
    print(json.dumps(build(args.lesson, args.output, template, skip_missing=args.skip_missing), ensure_ascii=False))


if __name__ == "__main__":
    main()
