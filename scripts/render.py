"""Export an explicitly approved self-contained HTML lesson to narrated video.

HTML uses section.slide[data-slide], lesson-metadata JSON and showSlide(i).
Approval is bound to the exact HTML SHA-256 by review.py.
"""

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import wave

from settings import load_config
from review import approval_path, verify as verify_review
from voice import resolve_voice, synthesize


def run(command, cwd=None):
    result = subprocess.run(
        command,
        cwd=cwd,
        text=True,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )
    if result.returncode:
        raise RuntimeError(f"Command failed: {command[0]}\n{result.stderr[-5000:]}")
    return result.stdout


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")


def launch_browser(playwright, channel="auto"):
    channels = ["msedge", "chrome", None] if channel == "auto" else [None if channel == "chromium" else channel]
    last_error = None
    for candidate in channels:
        options = {"headless": True}
        if candidate:
            options["channel"] = candidate
        try:
            return playwright.chromium.launch(**options)
        except Exception as error:
            last_error = error
    raise RuntimeError(f"Unable to launch browser ({channel}): {last_error}")


def capture_html(html, width, channel="auto"):
    """Render the actual self-contained lesson in Chromium before any TTS calls."""
    from playwright.sync_api import sync_playwright

    height = round(width * 9 / 16)
    height += height % 2
    blocked = []
    frames = []
    with sync_playwright() as playwright:
        browser = launch_browser(playwright, channel)
        try:
            page = browser.new_page(viewport={"width": width, "height": height},
                                    device_scale_factor=1, locale="zh-CN")

            def local_only(route):
                url = route.request.url
                if url.startswith(("http://", "https://")) or (
                    url.startswith("file:") and url != html.as_uri()
                ):
                    blocked.append(route.request.url)
                    route.abort()
                else:
                    route.continue_()

            page.route("**/*", local_only)
            page.goto(html.as_uri(), wait_until="load", timeout=60000)
            # Hide interactive toolbar and keep bottom safe area clear for burned-in subtitles.
            page.add_style_tag(content=(
                ".toolbar, dialog, #notes, #all-scripts, [data-presentation-ui] { display:none !important; } "
                ".slide { padding-bottom: 58px !important; } "
                ".slide .reference { margin-top: 10px !important; opacity: .72; }"
            ))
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
                if slide.get("missing_screenshot"):
                    raise ValueError(f"HTML slide {number} needs a screenshot: {slide['missing_screenshot']}")
                if sections.nth(number - 1).locator(
                    '[data-missing-screenshot], .missing-screenshot, [name="MISSING_SCREENSHOT"]'
                ).count():
                    raise ValueError(f"HTML slide {number} contains a missing screenshot placeholder")
                narration = slide.get("narration")
                if not isinstance(narration, str) or not narration.strip():
                    raise ValueError(f"HTML slide {number} has no narration")
                narrations.append(narration.strip())
            assets = page.locator("img").evaluate_all("""images => images.map(image => ({
                source: image.getAttribute('src') || '',
                screenshot: image.hasAttribute('data-screenshot')
            }))""")
            if any(not image["source"].startswith("data:image/") for image in assets):
                raise ValueError("HTML images must be embedded data:image assets for a portable delivery")
            page.evaluate("""async () => {
                await Promise.race([document.fonts.ready, new Promise(r => setTimeout(r, 4000))]);
                await Promise.all(Array.from(document.images, image => image.decode().catch(() => {})));
            }""")
            for index in range(len(slides)):
                page.evaluate("index => window.showSlide(index)", index)
                page.evaluate("""() => new Promise(resolve => requestAnimationFrame(
                    () => requestAnimationFrame(resolve)))""")
                state = sections.evaluate_all(r"""elements => elements.map(section => {
                    const style = getComputedStyle(section);
                    const box = section.getBoundingClientRect();
                    const visible = style.display !== 'none' && style.visibility !== 'hidden'
                        && Number(style.opacity) > 0 && box.width > 0 && box.height > 0;
                    return {visible};
                })""")
                if [number for number, value in enumerate(state) if value["visible"]] != [index]:
                    raise ValueError(f"showSlide({index}) must display exactly its matching slide section")
                frames.append(sections.nth(index).screenshot(animations="disabled", timeout=45000))
            if blocked:
                raise ValueError("HTML must embed its remote resources before rendering: " + blocked[0])
        finally:
            browser.close()
    return narrations, height, frames


def export_html(html, directory, width, channel="auto"):
    narrations, height, frames = capture_html(html, width, channel)
    for number, frame in enumerate(frames, 1):
        (directory / f"slide-{number:03d}.png").write_bytes(frame)
    return narrations, height


