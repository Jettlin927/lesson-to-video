"""Browser side of video rendering: validate the approved HTML, then paint timeline states.

Each distinct state is painted once and screenshotted; identical consecutive
frames become one image with a duration in an ffconcat list, so holds cost
nothing and every frame is reproducible.
"""

import base64
import json
import os
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets" / "video"
VIDEO_CSS = (ASSETS / "video.css").read_text(encoding="utf-8")
VIDEO_JS = (ASSETS / "runtime.js").read_text(encoding="utf-8")
PREVIEW_BADGE = """
body.video-mode .vpreview { position:fixed; left:18px; bottom:16px; z-index:98; padding:6px 12px; border-radius:6px;
  background:rgba(12,14,18,.78); color:#f4f4f2; font:600 15px/1.2 "PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif;
  letter-spacing:.06em; }
body.video-mode.v-subonly .vpreview { display:none; }
"""


def launch_browser(playwright, channel="auto"):
    channels = ["msedge", "chrome", None] if channel == "auto" else [None if channel == "chromium" else channel]
    last_error = None
    for candidate in channels:
        options = {"headless": True}
        if candidate:
            options["channel"] = candidate
        try:
            return playwright.chromium.launch(**options)
        except Exception as error:  # try the next installed browser
            last_error = error
    raise RuntimeError(f"Unable to launch browser ({channel}): {last_error}")


