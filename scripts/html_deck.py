"""Build a self-contained, editable 16:9 HTML lesson with embedded screenshots."""

import argparse
import base64
from datetime import datetime
import html
import json
import mimetypes
from pathlib import Path

from cover_layouts import cover_css
from lesson_data import load_lesson, write_missing_report
from style_catalog import STYLES
from style_craft import craft_css
from slide_layouts import CSS as LAYOUT_CSS, choose_layout, render_layout


ROOT = Path(__file__).resolve().parent.parent
BASE_CSS = """
* { box-sizing: border-box; }
html, body { width: 100%; height: 100%; margin: 0; overflow: hidden; }
body { background: #16191e; font-family: 'Microsoft YaHei', sans-serif; }
#stage { width:1280px; height:720px; position:absolute; left:50%; top:50%;
  transform:translate(-50%, -50%) scale(var(--scale, 1)); transform-origin:center; }
.slide { display:none; width:1280px; height:720px; padding:38px 58px 50px;
  position:absolute; inset:0; overflow:hidden; background:var(--paper); color:var(--ink); }
.slide.active { display:flex; flex-direction:column; animation:slideFade .18s ease-out; }
@keyframes slideFade { from { opacity:.35; } to { opacity:1; } }
.topline { display:flex; align-items:center; justify-content:space-between;
  height:28px; flex:none; color:var(--muted); font:14px/1.2 'Microsoft YaHei',sans-serif; }
h1 { font-size:46px; line-height:1.18; letter-spacing:-1.2px; font-weight:700;
  margin:22px 0 22px; max-height:114px; flex:none; overflow-wrap:anywhere; }
.body { flex:1; min-height:0; display:grid; gap:28px; }
.body.has-visual { grid-template-columns:minmax(0, 2.3fr) minmax(0, 1fr); }
.body.text-only { grid-template-columns:repeat(var(--count),minmax(0,1fr)); align-items:stretch; }
.points { display:flex; flex-direction:column; gap:18px; min-height:0; }
.point { margin:0; padding:24px 25px; flex:1; display:flex; align-items:center;
  font-size:27px; line-height:1.45; overflow-wrap:anywhere; min-width:0; }
.text-only .point { font-size:35px; align-items:center; padding:35px; }
figure { margin:0; min-width:0; min-height:0; display:flex; flex-direction:column; gap:12px; }
.image-field { flex:1; min-height:0; display:flex; align-items:center; justify-content:center;
  overflow:hidden; background:var(--image-bg); }
img[data-screenshot] { width:100%; height:100%; object-fit:contain; }
figcaption { color:var(--muted); font-size:15px; line-height:1.45; flex:none; }
.missing { width:100%; height:100%; border:1px dashed currentColor; display:flex;
  flex-direction:column; align-items:center; justify-content:center; padding:40px;
  text-align:center; color:var(--muted); font-size:23px; line-height:1.6; }
.missing strong { font-size:27px; margin-bottom:14px; color:var(--ink); }
.reference { color:var(--muted); font-size:11px; line-height:1.3; margin-top:14px; flex:none; }
.cover-content { display:grid; grid-template-columns:1.05fr 1.15fr; gap:42px;
  align-items:center; flex:1; min-height:0; padding-top:22px; }
.cover-copy { min-width:0; }
.cover .cover-content h1 { color:var(--ink); width:auto; max-height:none; padding:0;
  margin:0 0 25px; font-size:53px; line-height:1.2; border:0; }
.cover-subtitle { color:var(--muted); font-size:28px; line-height:1.5; margin:0 0 28px; }
.course-prefix { display:block; font:21px/1.4 'Microsoft YaHei',sans-serif; margin-bottom:17px; }
.course-name { display:block; }
.cover-objectives { display:flex; flex-direction:column; gap:17px; border-left:2px solid currentColor;
  padding-left:23px; margin-top:24px; }
.cover-objective { font-size:23px; line-height:1.45; margin:0; }
.cover-evidence { height:458px; }
.cover-evidence .image-field { box-shadow:0 18px 45px #1112; padding:18px; }
.cover-route { border-left:2px solid currentColor; padding-left:34px; }
.cover-route .cover-objective { font-size:31px; margin:32px 0; }
[contenteditable=true]:focus { outline:2px solid #7ea5db; outline-offset:4px; }
.toolbar { position:fixed; bottom:12px; left:50%; transform:translateX(-50%); z-index:9;
  display:flex; align-items:center; gap:6px; padding:6px 8px; background:rgba(22,25,30,.9); border-radius:10px;
  opacity:0; transition:opacity .15s; box-shadow:0 8px 24px rgba(0,0,0,.35); }
.toolbar:hover, .toolbar:focus-within, body:hover .toolbar { opacity:1; }
.toolbar .page-badge { color:#cfd6e0; font:13px/1 'Microsoft YaHei',sans-serif; padding:0 8px; font-variant-numeric:tabular-nums; }
.toolbar select { border:0; border-radius:5px; background:#343a44; color:white; padding:8px 10px;
  font:13px 'Microsoft YaHei',sans-serif; cursor:pointer; }
button { border:0; border-radius:5px; background:#343a44; color:white; padding:8px 13px;
  font:13px 'Microsoft YaHei',sans-serif; cursor:pointer; white-space:nowrap; }
button:hover:not(:disabled) { background:#454d59; }
button:disabled { opacity:.4; cursor:default; }
dialog { width:min(820px,92vw); max-height:86vh; overflow:auto; padding:24px; background:#fafafa; color:#1c2128; border:0; border-radius:14px; }
dialog::backdrop { background:#0009; }
dialog h2 { margin:0 0 12px; font-size:21px; }
dialog label { display:block; font-size:14px; color:#4f5866; margin-bottom:8px; }
dialog .dialog-meta { font-size:13px; color:#5a6473; margin-bottom:10px; }
dialog .dialog-actions { display:flex; gap:8px; justify-content:flex-end; margin-top:12px; }
textarea { width:100%; height:230px; resize:vertical; font:16px/1.6 'Microsoft YaHei',sans-serif;
  padding:12px; margin-bottom:8px; border:1px solid #cbd2dc; border-radius:8px; }
.script-list { display:flex; flex-direction:column; gap:10px; margin:12px 0; }
.script-row { padding:12px 14px; background:white; border:1px solid #dfe4ec; border-radius:8px; cursor:pointer; text-align:left; }
.script-row:hover { border-color:#4b7bec; }
.script-row strong { display:block; font-size:14px; margin-bottom:4px; color:#1c2128; }
.script-row span { display:block; font-size:14px; line-height:1.55; color:#4a5360; }
@media print { html,body { height:auto; overflow:visible; background:white; }
  #stage { position:static; transform:none; width:100%; height:auto; }
  .slide,.slide.active { display:flex; position:relative; page-break-after:always; }
  .toolbar,dialog { display:none; } }
"""