def subtitle_lines(words, max_chars=20):
    """Group actual speech boundaries into concise, single-line subtitle cues."""
    lines = []
    group = []
    for word in words:
        group.append(word)
        text = "".join(item["text"] for item in group)
        if len(text) >= max_chars or text.endswith(("。", "！", "？", "；", "，", ".", "!", "?")):
            lines.append({"start": group[0]["start"], "end": group[-1]["end"], "text": text})
            group = []
    if group:
        lines.append({"start": group[0]["start"], "end": group[-1]["end"],
                      "text": "".join(item["text"] for item in group)})
    result = []
    for line in lines:
        text = line["text"].strip()
        if not text:
            continue
        start, end = line["start"], line["end"]
        offset = 0
        total = len(text)
        while offset < total:
            stop = min(offset + max_chars, total)
            if stop < total:
                min_break = min(offset + 9, stop)
                breaks = [i + 1 for i in range(min_break, stop) if text[i] in "，、；：,;:。！？ "]
                if breaks:
                    stop = breaks[-1]
            chunk = text[offset:stop].strip()
            if chunk:
                result.append({
                    "start": start + (end - start) * offset / total,
                    "end": start + (end - start) * stop / total,
                    "text": chunk,
                })
            offset = stop
    return result


def srt_timestamp(seconds):
    milliseconds = round(seconds * 1000)
    hours, remainder = divmod(milliseconds, 3600000)
    minutes, remainder = divmod(remainder, 60000)
    secs, millis = divmod(remainder, 1000)
    return f"{hours:02}:{minutes:02}:{secs:02},{millis:03}"


def write_srt(path, cues):
    path.write_text("\n\n".join(
        f"{number}\n{srt_timestamp(cue['start'])} --> {srt_timestamp(cue['end'])}\n{cue['text']}"
        for number, cue in enumerate(cues, 1)) + "\n", encoding="utf-8-sig")