class DeckSession:
    """Open the lesson HTML in Chromium, validate it like a delivery, and inject the video runtime."""

    def __init__(self, html, width, channel="auto", preview=False):
        self.html = Path(html)
        self.width = width
        self.height = round(width * 9 / 16)
        self.height += self.height % 2
        self.channel = channel
        self.preview = preview
        self._playwright = None
        self.browser = None

    def __enter__(self):
        from playwright.sync_api import sync_playwright

        self._manager = sync_playwright()
        self._playwright = self._manager.__enter__()
        try:
            self.browser = launch_browser(self._playwright, self.channel)
            self._open()
        except Exception:
            self.__exit__(None, None, None)
            raise
        return self

    def __exit__(self, *exc):
        try:
            if self.browser:
                self.browser.close()
        finally:
            self._manager.__exit__(*exc)

    def _open(self):
        html = self.html
        page = self.browser.new_page(viewport={"width": self.width, "height": self.height},
                                     device_scale_factor=1, locale="zh-CN")
        blocked = []

        def local_only(route):
            url = route.request.url
            if url.startswith(("http://", "https://")) or (url.startswith("file:") and url != html.as_uri()):
                blocked.append(url)
                route.abort()
            else:
                route.continue_()

        page.route("**/*", local_only)
        page.goto(html.as_uri(), wait_until="load", timeout=60000)
        metadata = page.locator('script#lesson-metadata[type="application/json"]')
        if metadata.count() != 1:
            raise ValueError("HTML needs exactly one lesson-metadata JSON script")
        lesson = json.loads(metadata.text_content())
        sections = page.locator("section.slide[data-slide]")
        slides = lesson.get("slides")
        if not isinstance(slides, list) or not slides or len(slides) != sections.count():
            raise ValueError("HTML lesson metadata must match the number of slide sections")
        if not page.evaluate("typeof window.showSlide === 'function'"):
            raise ValueError("HTML needs window.showSlide(i) with zero-based slide indices")
        narrations = []
        for number, slide in enumerate(slides, 1):
            if not isinstance(slide, dict):
                raise ValueError(f"HTML slide {number} metadata must be an object")
            # a rehearsal may still have screenshot placeholders; a delivery may not
            if slide.get("missing_screenshot") and not self.preview:
                raise ValueError(f"HTML slide {number} needs a screenshot: {slide['missing_screenshot']}")
            if not self.preview and sections.nth(number - 1).locator(
                    '[data-missing-screenshot], .missing-screenshot, [name="MISSING_SCREENSHOT"]').count():
                raise ValueError(f"HTML slide {number} contains a missing screenshot placeholder")
            narration = slide.get("narration")
            if not isinstance(narration, str) or not narration.strip():
                raise ValueError(f"HTML slide {number} has no narration")
            narrations.append(narration.strip())
        assets = page.locator("img").evaluate_all("images => images.map(image => image.getAttribute('src') || '')")
        if any(not source.startswith("data:image/") for source in assets):
            raise ValueError("HTML images must be embedded data:image assets for a portable delivery")
        page.evaluate("""async () => {
            await Promise.race([document.fonts.ready, new Promise(r => setTimeout(r, 4000))]);
            await Promise.all(Array.from(document.images, image => image.decode().catch(() => {})));
        }""")
        # showSlide must show exactly its own section (same contract as the editor)
        for index in range(len(slides)):
            page.evaluate("index => window.showSlide(index)", index)
            visible = sections.evaluate_all(r"""elements => elements.map(section => {
                const style = getComputedStyle(section), box = section.getBoundingClientRect();
                return style.display !== 'none' && style.visibility !== 'hidden' && box.width > 0 && box.height > 0;
            })""")
            if [i for i, value in enumerate(visible) if value] != [index]:
                raise ValueError(f"showSlide({index}) must display exactly its matching slide section")
        if blocked:
            raise ValueError("HTML must embed its remote resources before rendering: " + blocked[0])
        page.add_style_tag(content=VIDEO_CSS + (PREVIEW_BADGE if self.preview else ""))
        page.add_script_tag(content=VIDEO_JS)
        self.info = page.evaluate("() => window.__video.prepare()")
        if self.preview:
            page.evaluate("""() => { const b = document.createElement('div'); b.className = 'vpreview';
                b.textContent = '预演 · 估算节奏 · 未配音'; document.body.appendChild(b); }""")
        self.page = page
        self.cdp = page.context.new_cdp_session(page)
        self.lesson = lesson
        self.narrations = narrations

    def apply(self, state):
        self.page.evaluate("state => window.__video.set(state)", state)  # capture waits for the next paint

    def capture(self):
        data = self.cdp.send("Page.captureScreenshot", {"format": "png", "optimizeForSpeed": True,
                                                       "captureBeyondViewport": False})["data"]
        return base64.b64decode(data)

    def subtitle_frame(self, page_index, text, chip=False):
        self.cdp.send("Emulation.setDefaultBackgroundColorOverride", {"color": {"r": 0, "g": 0, "b": 0, "a": 0}})
        try:
            result = self.page.evaluate("([page, text, chip]) => window.__video.subtitle(page, text, chip)",
                                        [page_index, text, chip])
            return self.capture(), result
        finally:
            self.cdp.send("Emulation.setDefaultBackgroundColorOverride", {})


