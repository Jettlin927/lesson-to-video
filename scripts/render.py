"""Export an approved self-contained HTML lesson to a narration-synced video.

The picture follows the narration. Every sentence is matched to the slide's
points, table rows, code lines or screenshot focus boxes, so the page builds,
focuses, ticks, counts and zooms while the narrator speaks (scripts/motion.py).
Chromium paints each distinct state once (scripts/frames.py); FFmpeg assembles
the stills with exact durations, so the same lesson renders the same video.

HTML uses section.slide[data-slide], lesson-metadata JSON and showSlide(i).
Approval is bound to the exact HTML SHA-256 by review.py. --preview needs no
approval and no TTS: it renders a silent rehearsal with estimated timing.
"""

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import time
import wave

from settings import load_config
from review import approval_path, verify as verify_review
import motion
from frames import (DeckSession, default_workers, needs_chip, render_parallel, render_states, render_subtitles,
                    storyboard, write_ffconcat)

SAMPLE_RATE = 48000


def run(command, cwd=None):
    result = subprocess.run(command, cwd=cwd, text=True, capture_output=True, encoding="utf-8", errors="replace")
    if result.returncode:
        raise RuntimeError(f"Command failed: {Path(command[0]).name}\n{result.stderr[-5000:]}")
    return result.stdout


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")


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


def probe_duration(path, ffprobe):
    information = json.loads(run([str(ffprobe), "-v", "error", "-show_format", "-of", "json", str(path)]))
    return float(information["format"]["duration"])


def audio_cues(audio, words, ffprobe):
    duration = probe_duration(audio, ffprobe)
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


# ------------------------------------------------------------------ narration
def synthesize_pages(narrations, config, cache, media, ffmpeg, ffprobe):
    from voice import synthesize

    pages = []
    for number, narration in enumerate(narrations, 1):
        print(f"配音 {number}/{len(narrations)}", flush=True)
        key = hashlib.sha256(json.dumps(["aliyun", narration, config["base_url"], config["model"], config["voice"]],
                                        ensure_ascii=False).encode()).hexdigest()
        cached_audio = cache / f"{key}.mp3"
        cached_words = cache / f"{key}.json"
        try:
            if not cached_audio.exists() or not cached_words.exists():
                raise FileNotFoundError
            duration, cues = audio_cues(cached_audio, cached_words, ffprobe)
        except (FileNotFoundError, ValueError, KeyError, TypeError, RuntimeError):
            synthesize(config, narration, cached_audio, cached_words, ffmpeg)
            duration, cues = audio_cues(cached_audio, cached_words, ffprobe)
        audio = media / f"page-{number:03d}.mp3"
        shutil.copy2(cached_audio, audio)
        pages.append({"audio": audio, "audio_duration": duration, "cues": cues})
    return pages


def build_narration(path, pages, offsets, total_seconds, ffmpeg, media):
    """Place each page's narration at its exact sample offset (PCM, no encoder delay)."""
    total = round(total_seconds * SAMPLE_RATE)
    silence = b"\0" * 4 * SAMPLE_RATE
    with wave.open(str(path), "wb") as combined:
        combined.setparams((2, 2, SAMPLE_RATE, 0, "NONE", "not compressed"))
        written = 0

        def pad(samples):
            nonlocal written
            while samples > 0:
                chunk = min(samples, SAMPLE_RATE)
                combined.writeframes(silence[:chunk * 4])
                samples -= chunk
                written += chunk

        for number, (page, offset) in enumerate(zip(pages, offsets), 1):
            if not page.get("audio"):
                continue
            pcm = media / f"page-{number:03d}.wav"
            run([str(ffmpeg), "-y", "-v", "error", "-i", str(page["audio"]), "-ar", str(SAMPLE_RATE), "-ac", "2",
                 "-c:a", "pcm_s16le", str(pcm)])
            with wave.open(str(pcm), "rb") as source:
                data = source.readframes(source.getnframes())
            start = round(offset * SAMPLE_RATE)
            if start > written:
                pad(start - written)
            elif start < written:
                data = data[(written - start) * 4:]
            combined.writeframes(data)
            written += len(data) // 4
            page["pcm"] = pcm
        if written < total:
            pad(total - written)
    return path