def write_ass(path, cues, width, height):
    def stamp(seconds):
        centiseconds = round(seconds * 100)
        hours, remainder = divmod(centiseconds, 360000)
        minutes, remainder = divmod(remainder, 6000)
        secs, fraction = divmod(remainder, 100)
        return f"{hours}:{minutes:02}:{secs:02}.{fraction:02}"

    fontsize = round(height * 0.032)
    margin_v = round(height * 0.018)
    header = (
        f"[Script Info]\nScriptType: v4.00+\nPlayResX: {width}\nPlayResY: {height}\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding\n"
        f"Style: Default,Microsoft YaHei,{fontsize},&H00FFFFFF,&H00FFFFFF,&H00121418,"
        f"&H88000000,0,0,0,0,100,100,0,0,1,2.4,1,2,90,90,{margin_v},1\n"
        "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )
    rows = []
    for cue in cues:
        text = cue["text"].replace("\\", "\\\\").replace("{", "\\{").replace("}", "\\}").replace("\n", "\\N")
        rows.append(f"Dialogue: 0,{stamp(cue['start'])},{stamp(cue['end'])},Default,,0,0,0,,{text}\n")
    path.write_text(header + "".join(rows), encoding="utf-8-sig")


def create_draft(output, slides, cues, width, height, fps):
    import pyJianYingDraft as draft

    folder = draft.DraftFolder(str(output))
    script = folder.create_draft("jianying-draft", width, height, fps)
    picture_track = script.append_track(draft.TrackSpec(draft.TrackType.video, "课件画面"))
    audio_track = script.append_track(draft.TrackSpec(draft.TrackType.audio, "中文旁白"))
    text_track = script.append_track(draft.TrackSpec(draft.TrackType.text, "讲解字幕"))
    for slide in slides:
        timerange = draft.Timerange(round(slide["start"] * 1000000), round(slide["duration"] * 1000000))
        script.add_segment(draft.VideoSegment(str(slide["image"]), timerange), picture_track)
        audio_range = draft.Timerange(timerange.start, round(slide["audio_duration"] * 1000000))
        script.add_segment(draft.AudioSegment(str(slide["audio"]), audio_range), audio_track)
    for cue in cues:
        timerange = draft.Timerange(round(cue["start"] * 1000000), round((cue["end"] - cue["start"]) * 1000000))
        segment = draft.TextSegment(cue["text"], timerange,
                                    style=draft.TextStyle(size=7, align=1, auto_wrapping=True),
                                    clip_settings=draft.ClipSettings(transform_y=-0.88))
        script.add_segment(segment, text_track)
    script.save()
    # Current Jianying installations may load draft_info.json as their content entry.
    draft_path = output / "jianying-draft"
    shutil.copy2(draft_path / "draft_content.json", draft_path / "draft_info.json")
    meta_path = draft_path / "draft_meta_info.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    meta["draft_name"] = output.name
    meta["draft_fold_path"] = str(draft_path)
    meta["tm_duration"] = round(sum(slide["duration"] for slide in slides) * 1000000)
    write_json(meta_path, meta)
    return draft_path


def install_jianying_draft(draft_path, project_name):
    """Copy generated draft into local JianyingPro draft folder if installed on Windows."""
    local_app = os.environ.get("LOCALAPPDATA")
    if not local_app:
        return None
    root = Path(local_app) / "JianyingPro" / "User Data" / "Projects" / "com.lveditor.draft"
    if not root.is_dir():
        return None
    target = root / project_name
    if target.exists():
        suffix = 2
        while (root / f"{project_name}-{suffix}").exists():
            suffix += 1
        target = root / f"{project_name}-{suffix}"
    shutil.copytree(draft_path, target)
    meta_path = target / "draft_meta_info.json"
    if meta_path.is_file():
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        meta["draft_name"] = target.name
        meta["draft_fold_path"] = str(target)
        write_json(meta_path, meta)
    return target


def audio_cues(audio, words, ffprobe):
    information = json.loads(run([str(ffprobe), "-v", "error", "-show_format", "-of", "json", str(audio)]))
    duration = float(information["format"]["duration"])
    cues = json.loads(words.read_text(encoding="utf-8"))
    previous_end = 0.0
    for cue in cues:
        start, end = cue["start"], cue["end"]
        if not (previous_end <= start < end <= duration + 0.1):
            raise ValueError("字幕时间超出音频长度或顺序错误")
        previous_end = end
    if not cues or abs(previous_end - duration) > 0.5:
        raise ValueError("字幕与音频结束时间不一致")
    return duration, cues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--html", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True, help="New output folder, retains all media for editing")
    parser.add_argument("--ffmpeg")
    parser.add_argument("--ffprobe")
    parser.add_argument("--config", type=Path, help="Private Alibaba Cloud configuration file")
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--fps", type=int, default=25)
    parser.add_argument("--channel", default="auto", help="HTML browser channel: auto, msedge, chrome or chromium")
    parser.add_argument("--transition", choices=("fade", "none"), default="fade",
                        help="Slide transition style (default: subtle fade)")
    parser.add_argument("--install-jianying", action="store_true",
                        help="Also install the draft into local JianyingPro Projects folder if found")
    args = parser.parse_args()
    presentation_input = args.html.resolve(strict=True)
    review = verify_review(presentation_input)
    if args.width <= 0 or args.width % 2 or args.fps <= 0:
        parser.error("--width must be positive and even; --fps must be positive")
    narrations, height, frames = capture_html(presentation_input, args.width, args.channel)
    verify_review(presentation_input)
    config = load_config(args.config)
    args.ffmpeg = args.ffmpeg or config.get("ffmpeg") or shutil.which("ffmpeg")
    args.ffprobe = args.ffprobe or config.get("ffprobe") or shutil.which("ffprobe")
    if not args.ffmpeg:
        parser.error("FFmpeg is required. Supply --ffmpeg or add it to PATH")
    ffmpeg = str(Path(args.ffmpeg).resolve())
    ffprobe = args.ffprobe or str(Path(ffmpeg).with_name("ffprobe.exe" if os.name == "nt" else "ffprobe"))
    output = args.output.resolve()
    if (output / "final.mp4").exists() or (output / "jianying-draft").exists():
        parser.error("Use a new --output directory to preserve the existing editable delivery")
    output.mkdir(parents=True, exist_ok=True)
    media = output / "media"
    media.mkdir(exist_ok=True)
    cache = presentation_input.parent / ".narration-cache"
    cache.mkdir(exist_ok=True)
    os.environ["PATH"] = str(Path(ffmpeg).parent) + os.pathsep + os.environ.get("PATH", "")
    for number, frame in enumerate(frames, 1):
        (media / f"slide-{number:03d}.png").write_bytes(frame)
    del frames
    config = resolve_voice(config, args.config)
    slides = []
    all_cues = []
    offset = 0.0
    for number, narration in enumerate(narrations, 1):
        print(f"Rendering slide {number}/{len(narrations)}", flush=True)
        key = hashlib.sha256(json.dumps(["aliyun", narration, config["base_url"], config["model"], config["voice"]], ensure_ascii=False).encode()).hexdigest()
        cached_audio = cache / f"{key}.mp3"
        cached_words = cache / f"{key}.json"
        try:
            if not cached_audio.exists() or not cached_words.exists():
                raise FileNotFoundError
            audio_duration, words = audio_cues(cached_audio, cached_words, ffprobe)
        except (FileNotFoundError, ValueError, KeyError, TypeError, RuntimeError):
            synthesize(config, narration, cached_audio, cached_words, ffmpeg)
            audio_duration, words = audio_cues(cached_audio, cached_words, ffprobe)
        audio = media / f"slide-{number:03d}.mp3"
        shutil.copy2(cached_audio, audio)
        duration = math.ceil((audio_duration + 0.35) * args.fps) / args.fps
        local_cues = subtitle_lines(words)
        for cue in local_cues:
            all_cues.append({"start": cue["start"] + offset,
                             "end": min(cue["end"], audio_duration) + offset, "text": cue["text"]})
        ass = media / f"slide-{number:03d}.ass"
        write_ass(ass, local_cues, args.width, height)
        image = media / f"slide-{number:03d}.png"
        clip = media / f"slide-{number:03d}.mp4"
        # Relative ASS paths avoid FFmpeg filter parsing of Windows drive colons.
        vf_parts = [f"ass={ass.name}"]
        if args.transition == "fade" and duration > 0.8:
            fade_out_start = max(0.3, round(duration - 0.18, 3))
            vf_parts.append(f"fade=t=in:st=0:d=0.22,fade=t=out:st={fade_out_start}:d=0.18")
        command = [ffmpeg, "-y", "-v", "error", "-loop", "1", "-framerate", str(args.fps),
                   "-i", str(image), "-vf", ",".join(vf_parts),
                   "-an", "-t", str(duration), "-c:v", "libx264", "-preset", "fast",
                   "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(clip)]
        run(command, cwd=media)
        padded_audio = media / f"slide-{number:03d}.wav"
        run([ffmpeg, "-y", "-v", "error", "-i", str(audio), "-af", "apad", "-t", str(duration),
             "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(padded_audio)])
        slides.append({"number": number, "image": image, "audio": audio, "clip": clip,
                       "padded_audio": padded_audio,
                       "start": offset, "duration": duration, "audio_duration": audio_duration,
                       "narration": narration})
        offset += duration
    concat = media / "concat.txt"
    concat.write_text("".join(f"file '{slide['clip'].name}'\n" for slide in slides), encoding="utf-8")
    # PCM concatenation keeps every page boundary exact, avoiding per-clip AAC encoder delay.
    narration_audio = media / "narration.wav"
    with wave.open(str(narration_audio), "wb") as combined:
        combined.setparams((2, 2, 48000, 0, "NONE", "not compressed"))
        for slide in slides:
            with wave.open(str(slide["padded_audio"]), "rb") as source:
                combined.writeframes(source.readframes(source.getnframes()))
    run([ffmpeg, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat),
         "-i", str(narration_audio), "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
         "-c:a", "aac", "-t", str(offset), "-movflags", "+faststart", str(output / "final.mp4")])
    write_srt(output / "subtitles.srt", all_cues)
    draft_path = create_draft(output, slides, all_cues, args.width, height, args.fps)
    installed_draft = install_jianying_draft(draft_path, output.name) if args.install_jianying else None
    run([ffmpeg, "-v", "error", "-i", str(output / "final.mp4"), "-f", "null", "-"])
    delivered_presentation = output / presentation_input.name
    if delivered_presentation != presentation_input:
        shutil.copy2(presentation_input, delivered_presentation)
        shutil.copy2(approval_path(presentation_input), approval_path(delivered_presentation))
    serializable_slides = [{key: str(value) if isinstance(value, Path) else value for key, value in slide.items()}
                          for slide in slides]
    report = {"html": str(delivered_presentation), "review": str(approval_path(delivered_presentation)),
              "video": str(output / "final.mp4"),
              "draft": str(draft_path),
              "installed_jianying_draft": str(installed_draft) if installed_draft else None,
              "slides": serializable_slides, "duration": offset,
              "subtitle_count": len(all_cues), "resolution": [args.width, height],
              "transition": args.transition,
              "validation": {"full_decode": True, "draft_ui_opened": False,
                             "approved_html_sha256": review["sha256"]},
              "tts": "aliyun", "model": config["model"], "voice": config["voice"],
              "voice_kind": config["voice_kind"], "voice_region": config.get("voice_region"),
              "subtitle_alignment": "measured sentence PCM samples"}
    write_json(output / "delivery.json", report)
    print(json.dumps({key: value for key, value in report.items() if key != "slides"}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