def write_ffconcat(path, entries, fps):
    """entries: [(image_path, frame_count)] → concat list with exact per-image durations."""
    def name(image):
        return Path(os.path.relpath(Path(image).resolve(), path.parent.resolve())).as_posix()

    lines = ["ffconcat version 1.0"]
    for image, frames in entries:
        lines.append(f"file '{name(image)}'")
        lines.append(f"duration {frames / fps:.6f}")
    if entries:
        lines.append(f"file '{name(entries[-1][0])}'")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def state_key(state):
    return json.dumps(state, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def paint_range(session, state_of, start, end, out_dir, prefix="", progress=None, total=None):
    """Paint frames [start, end): every distinct state once → [[png, frames, first_frame, state]]."""
    out_dir.mkdir(parents=True, exist_ok=True)
    entries = []
    last_key = None
    for frame in range(start, end):
        state = state_of(frame)
        key = state_key(state)
        if key == last_key:
            entries[-1][1] += 1
            continue
        session.apply(state)
        image = out_dir / f"{prefix}{len(entries):06d}.png"
        image.write_bytes(session.capture())
        entries.append([image, 1, frame, state])
        last_key = key
        if progress and len(entries) % 50 == 0:
            progress(frame, total or end, len(entries))
    return entries


def render_states(session, count, state_of, out_dir, fps, progress=None):
    """Single browser: paint the whole timeline."""
    return paint_range(session, state_of, 0, count, out_dir, progress=progress, total=count)


def _paint_job(job):
    """Worker process: its own browser paints one contiguous range of pages."""
    html, width, channel, preview, timeline, start, end, out_dir, prefix = job
    with DeckSession(Path(html), width, channel, preview=preview) as session:
        entries = paint_range(session, timeline.state, start, end, Path(out_dir), prefix)
    return [[str(entry[0]), entry[1], entry[2], entry[3]] for entry in entries]


def split_ranges(timeline, workers):
    """Contiguous page ranges with about the same number of distinct states each."""
    weights = []
    for index, start in enumerate(timeline.starts):
        end = start + timeline.page_frames[index]
        changes, last = 0, None
        for frame in range(start, end):
            key = state_key(timeline.state(frame))
            if key != last:
                changes += 1
                last = key
        weights.append(changes)
    target = sum(weights) / workers
    ranges, begin, acc = [], 0, 0
    for index, weight in enumerate(weights):
        acc += weight
        if acc >= target and len(ranges) < workers - 1 and index < len(weights) - 1:
            ranges.append((begin, index + 1))
            begin, acc = index + 1, 0
    ranges.append((begin, len(weights)))
    return [(timeline.starts[a], timeline.starts[b - 1] + timeline.page_frames[b - 1]) for a, b in ranges]


def render_parallel(html, width, channel, preview, timeline, out_dir, workers, log=print):
    """Paint page ranges in separate browser processes; any failed range is repainted here."""
    import concurrent.futures
    import multiprocessing

    out_dir.mkdir(parents=True, exist_ok=True)
    ranges = split_ranges(timeline, workers)
    jobs = [(str(html), width, channel, preview, timeline, a, b, str(out_dir), f"w{n}-") for n, (a, b) in enumerate(ranges)]
    results = [None] * len(jobs)
    context = multiprocessing.get_context("spawn")
    with concurrent.futures.ProcessPoolExecutor(max_workers=len(jobs), mp_context=context) as pool:
        futures = {pool.submit(_paint_job, job): n for n, job in enumerate(jobs)}
        for future in concurrent.futures.as_completed(futures):
            n = futures[future]
            try:
                results[n] = future.result()
                log(f"画面分段 {n + 1}/{len(jobs)} 完成（{len(results[n])} 张）")
            except Exception as error:  # repaint this range in-process below
                log(f"画面分段 {n + 1} 失败，改为本进程重绘：{type(error).__name__}")
    missing = [n for n, result in enumerate(results) if result is None]
    if missing:
        with DeckSession(Path(html), width, channel, preview=preview) as session:
            for n in missing:
                a, b = ranges[n]
                results[n] = [[str(e[0]), e[1], e[2], e[3]] for e in
                              paint_range(session, timeline.state, a, b, out_dir, f"r{n}-")]
    entries = []
    for result in results:
        for image, frames, first, state in result:
            if entries and state_key(entries[-1][3]) == state_key(state):
                entries[-1][1] += frames
                Path(image).unlink(missing_ok=True)
                continue
            entries.append([Path(image), frames, first, state])
    return entries


def default_workers():
    cores = os.cpu_count() or 2
    return max(1, min(3, cores // 2))


def _luminance(rgb):
    def channel(value):
        value /= 255
        return value / 12.92 if value <= 0.03928 else ((value + 0.055) / 1.055) ** 2.4
    r, g, b = (channel(v) for v in rgb[:3])
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def needs_chip(image_path, info, scale, blocks=40):
    """True when the subtitle band of a painted page is not one quiet background
    (split covers, shapes behind the band): then the subtitle gets a backing chip.
    Each block of the band is judged by its darkest and lightest tenth, so a shape
    covering only part of the band still counts."""
    from PIL import Image

    color = info.get("subtitle_color") or [20, 20, 20]
    centre = info.get("subtitle_band", {}).get("center", 686) * scale
    text_l = _luminance(color)

    def percentile(histogram, share):
        total, running = sum(histogram), 0
        for value, count in enumerate(histogram):
            running += count
            if running >= total * share:
                return value
        return 255

    with Image.open(image_path) as frame:
        gray = frame.convert("L")
        top, bottom = int(centre - 20 * scale), int(centre + 20 * scale)
        left, right = int(gray.width * .16), int(gray.width * .84)
        worst = 99.0
        for block in range(blocks):
            x0 = left + (right - left) * block // blocks
            x1 = left + (right - left) * (block + 1) // blocks
            histogram = gray.crop((x0, top, x1, bottom)).histogram()
            for share in (.1, .9):
                level = percentile(histogram, share)
                bg_l = _luminance((level, level, level))
                worst = min(worst, (max(text_l, bg_l) + .05) / (min(text_l, bg_l) + .05))
    return worst < 3.0


def render_subtitles(session, count, subtitle_of, out_dir, width, height, chips=None):
    """One transparent image per subtitle change; blanks share one empty image."""
    from PIL import Image

    out_dir.mkdir(parents=True, exist_ok=True)
    blank = out_dir / "blank.png"
    Image.new("RGBA", (width, height), (0, 0, 0, 0)).save(blank, optimize=True)
    entries, cache, issues = [], {}, []
    last_key = None
    for frame in range(count):
        page, text = subtitle_of(frame)
        key = (page, text) if text else None
        if entries and key == last_key:
            entries[-1][1] += 1
            continue
        if key is None:
            image = blank
        elif key in cache:
            image = cache[key]
        else:
            data, result = session.subtitle_frame(page, text, bool(chips and chips.get(page)))
            image = out_dir / f"{len(cache):05d}.png"
            image.write_bytes(data)
            cache[key] = image
            if result.get("overflow"):
                issues.append({"page": page + 1, "text": text})
        entries.append([image, 1, frame, text])
        last_key = key
    return entries, issues


def storyboard(entries, sub_entries, pages, fps, path, columns=6, thumb=(384, 216)):
    """Contact sheet: up to `columns` held moments per page, with the subtitle of that moment."""
    from PIL import Image, ImageDraw, ImageFont

    try:
        font = ImageFont.load_default(size=15)
    except TypeError:
        font = ImageFont.load_default()
    rows = []
    for number, (start, frames) in enumerate(pages):
        holds = [e for e in entries if start <= e[2] < start + frames and e[1] >= fps * .5]
        if not holds:
            page_entries = [e for e in entries if start <= e[2] < start + frames]
            holds = sorted(page_entries, key=lambda e: e[1])[-1:]
        if len(holds) > columns:
            step = (len(holds) - 1) / (columns - 1)
            holds = [holds[round(i * step)] for i in range(columns)]
        rows.append((number, holds))
    label_h = 22
    sheet = Image.new("RGB", (columns * (thumb[0] + 8) + 8, len(rows) * (thumb[1] + label_h + 10) + 8), (24, 26, 30))
    draw = ImageDraw.Draw(sheet)
    for row, (number, holds) in enumerate(rows):
        y = 8 + row * (thumb[1] + label_h + 10)
        for column, entry in enumerate(holds):
            x = 8 + column * (thumb[0] + 8)
            middle = entry[2] + entry[1] // 2
            frame = Image.open(entry[0]).convert("RGBA")
            for sub in sub_entries:
                if sub[2] <= middle < sub[2] + sub[1]:
                    if sub[3]:
                        frame.alpha_composite(Image.open(sub[0]).convert("RGBA"))
                    break
            sheet.paste(frame.convert("RGB").resize(thumb, Image.LANCZOS), (x, y + label_h))
            seconds = middle / fps
            draw.text((x, y + 3), f"P{number + 1:02d}  {int(seconds // 60):02d}:{seconds % 60:04.1f}  hold {entry[1] / fps:.1f}s",
                      fill=(205, 210, 218), font=font)
    sheet.save(path, quality=86)
    return path