# ------------------------------------------------------------------ encoding
def encode(ffmpeg, frames_list, subtitles_list, audio, final, clean, fps, total, crf):
    """One FFmpeg pass: painted stills (+ subtitle layer) + narration → final, and optionally a clean copy."""
    x264 = ["-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf), "-tune", "stillimage",
            "-pix_fmt", "yuv420p", "-r", str(fps)]
    length = ["-t", f"{total:.4f}"]
    command = [str(ffmpeg), "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(frames_list)]
    if subtitles_list:
        command += ["-f", "concat", "-safe", "0", "-i", str(subtitles_list)]
    command += ["-i", str(audio)]
    audio_map = f"{2 if subtitles_list else 1}:a"
    overlay = "[base][subs]overlay=0:0:format=auto:shortest=1,format=yuv420p[picture]"
    if subtitles_list and clean:
        graph = (f"[0:v]fps={fps},format=rgb24,split=2[base][plain];[1:v]fps={fps},format=rgba[subs];"
                 f"{overlay};[plain]format=yuv420p[clean]")
    elif subtitles_list:
        graph = f"[0:v]fps={fps},format=rgb24[base];[1:v]fps={fps},format=rgba[subs];{overlay}"
    else:
        graph = f"[0:v]fps={fps},format=yuv420p[picture]"
    command += ["-filter_complex", graph, "-map", "[picture]", "-map", audio_map, *x264,
                "-c:a", "aac", "-b:a", "192k", *length, "-movflags", "+faststart", str(final)]
    if subtitles_list and clean:
        command += ["-map", "[clean]", *x264, "-an", *length, "-movflags", "+faststart", str(clean)]
    run(command)


# ------------------------------------------------------------------ 剪映 draft
def create_draft(output, video, pages, cues, width, height, fps, video_duration, stills=None):
    import pyJianYingDraft as draft

    folder = draft.DraftFolder(str(output))
    script = folder.create_draft("jianying-draft", width, height, fps)
    picture_track = script.append_track(draft.TrackSpec(draft.TrackType.video, "课件画面"))
    audio_track = script.append_track(draft.TrackSpec(draft.TrackType.audio, "中文旁白"))
    text_track = script.append_track(draft.TrackSpec(draft.TrackType.text, "讲解字幕"))
    if stills:
        for still in stills:
            timerange = draft.Timerange(round(still["start"] * 1000000), round(still["duration"] * 1000000))
            script.add_segment(draft.VideoSegment(str(still["image"]), timerange), picture_track)
    else:
        # one continuous clip with all motion; a frame of margin keeps it inside the media length
        length = max(1, math.floor((video_duration - 1 / fps) * 1000) * 1000)
        script.add_segment(draft.VideoSegment(str(video), draft.Timerange(0, length)), picture_track)
    for page in pages:
        if not page.get("audio"):
            continue
        timerange = draft.Timerange(round(page["offset"] * 1000000), round(page["audio_duration"] * 1000000))
        script.add_segment(draft.AudioSegment(str(page["audio"]), timerange), audio_track)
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
    meta["tm_duration"] = round(video_duration * 1000000)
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


# ------------------------------------------------------------------ report
def pacing(plans, entries, timeline, fps, lesson):
    report = []
    for index, plan in enumerate(plans):
        start, frames = timeline.starts[index], timeline.page_frames[index]
        runs = [entry[1] for entry in entries if start <= entry[2] < start + frames]
        longest = max(runs) / fps if runs else frames / fps
        beats = [beat for beat in plan.beats if beat["kind"] != "roadmap"]
        slide = lesson["slides"][index]
        warnings = []
        if longest > motion.MAX_STILL_WARN:
            warnings.append(f"画面有 {longest:.1f} 秒没有变化：把这段旁白拆成更多短句、按要点顺序讲，"
                            "或给截图要点加 focus 框")
        if plan.units and all(seg["unit"] == -1 for seg in plan.segments):
            warnings.append("旁白没有讲到页面上的任何要点，画面只能在结尾一次性出现")
        report.append({
            "page": index + 1, "title": slide.get("title", ""), "layout": plan.layout,
            "start": round(start / fps, 3), "duration": round(frames / fps, 3),
            "narration_start": round(start / fps + plan.lead, 3), "audio_duration": round(plan.audio_end - plan.lead, 3),
            "units": [{"kind": unit["kind"], "text": unit["text"][:40]} for unit in plan.units],
            "segments": [{"start": round(seg["start"], 2), "end": round(seg["end"], 2), "unit": seg["unit"],
                          "text": seg["text"]} for seg in plan.segments],
            "beats": plan.beats, "visual_changes": len(beats), "longest_still": round(longest, 2),
            "warnings": warnings,
        })
    return report


def inspect(html, width, channel, preview=False):
    """Open the deck once to validate it and read the reveal units of every page."""
    with DeckSession(html, width, channel, preview=preview) as session:
        return session.info, session.narrations, session.lesson, session.height


def produce(html, output, info, lesson, pages, height, ffmpeg, ffprobe, *, width=1920, fps=25, channel="auto",
            motion_on=True, transition="fade", subtitles="burn", preview=False, crf=18, keep_frames=False,
            draft=True, install_jianying=False, after_paint=None, workers=1):
    """Everything after the narration exists: plan, paint, mix, encode, report, 剪映 draft.

    pages: [{"audio": mp3 path or None, "audio_duration": seconds, "cues": [{start, end, text}]}]
    """
    media = output / "media"
    media.mkdir(parents=True, exist_ok=True)
    # 1. plan the motion
    plans, page_frames, chunks = [], [], []
    for index, (slide, page) in enumerate(zip(lesson["slides"], pages)):
        lead, frames = motion.page_timing(index, len(pages), page["audio_duration"], fps)
        plans.append(motion.PagePlan(index, info[index], slide, page["cues"], frames / fps, lead,
                                     page["audio_duration"], scale=width / 1280, motion=motion_on))
        page_frames.append(frames)
        chunks.append(motion.subtitle_chunks(
            [{"start": cue["start"] + lead, "end": cue["end"] + lead, "text": cue["text"]} for cue in page["cues"]]))
    timeline = motion.Timeline(plans, page_frames, fps, chunks,
                               crossfade=0.0 if transition == "none" else motion.CROSSFADE)
    total = timeline.frames / fps
    for index, page in enumerate(pages):
        page["offset"] = timeline.starts[index] / fps + plans[index].lead

    # 2. paint every distinct state once, then the subtitle layer
    frames_dir, subs_dir = media / "frames", media / "subtitles"

    def progress(frame, count, painted):
        print(f"画面 {frame + 1}/{count} 帧，已绘制 {painted} 张", flush=True)

    paint_started = time.time()
    entries = None
    if workers > 1 and len(pages) > 1:
        entries = render_parallel(html, width, channel, preview, timeline, frames_dir, min(workers, len(pages)))
    with DeckSession(html, width, channel, preview=preview) as session:
        if entries is None:
            entries = render_states(session, timeline.frames, timeline.state, frames_dir, fps, progress)
        sub_entries, sub_issues, chips = [], [], {}
        if subtitles == "burn":
            for index in range(len(pages)):
                start, frames = timeline.starts[index], timeline.page_frames[index]
                held = [entry for entry in entries if start <= entry[2] < start + frames]
                chips[index] = needs_chip(held[-1][0], info[index], width / 1280)
            sub_entries, sub_issues = render_subtitles(session, timeline.frames, timeline.subtitle, subs_dir,
                                                       width, height, chips)
        paint_seconds = time.time() - paint_started
    if after_paint:
        after_paint()

    # 3. sound + picture
    narration_audio = build_narration(media / "narration.wav", pages, [page["offset"] for page in pages],
                                      total, ffmpeg, media)
    frames_list = media / "frames.ffconcat"
    write_ffconcat(frames_list, [(entry[0], entry[1]) for entry in entries], fps)
    subtitles_list = None
    if sub_entries:
        subtitles_list = media / "subtitles.ffconcat"
        write_ffconcat(subtitles_list, [(entry[0], entry[1]) for entry in sub_entries], fps)
    final = output / ("preview.mp4" if preview else "final.mp4")
    clean = media / "picture-clean.mp4" if (sub_entries and draft) else None
    encode(ffmpeg, frames_list, subtitles_list, narration_audio, final, clean, fps, total, crf)
    if preview:
        narration_audio.unlink(missing_ok=True)  # the rehearsal track is only silence
    run([ffmpeg, "-v", "error", "-i", str(final), "-f", "null", "-"])
    video_duration = probe_duration(final, ffprobe)
    if abs(video_duration - total) > 2 / fps + 0.05:
        raise RuntimeError(f"Encoded duration {video_duration:.3f}s differs from the timeline {total:.3f}s")

    # 4. subtitles file, timeline report, storyboard
    all_cues = []
    for index, page_chunks in enumerate(chunks):
        offset = timeline.starts[index] / fps
        all_cues += [{"start": round(offset + chunk["start"], 3), "end": round(offset + chunk["end"], 3),
                      "text": chunk["text"]} for chunk in page_chunks]
    write_srt(output / "subtitles.srt", all_cues)
    report = pacing(plans, entries, timeline, fps, lesson)
    board = storyboard(entries, sub_entries, list(zip(timeline.starts, timeline.page_frames)), fps,
                       output / "storyboard.jpg")
    longest = max(page["longest_still"] for page in report)
    changes = sum(page["visual_changes"] for page in report) + len(report)
    write_json(output / "timeline.json", {
        "fps": fps, "frames": timeline.frames, "duration": round(total, 3), "painted_frames": len(entries),
        "subtitle_frames": len({str(entry[0]) for entry in sub_entries}), "paint_seconds": round(paint_seconds, 1),
        "average_seconds_per_change": round(total / max(changes, 1), 2), "longest_still": longest,
        "subtitle_chips": [index + 1 for index, chip in chips.items() if chip],
        "subtitle_overflow": sub_issues, "pages": report})

    # 5. editable 剪映 draft
    draft_path, installed_draft, draft_error = None, None, None
    if draft:
        draft_video = clean or final
        try:
            draft_path = create_draft(output, draft_video, pages, all_cues, width, height, fps,
                                      probe_duration(draft_video, ffprobe))
        except Exception as error:  # fall back to one still per page, as earlier versions did
            shutil.rmtree(output / "jianying-draft", ignore_errors=True)
            try:
                stills = []
                for index in range(len(pages)):
                    start, frames = timeline.starts[index], timeline.page_frames[index]
                    page_entries = [entry for entry in entries if start <= entry[2] < start + frames]
                    image = media / f"page-{index + 1:03d}.png"
                    shutil.copy2(page_entries[-1][0], image)
                    stills.append({"image": image, "start": start / fps, "duration": frames / fps})
                draft_path = create_draft(output, None, pages, all_cues, width, height, fps, total, stills)
                draft_error = f"动画片段导入失败，已改用每页静帧：{type(error).__name__}: {error}"
            except Exception as second:
                shutil.rmtree(output / "jianying-draft", ignore_errors=True)
                draft_error = f"{type(second).__name__}: {second}"
        if draft_path and install_jianying:
            installed_draft = install_jianying_draft(draft_path, output.name)
    if not keep_frames:
        shutil.rmtree(frames_dir, ignore_errors=True)
        shutil.rmtree(subs_dir, ignore_errors=True)
        for name in ("frames.ffconcat", "subtitles.ffconcat"):
            (media / name).unlink(missing_ok=True)
        for page in pages:
            if page.get("pcm"):
                Path(page["pcm"]).unlink(missing_ok=True)

    warnings = [f"第 {page['page']} 页：{text}" for page in report for text in page["warnings"]]
    warnings += [f"第 {issue['page']} 页字幕过长已缩小字号：{issue['text']}" for issue in sub_issues]
    return {
        "video": str(final), "clean_video": str(clean) if clean else None,
        "draft": str(draft_path) if draft_path else None, "draft_error": draft_error,
        "installed_jianying_draft": str(installed_draft) if installed_draft else None,
        "subtitles": str(output / "subtitles.srt"), "timeline": str(output / "timeline.json"),
        "storyboard": str(board), "duration": round(total, 3), "resolution": [width, height], "fps": fps,
        "pages": len(pages), "visual_changes": changes,
        "average_seconds_per_change": round(total / max(changes, 1), 2), "longest_still": longest,
        "painted_frames": len(entries), "paint_seconds": round(paint_seconds, 1), "warnings": warnings,
    }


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
                        help="Page change: fade = 0.4 s dissolve (default), none = cut")
    parser.add_argument("--motion", choices=("on", "off"), default="on",
                        help="on = build/focus/zoom with the narration (default); off = static pages")
    parser.add_argument("--subtitles", choices=("burn", "none"), default="burn",
                        help="burn = subtitles in the template's own type (default); none = clean picture")
    parser.add_argument("--preview", action="store_true",
                        help="Silent rehearsal with estimated timing: no TTS, no approval, no draft")
    parser.add_argument("--crf", type=int, default=18)
    parser.add_argument("--keep-frames", action="store_true", help="Keep painted frames for debugging")
    parser.add_argument("--workers", type=int, default=0,
                        help="Browser processes painting in parallel (0 = auto: half the CPU cores, at most 3)")
    parser.add_argument("--install-jianying", action="store_true",
                        help="Also install the draft into local JianyingPro Projects folder if found")
    parser.add_argument("--direct", action="store_true",
                        help="Allow direct rendering without a separate HTML review round when local credentials and a saved voice already exist")
    args = parser.parse_args()
    presentation_input = args.html.resolve(strict=True)
    if args.width <= 0 or args.width % 2 or not 12 <= args.fps <= 60:
        parser.error("--width must be positive and even; --fps must be between 12 and 60")
    config = load_config(args.config)
    if args.preview:
        review = None
        approval_mode = "preview"
    elif args.direct:
        if not (config.get("api_key") and config.get("base_url") and config.get("model") and config.get("voice")):
            parser.error("--direct requires existing local DashScope credentials and a saved voice; stop at HTML for first-time setup")
        review = None
        approval_mode = "direct_saved_voice"
    else:
        review = verify_review(presentation_input)
        approval_mode = "explicit_review"
    args.ffmpeg = args.ffmpeg or config.get("ffmpeg") or shutil.which("ffmpeg")
    args.ffprobe = args.ffprobe or config.get("ffprobe") or shutil.which("ffprobe")
    if not args.ffmpeg:
        parser.error("FFmpeg is required. Supply --ffmpeg or add it to PATH")
    ffmpeg = str(Path(args.ffmpeg).resolve())
    ffprobe = args.ffprobe or str(Path(ffmpeg).with_name("ffprobe.exe" if os.name == "nt" else "ffprobe"))
    output = args.output.resolve()
    if any((output / name).exists() for name in ("final.mp4", "preview.mp4", "jianying-draft")):
        parser.error("Use a new --output directory to preserve the existing delivery")
    output.mkdir(parents=True, exist_ok=True)
    media = output / "media"
    media.mkdir(exist_ok=True)
    os.environ["PATH"] = str(Path(ffmpeg).parent) + os.pathsep + os.environ.get("PATH", "")
    started = time.time()

    # 1. validate the deck in Chromium before any paid TTS call
    info, narrations, lesson, height = inspect(presentation_input, args.width, args.channel, args.preview)
    if review:
        verify_review(presentation_input)

    # 2. narration: measured TTS cues, or an estimate for the rehearsal
    if args.preview:
        pages = []
        for narration in narrations:
            cues = motion.estimate_cues(narration)
            pages.append({"audio": None, "audio_duration": cues[-1]["end"], "cues": cues})
    else:
        from voice import resolve_voice

        config = resolve_voice(config, args.config)
        cache = presentation_input.parent / ".narration-cache"
        cache.mkdir(exist_ok=True)
        pages = synthesize_pages(narrations, config, cache, media, ffmpeg, ffprobe)

    # 3. picture, sound, reports, draft
    result = produce(presentation_input, output, info, lesson, pages, height, ffmpeg, ffprobe,
                     width=args.width, fps=args.fps, channel=args.channel, motion_on=args.motion == "on",
                     transition=args.transition, subtitles=args.subtitles, preview=args.preview, crf=args.crf,
                     keep_frames=args.keep_frames, draft=not args.preview, install_jianying=args.install_jianying,
                     after_paint=(lambda: verify_review(presentation_input)) if review else None,
                     workers=args.workers or default_workers())
    if not args.preview:
        delivered = output / presentation_input.name
        if delivered != presentation_input:
            shutil.copy2(presentation_input, delivered)
            if review:
                shutil.copy2(approval_path(presentation_input), approval_path(delivered))
    result.update({
        "preview": args.preview,
        "approval_mode": approval_mode,
        "html": str(output / presentation_input.name) if not args.preview else str(presentation_input),
        "review": str(approval_path(output / presentation_input.name)) if review else None,
        "motion": args.motion, "transition": args.transition, "subtitle_mode": args.subtitles,
        "render_seconds": round(time.time() - started, 1),
        "validation": {"full_decode": True, "duration_matches_timeline": True, "draft_ui_opened": False,
                       "approved_html_sha256": review["sha256"] if review else None},
    })
    if not args.preview:
        result.update({"tts": "aliyun", "model": config["model"], "voice": config["voice"],
                       "voice_kind": config.get("voice_kind"), "voice_region": config.get("voice_region"),
                       "subtitle_alignment": "measured sentence PCM samples; clauses by character weight"})
    else:
        result["subtitle_alignment"] = "estimated (preview, ~4.4 characters per second)"
    write_json(output / "delivery.json", result)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