THEME_CSS = {
    "awesome-tech": """
body { --paper:#fff; --ink:#2b2b2b; --muted:#626b78; --image-bg:#f7f9fc; }
.slide { background:#fff; padding:42px 68px 34px; }
.topline { color:#2f6bff; border-bottom:1px solid #e6eaf2; padding-bottom:15px; height:38px; }
h1 { font-size:49px; margin-top:23px; }
.body.has-visual { grid-template-columns:1fr 2.5fr; gap:32px; }
.has-visual figure { order:2; }
.point { padding:20px 0; font-size:26px; border-top:2px solid #e6eaf2; }
.point:first-child { border-color:#2f6bff; }
.text-only .point { font-size:36px; border-top:4px solid #2f6bff; }
.image-field { border:1px solid #e6eaf2; padding:10px; }
.reference { border-top:1px solid #e6eaf2; padding-top:12px; }
.cover { background:linear-gradient(#f0f3f8 1px,transparent 1px) 0 0/64px 64px,
  linear-gradient(90deg,#f0f3f8 1px,transparent 1px) 0 0/64px 64px,#fff; }
.cover .cover-objectives { color:#2f6bff; }
.cover .cover-objective { color:#2b2b2b; }
.cover .cover-evidence { transform:translateY(12px); }
""",
    "awesome-luxury": """
body { --paper:#f5efe6; --ink:#3a3a3a; --muted:#746f68; --image-bg:#fbf7f1; }
.slide { padding:46px 82px 35px; }
.topline { color:#8c7352; font-family:SimSun,serif; }
h1 { font-family:SimSun,serif; font-size:49px; font-weight:400; letter-spacing:0; margin-top:33px; }
h1::after { content:''; display:block; width:120px; height:1px; background:#a68a64; margin-top:15px; }
.body.has-visual { grid-template-columns:2.3fr 1fr; gap:45px; padding-top:5px; }
.has-visual .points { border-left:1px solid #d8ccbd; padding-left:30px; }
.point { font-family:SimSun,serif; font-size:25px; padding:12px 0; }
.text-only .point { border-top:1px solid #a68a64; font:33px/1.6 SimSun,serif; padding:25px 18px 25px 0; }
.reference { font-family:SimSun,serif; }
.cover .cover-content { grid-template-columns:1fr 1fr; gap:56px; }
.cover .cover-content h1 { font-family:SimSun,serif; font-weight:400; font-size:51px; }
.cover .cover-content h1::after { width:150px; margin-top:24px; }
.cover .cover-subtitle { font-family:SimSun,serif; font-size:27px; }
.cover .cover-objectives { border-left:1px solid #a68a64; }
.cover .cover-objective { font-family:SimSun,serif; font-size:23px; }
.cover-evidence .image-field { box-shadow:none; border:1px solid #d8ccbd; padding:20px; }
""",
    "alizarin": """
body { --paper:#fffcf9; --ink:#23282f; --muted:#65717c; --image-bg:#fff; }
.slide { padding:32px 58px 34px; background:linear-gradient(#e74c3c 0 190px,#fffcf9 190px); }
.topline { color:#fff5ef; height:24px; }
h1 { color:white; font-size:46px; margin:23px 0 57px; }
.body.has-visual { grid-template-columns:2.3fr 1fr; }
.image-field { border:1px solid #efd8cf; padding:12px; }
.point { border-left:4px solid #e74c3c; background:#fff6ef; padding:20px 24px; font-size:25px; }
.text-only .point { border-left:0; border-top:5px solid #e74c3c; background:transparent; font-size:32px; }
.cover { background:linear-gradient(110deg,#e74c3c 0 54%,#fffcf9 54%); }
.cover .cover-content { gap:90px; }
.cover .cover-content h1,.cover .cover-subtitle,.cover .cover-objectives { color:white; }
.cover .cover-content h1 { font-size:49px; }
.cover .reference { color:white; max-width:50%; }
.cover .topline span:last-child { color:#e74c3c; }
.cover .cover-route { color:#23282f; }
""",
    "midnight-blue": """
body { --paper:#233446; --ink:#f4f7fa; --muted:#b7c5d1; --image-bg:#1c2a39; }
.slide { padding:42px 75px 34px 58px; border-right:20px solid #1abc9c; }
.topline { color:#7be2cb; }
h1 { font-size:48px; border-bottom:3px solid #1abc9c; padding-bottom:18px; margin-bottom:25px; }
.body.has-visual { display:flex; flex-direction:column; gap:18px; }
.has-visual figure { flex:1; min-height:0; }
.has-visual .points { flex:none; flex-direction:row; gap:22px; height:96px; }
.has-visual .point { border-top:1px solid #1abc9c; font-size:22px; padding:15px 4px; }
.image-field { padding:8px; }
figcaption { font-size:13px; }
.text-only .point { border-top:3px solid #1abc9c; padding:25px 18px 25px 0; font-size:34px; }
.cover .cover-objectives { color:#1abc9c; }
.cover .cover-objective { color:#f4f7fa; }
.cover .cover-evidence { height:440px; }
.cover-evidence .image-field { border:1px solid #3a566d; box-shadow:none; }
""",
    "studio-blueprint": """
body { --paper:#0b3a6f; --ink:#e8f3ff; --muted:#b8d4f0; --image-bg:#0a3260; }
.slide { background:linear-gradient(#ffffff0b 1px,transparent 1px) 0 0/36px 36px,
  linear-gradient(90deg,#ffffff0b 1px,transparent 1px) 0 0/36px 36px,#0b3a6f; }
h1 { border-left:7px solid var(--accent-3); padding-left:24px; }
.point { border:1px dashed var(--border-strong); border-left:3px solid var(--accent-2);
  background:var(--bg-soft); border-radius:2px; }
.text-only .point:first-child { border-top:5px solid var(--accent-3); }
.image-field { border:1px solid var(--border-strong); padding:12px; }
.topline { color:var(--accent-2); font-family:Consolas,'Microsoft YaHei',sans-serif; }
""",
    "studio-pastel": """
body { --paper:#fef8f1; --ink:#2a2340; --muted:#5b5470; --image-bg:white; }
.tpl-xhs-pastel-card .slide { padding:42px 58px 34px; }
.slide { background:radial-gradient(ellipse at 95% 0%,#ffd8c285,transparent 45%),
  radial-gradient(ellipse at 0% 95%,#ddd0f566,transparent 40%),#fef8f1!important; }
h1 { font-family:'Microsoft YaHei',sans-serif; font-size:49px; font-weight:800; }
.point { border-radius:23px; box-shadow:0 8px 28px #2a23400a; }
.point:nth-child(3n+1) { background:#ffd8c2; }
.point:nth-child(3n+2) { background:#c8ecd8; }
.point:nth-child(3n+3) { background:#ddd0f5; }
.image-field { border-radius:24px; padding:16px; box-shadow:0 12px 35px #2a23400d; }
.topline { color:#6e526c; }
""",
    "guizang-magazine": """
body { --paper:#f3f0e9; --ink:#191916; --muted:#676156; --image-bg:#fff; }
.slide { font-family:SimSun,serif; }
.topline { border-bottom:1px solid #bdb6a9; height:40px; }
h1 { font-family:SimSun,serif; font-weight:400; font-size:53px; margin-top:30px; }
.body.has-visual { grid-template-columns:1fr 2.05fr; }
.has-visual figure { order:2; }
.point { padding:18px 2px; font:25px/1.5 'Microsoft YaHei',sans-serif; border-top:1px solid #c5bfb3; }
.text-only .point { font:34px/1.55 SimSun,serif; border-top:1px solid #191916; }
.reference { border-top:1px solid #c5bfb3; padding-top:10px; }
.image-field { padding:12px; }
.cover { --paper:#191916; --ink:#f3f0e9; --muted:#c5bfb3; }
.cover h1 { font-size:64px; margin-top:68px; }
.cover .point { color:#f3f0e9; font-size:34px; }
.cover .cover-content h1 { color:#f3f0e9; }
.cover .cover-subtitle { color:#c5bfb3; }
""",
    "guizang-swiss": """
body { --paper:#fbfbf9; --ink:#16181d; --muted:#626872; --image-bg:#fff; }
h1 { font-size:55px; font-weight:800; margin-top:30px; }
.topline { color:#1247be; font-weight:700; }
.point { border-top:2px solid #16181d; padding:18px 0; font-size:28px; }
.point:first-child { border-color:#1247be; }
.text-only .point { font-size:37px; font-weight:700; }
.cover { background:linear-gradient(90deg,#1247be 0%,#1247be 57%,#fbfbf9 57%); }
.cover .topline { color:white; }
.cover h1 { color:white; width:51%; margin:100px 0 30px; padding-bottom:8px;
  font-size:61px; max-height:none; }
.cover .topline span:last-child { color:#1247be; }
.cover .point { font-size:28px; font-weight:400; }
.cover .reference { color:#d0ddfa; max-width:50%; margin-top:auto; }
.cover .cover-content { grid-template-columns:1.05fr 1.15fr; gap:90px; }
.cover .cover-content h1,.cover .cover-objectives { color:white; }
.cover .cover-subtitle { color:#dae5ff; }
.cover .cover-route { color:#16181d; }
""",
}

