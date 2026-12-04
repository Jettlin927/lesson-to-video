/* lesson-to-video · video runtime
   Injected by render.py next to video.css. The Python timeline decides every
   value; this file only applies a state to the DOM, so the same state always
   paints the same frame. */
(() => {
  const slides = [...document.querySelectorAll('section.slide[data-slide]')];
  const registry = [];
  const clean = value => (value || '').replace(/\s+/g, ' ').trim();
  const CANVAS_H = 720;

  function layoutOf(slide) {
    for (const name of slide.classList) if (name.startsWith('layout-')) return name.slice(7);
    return slide.classList.contains('cover') ? 'cover' : '';
  }

  function wrapMark(point) {
    if (!point || point.querySelector(':scope > .vmark')) return;
    const mark = document.createElement('span');
    mark.className = 'vmark';
    while (point.firstChild) mark.appendChild(point.firstChild);
    point.appendChild(mark);
  }

  // Split a code block into one element per line, only when it is the plain
  // markup html_deck.py writes (spans never cross a line break).
  function splitLines(pre) {
    for (const child of pre.children) {
      if (child.tagName !== 'SPAN' || child.textContent.includes('\n')) return null;
    }
    const parts = pre.innerHTML.split('\n');
    while (parts.length && !parts[parts.length - 1].trim()) parts.pop();
    if (parts.length < 2 || parts.length > 40) return null;
    pre.innerHTML = parts.map(part => '<span class="vline">' + (part || '​') + '</span>').join('');
    return [...pre.querySelectorAll(':scope > .vline')];
  }

  function luminance(rgb) {
    const [r, g, b] = rgb.map(v => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; });
    return 0.2126 * r + 0.7152 * g + 0.0722 * b;
  }
  // Any CSS colour → sRGB bytes (handles hex, rgb(), oklch(), color-mix() alike).
  const paint = document.createElement('canvas').getContext('2d', { willReadFrequently: true });
  function parseColor(value) {
    if (!value || /^\s*(transparent|none)\s*$/.test(value)) return null;
    paint.clearRect(0, 0, 1, 1);
    paint.fillStyle = '#000';
    paint.fillStyle = value;
    paint.fillRect(0, 0, 1, 1);
    const [r, g, b, a] = paint.getImageData(0, 0, 1, 1).data;
    return a < 128 ? null : [r, g, b];
  }

  // Subtitles use the template's body type. Light or dark is read from the page's own ink
  // (templates pair light ink with dark pages, also on gradient covers); the hue comes from
  // the footer line the template designed for this band, pushed to full contrast.
  function subtitleColor(slide, reference) {
    const ink = parseColor(getComputedStyle(slide).color) || [22, 24, 28];
    const darkPage = luminance(ink) > 0.45;
    const base = parseColor(getComputedStyle(reference || slide).color) || ink;
    const target = darkPage ? 250 : 14;
    const mix = base.map(v => Math.round(v + (target - v) * 0.8));
    return { color: `rgb(${mix.join(',')})`, rgb: mix, light: darkPage,
             chip: darkPage ? 'rgba(12,12,12,.62)' : 'rgba(255,255,255,.82)' };
  }

  function prepareSlide(slide, index) {
    const layout = layoutOf(slide);
    const cover = slide.classList.contains('cover') || layout === 'cover';
    const units = [];
    const add = (el, kind, extra = {}) => {
      el.dataset.vu = String(units.length);
      units.push({ el, kind, ...extra });
    };
    const itemText = el => clean([...el.querySelectorAll('.item-label, .point')].map(x => x.textContent).join(' ')) || clean(el.textContent);
    const addItems = selector => slide.querySelectorAll(selector).forEach(el => {
      const label = el.querySelector('.item-label');
      const num = el.querySelector('.m-num');
      wrapMark(el.querySelector('.point'));
      add(el, 'item', { text: itemText(el), label: label ? clean(label.textContent) : '', num: num ? num.textContent.trim() : null, numEl: num });
    });
    if (cover) {
      slide.querySelectorAll('.cover-objective').forEach(el => { wrapMark(el); add(el, 'item', { text: clean(el.textContent), label: '' }); });
    } else if (layout === 'section') {
      addItems('.section-preview .item');
    } else if (layout === 'table') {
      slide.querySelectorAll('tbody tr').forEach(el => add(el, 'row', { text: clean([...el.children].map(c => c.textContent).join(' ')) }));
      addItems('.table-notes .item');
    } else if (layout === 'formula') {
      const pre = slide.querySelector('.code-card pre');
      const lines = pre ? splitLines(pre) : null;
      if (lines) lines.forEach(el => { if (clean(el.textContent).replace(/​/g, '')) add(el, 'line', { text: clean(el.textContent) }); });
      addItems('.formula-notes .item');
    } else {
      addItems('.content-layout .item');
    }
    const callout = slide.querySelector(':scope > .callout');
    if (callout) add(callout, 'callout', { text: clean(callout.textContent) });
    // filled cards (dark or coloured panels) dim less, so they stay a panel instead of a washed tint
    for (const unit of units) {
      if (unit.kind !== 'item') continue;
      const style = getComputedStyle(unit.el);
      const fill = parseColor(style.backgroundColor);
      if ((fill && style.backgroundColor !== 'rgba(0, 0, 0, 0)') || style.backgroundImage !== 'none') {
        unit.el.style.setProperty('--dim-k', '.3');
      }
    }

    // entrance stages
    const stage = (el, n) => { if (el) el.dataset.ve = String(n); };
    stage(slide.querySelector(':scope > .topline'), 1);
    stage(slide.querySelector(':scope > h1'), 1);
    if (cover) {
      stage(slide.querySelector('.cover-copy h1'), 1);
      stage(slide.querySelector('.cover-subtitle'), 2);
      stage(slide.querySelector('.cover-evidence'), 3);
    }
    if (layout === 'section') {
      stage(slide.querySelector('.section-badge'), 1);
      stage(slide.querySelector('.section-lead'), 2);
    }

    // screenshot camera (content screenshots only; the cover evidence stays still)
    let shot = null, cam = null, spot = null;
    const img = cover ? null : slide.querySelector('.content-layout .shot img[data-screenshot]');
    if (img && img.naturalWidth) {
      cam = document.createElement('div');
      cam.className = 'vcam';
      img.parentNode.insertBefore(cam, img);
      cam.appendChild(img);
      spot = document.createElement('div');
      spot.className = 'vspot';
      cam.appendChild(spot);
      shot = { naturalWidth: img.naturalWidth, naturalHeight: img.naturalHeight };
    }

    // subtitle band = the footer row, centred
    const reference = slide.querySelector(':scope > .reference');
    const sub = document.createElement('div');
    sub.className = 'vsub';
    sub.appendChild(document.createElement('span'));
    slide.appendChild(sub);
    const color = subtitleColor(slide, reference);
    sub.style.setProperty('--sub-color', color.color);
    sub.style.setProperty('--sub-chip', color.chip);
    if (!cover) {
      const halo = color.light ? 'rgba(0,0,0,.35)' : 'var(--bg)';
      sub.style.setProperty('--sub-halo', `0 0 10px ${halo}, 0 0 3px ${halo}`);
    }
    registry[index] = { slide, layout, cover, units, cam, spot, sub, reference };
    return { index, layout, cover, shot, subtitle_color: color.rgb, units: units.map(u => ({ kind: u.kind, text: u.text, label: u.label || '', num: u.num ?? null })) };
  }

  function currentScale() {
    const value = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--scale'));
    return value > 0 ? value : 1;
  }

  // Positions need the slide laid out, so measure with each slide shown in turn.
  function measure(entry, info) {
    const scale = currentScale();
    const box = entry.slide.getBoundingClientRect();
    const toCanvas = rect => ({ top: (rect.top - box.top) / scale, bottom: (rect.bottom - box.top) / scale,
                                left: (rect.left - box.left) / scale, right: (rect.right - box.left) / scale,
                                width: rect.width / scale, height: rect.height / scale });
    let y = CANVAS_H - 34;
    if (entry.reference) {
      const r = toCanvas(entry.reference.getBoundingClientRect());
      if (r.height > 0) y = (r.top + r.bottom) / 2;
    }
    // content bottom: the subtitle must stay below every piece of content
    let contentBottom = 0;
    for (const el of entry.slide.querySelectorAll(':scope > h1, :scope > .content-layout, :scope > .callout, :scope > .cover-content')) {
      contentBottom = Math.max(contentBottom, toCanvas(el.getBoundingClientRect()).bottom);
    }
    y = Math.max(y, contentBottom + 26);
    y = Math.max(CANVAS_H - 58, Math.min(CANVAS_H - 22, y));
    entry.sub.style.setProperty('--sub-y', y.toFixed(1) + 'px');
    info.subtitle_band = { center: Number(y.toFixed(1)), content_bottom: Number(contentBottom.toFixed(1)) };
    // metric numbers keep their final width while counting
    for (const unit of entry.units) {
      if (unit.numEl && !unit.numEl.dataset.vw) {
        unit.numEl.style.setProperty('--vw', (unit.numEl.getBoundingClientRect().width / scale).toFixed(2) + 'px');
        unit.numEl.dataset.vw = '1';
      }
    }
    if (entry.cam) {
      const r = toCanvas(entry.cam.getBoundingClientRect());
      info.shot.width = r.width;
      info.shot.height = r.height;
    }
  }

  function show(indices) {
    slides.forEach((slide, i) => {
      const on = indices.includes(i);
      slide.classList.toggle('active', on);
      slide.style.zIndex = on ? String(indices.length - indices.indexOf(i)) : '';
      if (!on) slide.style.opacity = '';
    });
  }

  function fitSubtitle(entry) {
    const span = entry.sub.firstElementChild;
    span.style.removeProperty('--sub-fs');
    if (!span.textContent) return;
    const max = entry.sub.clientWidth;
    let size = parseFloat(getComputedStyle(span).fontSize) / currentScale();
    let guard = 0;
    while (span.scrollWidth > max + 1 && size > 16 && guard++ < 20) {
      size -= 1;
      span.style.setProperty('--sub-fs', size + 'px');
    }
  }

  const frame = () => new Promise(resolve => requestAnimationFrame(() => resolve()));

  function apply(entry, state) {
    const slide = entry.slide;
    (state.te || [1, 1, 1]).forEach((value, i) => slide.style.setProperty('--te' + (i + 1), value));
    (state.u || []).forEach((values, i) => {
      const unit = entry.units[i];
      if (!unit) return;
      const [v, d, h, mk, ck, text] = values;
      const s = unit.el.style;
      s.setProperty('--v', v); s.setProperty('--d', d); s.setProperty('--h', h);
      s.setProperty('--mk', mk); s.setProperty('--ck', ck);
      if (unit.numEl && typeof text === 'string' && unit.numEl.textContent !== text) unit.numEl.textContent = text;
    });
    if (entry.cam) {
      const [x, y, z] = state.cam || [0, 0, 1];
      const c = entry.cam.style;
      c.setProperty('--cx', x); c.setProperty('--cy', y); c.setProperty('--cs', z);
      const [sx, sy, sw, sh, sa] = state.spot || [0, 0, 0, 0, 0];
      const p = entry.spot.style;
      p.setProperty('--sx', sx); p.setProperty('--sy', sy); p.setProperty('--sw', sw); p.setProperty('--sh', sh); p.setProperty('--sa', sa);
    }
    entry.sub.firstElementChild.textContent = '';
  }

  window.__video = {
    prepare() {
      document.body.classList.add('video-mode');
      if (!document.querySelector('#vfade')) {
        const fade = document.createElement('div');
        fade.id = 'vfade';
        document.body.appendChild(fade);
      }
      const info = slides.map((slide, i) => prepareSlide(slide, i));
      slides.forEach((slide, i) => { show([i]); measure(registry[i], info[i]); });
      show([0]);
      return info;
    },

    // state: {page, prev, mix, te, u, cam, spot, fade, prevState}; every frame is self-contained:
    // during a dissolve the outgoing page gets its own final state again.
    set(state) {
      document.documentElement.classList.remove('v-subonly');
      document.body.classList.remove('v-subonly', 'v-subs');
      const order = state.prev >= 0 && state.prev !== state.page ? [state.page, state.prev] : [state.page];
      show(order);
      apply(registry[state.page], state);
      registry[state.page].slide.style.opacity = order.length > 1 ? String(state.mix) : '';
      if (order.length > 1 && state.prevState) apply(registry[state.prev], state.prevState);
      document.documentElement.style.setProperty('--fade', state.fade || 0);
      return true;
    },

    // Subtitle-only frame: transparent everywhere except the subtitle of `page`.
    async subtitle(page, text, chip) {
      show([page]);
      const entry = registry[page];
      entry.slide.style.opacity = '';
      entry.sub.classList.toggle('v-chip', !!chip);
      document.documentElement.classList.add('v-subonly');
      document.body.classList.add('v-subonly', 'v-subs');
      entry.sub.firstElementChild.textContent = text || '';
      fitSubtitle(entry);
      await frame();
      const span = entry.sub.firstElementChild;
      return { overflow: span.scrollWidth > entry.sub.clientWidth + 1 };
    },
  };
})();