RUNTIME = """
const metadataElement = document.querySelector('#lesson-metadata');
const lessonMetadata = JSON.parse(metadataElement.textContent);
const slides = [...document.querySelectorAll('section.slide[data-slide]')];
const pageBadge = document.querySelector('#page-badge');
const layoutPicker = document.querySelector('#layout-picker');
const imageInput = document.querySelector('#replace-image-input');
const replaceImageBtn = document.querySelector('#replace-image');
const LAYOUT_LABELS = {
  cover:'封面', section:'章节幕封', statement:'观点主张', quote:'杂志引言', editorial:'主次说明',
  steps:'分步操作', process:'流程阶段', comparison:'两项对照', checklist:'检查清单',
  summary:'阶段总结', metrics:'数据大字报', table:'对比表格', formula:'公式/代码',
  'visual-split':'图文分栏', 'visual-focus':'大图聚焦', 'visual-caption':'左侧说明'
};
const TEXT_SWAP = ['editorial','steps','process','checklist','summary'];
const VISUAL_SWAP = ['visual-focus','visual-split','visual-caption'];
let current = 0;

function persistMetadata() {
  metadataElement.textContent = JSON.stringify(lessonMetadata, null, 2).replaceAll('<', '\\u003c');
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
    const field = slides[current].querySelector('figure .image-field');
    if (!field) return;
    const img = document.createElement('img');
    img.setAttribute('data-screenshot', '');
    img.src = reader.result;
    img.alt = lessonMetadata.slides[current].caption || lessonMetadata.slides[current].title || '';
    field.replaceChildren(img);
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
  else if (field === 'metric-value' && Array.isArray(slideData.metrics)) slideData.metrics[Number(target.dataset.index)].value = text;
  else if (field === 'metric-label' && Array.isArray(slideData.metrics)) slideData.metrics[Number(target.dataset.index)].label = text;
  else if (field === 'metric-detail' && Array.isArray(slideData.metrics)) slideData.metrics[Number(target.dataset.index)].detail = text;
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


def image_markup(page, source):
    if page.get("screenshot"):
        path = (source.parent / page["screenshot"]).resolve()
        mime = mimetypes.guess_type(path.name)[0] or "image/png"
        data = base64.b64encode(path.read_bytes()).decode("ascii")
        content = f'<img data-screenshot src="data:{mime};base64,{data}" alt="{html.escape(page.get("caption", page["title"]), quote=True)}">'
    else:
        content = '<div class="missing" data-missing-screenshot><strong>待补截图</strong><span contenteditable="true">' + html.escape(page["missing_screenshot"]) + '</span></div>'
    source_label = page.get("source") or page.get("reference") or "实操界面"
    source_label = source_label.replace("https://", "").replace("http://", "")
    chrome = (
        '<div class="window-bar" aria-hidden="true">'
        '<span class="window-dots"><i></i><i></i><i></i></span>'
        f'<span class="window-url">{html.escape(source_label[:56])}</span>'
        '</div>'
    )
    caption = '<figcaption data-field="caption" contenteditable="true">' + html.escape(page.get("caption", "")) + '</figcaption>' if page.get("caption") else ""
    return '<figure><div class="window-frame">' + chrome + '<div class="image-field">' + content + '</div></div>' + caption + '</figure>'


def build(source, output, template, skip_missing=False):
    source, output = Path(source).resolve(), Path(output).resolve()
    lesson = load_lesson(source, skip_missing=skip_missing)
    theme = STYLES[template]
    css = BASE_CSS
    if template == "studio-blueprint":
        css += (ROOT / "assets/templates/studio/blueprint.css").read_text(encoding="utf-8")
    elif template == "studio-pastel":
        css += (ROOT / "assets/templates/studio/xhs-pastel-card.css").read_text(encoding="utf-8")
    if theme.get("css"):
        css += (ROOT / theme["css"]).read_text(encoding="utf-8")
    else:
        css += THEME_CSS[template]
    css += LAYOUT_CSS
    css += (ROOT / 'assets' / 'compositions' / (template + '.css')).read_text(encoding='utf-8')
    css += cover_css(template)
    css += craft_css(template)
    sections = []
    metadata = {"title": lesson["title"], "template": {"id": template, **theme}, "slides": []}
    previous_layout = None
    for index, page in enumerate(lesson["slides"]):
        has_visual = bool(page.get("screenshot") or page.get("missing_screenshot"))
        classes = "slide" + (" active" if index == 0 else "")
        layout = choose_layout(page, index, previous_layout)
        previous_layout = layout
        classes += " layout-" + layout
        cover = layout == "cover"
        if cover:
            classes += " cover"
        header = '<div class="topline"><span>' + html.escape(page.get("section", "")) + f'</span><span>{index+1} / {len(lesson["slides"])}</span></div>'
        heading = '' if layout == "section" else '<h1 data-field="title" contenteditable="true">' + html.escape(page["title"]) + '</h1>'
        evidence = None
        if cover:
            evidence = next((item for item in lesson["slides"] if item.get("screenshot")), None)
            objective_text = ''.join(
                f'<p class="cover-objective" data-field="point" data-index="{i}" contenteditable="true">' + html.escape(point) + '</p>'
                for i, point in enumerate(page["points"])
            )
            heading = ""
            course_parts = lesson["title"].split("·", 1)
            course_title = html.escape(lesson["title"])
            if len(course_parts) == 2:
                course_title = '<span class="course-prefix">' + html.escape(course_parts[0].strip()) + '</span><span class="course-name">' + html.escape(course_parts[1].strip()) + '</span>'
            title = '<h1 contenteditable="true">' + course_title + '</h1>'
            subtitle = '<p class="cover-subtitle" data-field="title" contenteditable="true">' + html.escape(page["title"]) + '</p>'
            goal_class = "cover-objectives compact" if sum(map(len, page["points"])) > 115 else "cover-objectives"
            goals = '<div class="' + goal_class + '">' + objective_text + '</div>'
            if evidence:
                figure = image_markup(evidence, source).replace('<figure>', '<figure class="cover-evidence">')
                body = '<div class="cover-content"><div class="cover-copy">' + title + subtitle + '</div>' + goals + figure + '</div>'
            else:
                body = '<div class="cover-content no-evidence"><div class="cover-copy">' + title + '</div>' + subtitle + goals + '</div>'
        elif has_visual:
            body = render_layout(page, layout, image_markup(page, source))
        else:
            body = render_layout(page, layout)
        callout_html = (
            '<div class="callout" data-field="callout" contenteditable="true">' + html.escape(page["callout"]) + '</div>'
            if page.get("callout")
            else ""
        )
        footer = '<div class="reference">' + html.escape(page["reference"]) + '</div>'
        parts = [header, heading, body, callout_html, footer]
        sections.append(f'<section class="{classes}" data-slide="{index}">\n' + '\n'.join(p for p in parts if p) + '\n</section>')
        meta_keys = ("title", "narration", "reference", "source", "caption", "missing_screenshot",
                     "points", "labels", "callout", "section_number", "table", "code", "metrics")
        metadata["slides"].append({key: page[key] for key in meta_keys if key in page})
        metadata["slides"][-1]["layout"] = layout
        if cover and evidence:
            metadata["slides"][-1]["cover_visual_source"] = {
                key: evidence[key] for key in ("source", "caption", "reference") if key in evidence}
    body_class = ' class="tpl-xhs-pastel-card"' if template == "studio-pastel" else ""
    serialized = json.dumps(metadata, ensure_ascii=False, indent=2).replace("<", "\\u003c")
    notice = ""
    if theme.get("license") == "MIT":
        notice = '\n<!-- Upstream CSS under MIT\n' + (ROOT / "assets/templates/studio/upstream-LICENSE").read_text(encoding="utf-8") + '\n-->\n'
    document = '<!DOCTYPE html>\n<html lang="zh-CN">\n<head>\n<meta charset="UTF-8">\n<meta name="viewport" content="width=device-width,initial-scale=1">\n<title>' + html.escape(lesson["title"] + " · " + theme["title"]) + '</title>\n' + notice + '<style>\n' + css + '\n</style>\n</head>\n<body' + body_class + '>\n<main id="stage">\n' + '\n'.join(sections) + '\n</main>\n' + '''<nav class="toolbar" aria-label="课件操作">
<button id="previous">上一页</button><span class="page-badge" id="page-badge">1 / 1</span><button id="next">下一页</button>
<select id="layout-picker" aria-label="切换本页版式"></select>
<button id="replace-image" hidden>换截图</button><input id="replace-image-input" type="file" accept="image/png,image/jpeg,image/webp" hidden>
<button id="edit-notes">讲稿</button><button id="view-all-scripts">全课讲稿</button><button id="save-html">保存 HTML</button>
</nav>
<dialog id="notes"><h2>本页旁白</h2><div class="dialog-meta" id="narration-stats"></div><label for="narration">编辑后保存讲稿，再点工具栏「保存 HTML」另存新版</label>
<textarea id="narration"></textarea><div class="dialog-actions"><button id="save-notes">保存讲稿</button><button id="close-notes">关闭</button></div></dialog>
<dialog id="all-scripts"><h2>全课讲稿总览</h2><div class="dialog-meta" id="script-summary"></div><div class="script-list" id="script-list"></div><div class="dialog-actions"><button id="close-all-scripts">关闭</button></div></dialog>
''' + '<script id="lesson-metadata" type="application/json">\n' + serialized + '\n</script>\n<script>\n' + RUNTIME + '\n</script>\n</body>\n</html>\n'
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
