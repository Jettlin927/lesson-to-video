"""Narration-synced motion planning for lesson videos (pure Python, deterministic).

The narration is the clock. Each sentence cue is split into clauses, every clause
is matched to the slide's reveal units (points, table rows, code lines, callout)
in reading order, and the page is built step by step while the narrator speaks:

* the unit being explained is revealed and in focus, units already covered dim;
* a checklist item gets its tick, a metric counts up, a long explanation gets a
  highlighter sweep;
* on screenshot pages the camera moves to the author's focus box (or to the
  region a location word such as 「右上角」 names) and a spotlight frames it;
* the page closes on a short recap with everything visible.

Nothing here touches a browser. state(frame) returns plain numbers that
assets/video/runtime.js applies, so the same lesson always renders the same frames.
"""

import math
import re

# ---------------------------------------------------------------- timing knobs
CROSSFADE = 0.40        # page dissolve
LEAD_IN = 0.35          # silence before narration on a page
FIRST_LEAD_IN = 0.55    # the opening page builds in before the first word
TAIL = 0.50             # silence after narration on a page
END_HOLD = 1.30         # last page holds, then fades to black
END_FADE = 0.60
START_FADE = 0.45
REVEAL = 0.50           # unit build-in
ANTICIPATE = 0.12       # visuals land just before the words
FOCUS = 0.34            # dim / undim
STAGGER = 0.09          # several units revealed by one clause
GHOST = 0.26            # roadmap opacity during a long introduction
LONG_INTRO = 4.5
MARK_AFTER = 4.6        # highlighter sweep when one point is held this long
CAMERA = 0.90
RETURN = 0.70           # camera back to the full screenshot at the end of a page
RECAP_TIME = 0.34
CAMERA_GAP = 1.40       # minimum time between two camera moves
COUNT = 0.95
MAX_STILL_WARN = 8.0    # pacing report: longest unchanged picture

PUNCT_PAUSE = {"，": .8, ",": .8, "、": .45, "；": .9, ";": .9, "：": .7, ":": .7,
               "。": 1.0, "！": 1.0, "？": 1.0, "!": 1.0, "?": 1.0, "…": .8}
CLAUSE = re.compile(r"[^，,；;：:]+[，,；;：:]?")
SENTENCE = re.compile(r"[^。！？!?；;\n]+[。！？!?；;]?")


# ---------------------------------------------------------------- easing
def ease_out(p):
    return 1 - (1 - p) ** 3


def ease_in_out(p):
    return 4 * p ** 3 if p < .5 else 1 - (-2 * p + 2) ** 3 / 2


def ease_sine(p):
    return -(math.cos(math.pi * p) - 1) / 2


class Track:
    """Scalar keyframes: from time t0, move to `target` over `duration`."""

    def __init__(self, initial=0.0):
        self.initial = initial
        self.keys = []

    def to(self, t0, target, duration, ease=ease_out):
        self.keys.append((t0, duration, target, ease))
        self.keys.sort(key=lambda key: key[0])
        return self

    @staticmethod
    def _interp(segment, t):
        t0, duration, start, target, ease = segment
        if duration <= 0 or t >= t0 + duration:
            return target
        if t <= t0:
            return start
        return start + (target - start) * ease((t - t0) / duration)

    def at(self, t):
        value, current = self.initial, None
        for t0, duration, target, ease in self.keys:
            if t0 > t:
                break
            if current:
                value = self._interp(current, t0)
            current = (t0, duration, value, target, ease)
        return self._interp(current, t) if current else value

    def last(self):
        return self.keys[-1][2] if self.keys else self.initial


class CameraTrack:
    """Framing keyframes (x, y, zoom) in screenshot fractions; zoom moves in log space."""

    def __init__(self):
        self.keys = []

    def to(self, t0, framing, duration):
        self.keys.append((t0, duration, framing))
        self.keys.sort(key=lambda key: key[0])

    def at(self, t):
        value, current = (0.0, 0.0, 1.0), None
        for t0, duration, target in self.keys:
            if t0 > t:
                break
            if current:
                value = self._interp(current, t0)
            current = (t0, duration, value, target)
        return self._interp(current, t) if current else value

    @staticmethod
    def _interp(segment, t):
        t0, duration, start, target = segment
        if duration <= 0 or t >= t0 + duration:
            return target
        if t <= t0:
            return start
        p = ease_in_out((t - t0) / duration)
        (x0, y0, z0), (x1, y1, z1) = start, target
        zoom = math.exp(math.log(z0) + (math.log(z1) - math.log(z0)) * p)
        # interpolate the view centre, then re-derive the corner for this zoom
        cx0, cy0 = x0 + .5 / z0, y0 + .5 / z0
        cx1, cy1 = x1 + .5 / z1, y1 + .5 / z1
        cx, cy = cx0 + (cx1 - cx0) * p, cy0 + (cy1 - cy0) * p
        size = 1 / zoom
        return (min(max(cx - size / 2, 0), 1 - size), min(max(cy - size / 2, 0), 1 - size), zoom)


# ---------------------------------------------------------------- text matching
CN = "零一二三四五六七八九"
STOP = {"我们", "你们", "这个", "那个", "一个", "就是", "可以", "然后", "这里", "现在", "大家", "进行", "的话",
        "之后", "如果", "时候", "这样", "一下", "还是", "已经", "需要", "所以", "因为", "但是", "不是", "没有",
        "什么", "怎么", "一定", "自己", "起来", "出来", "是不", "不会", "我们的", "这一", "一页", "这页", "画面",
        "先看", "接下", "下来", "来看", "看看", "的时", "了一", "是一", "在这", "这时"}


def _cn_int(match):
    number = int(match.group(0))
    if number < 10:
        return CN[number]
    if number < 100:
        tens, ones = divmod(number, 10)
        return ("" if tens == 1 else CN[tens]) + "十" + (CN[ones] if ones else "")
    return match.group(0)


def normalize(text):
    text = re.sub(r"\d+", _cn_int, text.lower())
    return "".join(ch for ch in text if ch.isalnum() or "一" <= ch <= "鿿")


def grams(text):
    chars = normalize(text)
    found = {chars[i:i + 2] for i in range(len(chars) - 1)}
    found |= {word for word in re.findall(r"[a-z]{3,}", text.lower())}
    return found - STOP


def similarity(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / math.sqrt(len(a) * len(b))


ORDINALS = [(re.compile(r"首先|第一[步点个条项拍是部]?|一是|其一"), 0),
            (re.compile(r"其次|第二[步点个条项拍是部]?|二是|其二"), 1),
            (re.compile(r"第三[步点个条项拍是部]?|三是|其三"), 2),
            (re.compile(r"第四[步点个条项拍是部]?|四是"), 3),
            (re.compile(r"第五[步点个条项拍是部]?|五是"), 4)]
LAST = re.compile(r"最后(?!提醒)|最后一[步点条项]")
RECAP = re.compile(r"总结|回顾|记住|一句话|小结|总的来说|综上|总之|带走")


def ordinal_of(text, count):
    for pattern, index in ORDINALS:
        if pattern.search(text) and index < count:
            return index
    if LAST.search(text) and count > 1:
        return count - 1
    return None


# ---------------------------------------------------------------- segments
def text_weight(text):
    weight = 0.0
    for ch in text:
        if ch in PUNCT_PAUSE:
            weight += PUNCT_PAUSE[ch]
        elif "一" <= ch <= "鿿":
            weight += 1.0
        elif ch.isalnum():
            weight += .5
        elif not ch.isspace():
            weight += .2
    return max(weight, .5)


def segments(cues):
    """Split exact sentence cues into clauses; clause times follow character weight."""
    result = []
    for number, cue in enumerate(cues):
        parts = [part for part in CLAUSE.findall(cue["text"]) if part.strip()] or [cue["text"]]
        merged = []
        for part in parts:
            if merged and len(normalize(merged[-1])) < 4:
                merged[-1] += part
            else:
                merged.append(part)
        if len(merged) > 1 and len(normalize(merged[-1])) < 4:
            merged[-2] += merged.pop()
        weights = [text_weight(part) for part in merged]
        total = sum(weights)
        start, span = cue["start"], cue["end"] - cue["start"]
        clock = start
        for part, weight in zip(merged, weights):
            length = span * weight / total
            result.append({"text": part.strip(), "start": clock, "end": clock + length, "sentence": number})
            clock += length
    return result


def align(segs, units, intro_allowed=True):
    """Monotonic alignment of clauses to reveal units.

    States: -1 = introduction (nothing explained yet), 0..U-1 = unit in focus,
    U = recap. Similarity drives the path; a proportional prior keeps it sensible
    when the narration paraphrases instead of repeating the slide text.
    """
    count = len(units)
    if not segs:
        return []
    if not count:
        return [-1] * len(segs)
    unit_grams = [grams(unit.get("label", "") + " " + unit["text"]) for unit in units]
    labels = [normalize(unit.get("label", "")) for unit in units]
    seg_grams = [grams(seg["text"]) for seg in segs]
    total = len(segs)

    def node(j, k):
        text = segs[j]["text"]
        if k == -1:
            if not intro_allowed:
                return -9.0
            best = max(similarity(seg_grams[j], g) for g in unit_grams)
            return (.16 if j == 0 else .03) - .6 * best
        if k == count:
            return (.18 if RECAP.search(text) else -.08) - .4 * max(similarity(seg_grams[j], g) for g in unit_grams)
        score = similarity(seg_grams[j], unit_grams[k])
        if labels[k] and len(labels[k]) >= 2 and labels[k] in normalize(text):
            score += .35
        hint = ordinal_of(text, count)
        if hint is not None:
            score += .32 if hint == k else -.12
        score -= .22 * abs((j + .5) / total - (k + .5) / count)
        return score

    def move(k0, k1):
        if k1 == k0:
            return 0.0
        skipped = max(0, min(k1, count) - max(k0, -1) - 1) if k1 < count else max(0, count - 1 - k0)
        return -.02 - .24 * skipped

    states = list(range(-1, count + 1))
    best = [{} for _ in segs]
    back = [{} for _ in segs]
    for k in states:
        best[0][k] = node(0, k) + (move(-1, k) if k >= 0 else 0)
    for j in range(1, total):
        for k in states:
            options = [(best[j - 1][k0] + move(k0, k), k0) for k0 in states if k0 <= k]
            value, origin = max(options)
            best[j][k] = value + node(j, k)
            back[j][k] = origin
    finals = [k for k in states if k >= count - 1]
    k = max(finals, key=lambda state: best[-1][state])
    path = [k]
    for j in range(total - 1, 0, -1):
        k = back[j][k]
        path.append(k)
    return path[::-1]


# ---------------------------------------------------------------- screenshot framing
REGIONS = [
    (re.compile(r"左上"), (0.0, 0.0, .55, .55)), (re.compile(r"右上"), (.45, 0.0, .55, .55)),
    (re.compile(r"左下"), (0.0, .45, .55, .55)), (re.compile(r"右下"), (.45, .45, .55, .55)),
    (re.compile(r"左侧|左边|左栏|左半|最左"), (0.0, 0.0, .58, 1.0)),
    (re.compile(r"右侧|右边|右栏|右半|最右"), (.42, 0.0, .58, 1.0)),
    (re.compile(r"顶部|上方|最上|顶栏|上面"), (0.0, 0.0, 1.0, .42)),
    (re.compile(r"底部|下方|最下|底栏|下面"), (0.0, .58, 1.0, .42)),
    (re.compile(r"中间|中央|正中"), (.18, .18, .64, .64)),
]


def region_of(text):
    for pattern, box in REGIONS:
        if pattern.search(text):
            return box
    return None


def framing_for(box, max_zoom, fill=.74):
    x, y, w, h = box
    zoom = max(1.0, min(max_zoom, fill / max(w, h, 1e-3)))
    size = 1 / zoom
    cx, cy = x + w / 2, y + h / 2
    return (min(max(cx - size / 2, 0), 1 - size), min(max(cy - size / 2, 0), 1 - size), zoom)


def spot_in_view(box, framing, pad=.012):
    x, y, w, h = box
    fx, fy, zoom = framing
    sx, sy = (x - pad - fx) * zoom, (y - pad - fy) * zoom
    sw, sh = (w + 2 * pad) * zoom, (h + 2 * pad) * zoom
    left, top = max(sx, .004), max(sy, .004)
    right, bottom = min(sx + sw, .996), min(sy + sh, .996)
    return (left, top, max(right - left, 0), max(bottom - top, 0))


# ---------------------------------------------------------------- numbers
NUMBER = re.compile(r"^([+\-−]?)(\d[\d,]*)(?:\.(\d+))?$")


def count_text(final, progress):
    """Format an intermediate count-up value like the final figure (commas, decimals, sign)."""
    match = NUMBER.match(final or "")
    if not match or progress >= 1:
        return final
    sign, whole, decimals = match.groups()
    value = float(whole.replace(",", "") + ("." + decimals if decimals else ""))
    current = value * progress
    places = len(decimals) if decimals else 0
    text = f"{current:,.{places}f}" if "," in whole else f"{current:.{places}f}"
    return sign + text


# ---------------------------------------------------------------- page plan
class PagePlan:
    def __init__(self, index, info, slide_meta, cues, duration, lead, audio_duration, scale=1.5, motion=True):
        self.index = index
        self.scale = scale
        self.motion = motion
        self.info = info
        self.duration = duration
        self.lead = lead
        self.audio_end = lead + audio_duration
        self.units = info.get("units", [])
        self.layout = info.get("layout", "")
        count = len(self.units)
        self.v = [Track(0.0) for _ in self.units]
        self.d = [Track(0.0) for _ in self.units]
        self.h = [Track(0.0) for _ in self.units]
        self.mk = [Track(0.0) for _ in self.units]
        self.ck = [Track(0.0) for _ in self.units]
        self.cnt = [Track(0.0) for _ in self.units]
        self.te = [Track(0.0).to(.04, 1, .56), Track(0.0).to(.26, 1, .56), Track(0.0).to(.42, 1, .6)]
        self.camera = CameraTrack()
        self.spot_alpha = Track(0.0)
        self.spots = []          # (t_from, box_in_view)
        self.beats = []          # pacing / report
        shifted = [{"start": cue["start"] + lead, "end": cue["end"] + lead, "text": cue["text"]} for cue in cues]
        self.segments = segments(shifted)
        self.path = align(self.segments, self.units)
        for seg, state in zip(self.segments, self.path):
            seg["unit"] = state
        self._build(slide_meta)

    # -- helpers
    def _items(self):
        return [i for i, unit in enumerate(self.units) if unit["kind"] in ("item", "callout")]

    def _reveal(self, i, t):
        if self.v[i].last() >= 1:
            return
        self.v[i].to(t, 1.0, REVEAL)
        unit = self.units[i]
        if unit.get("num") and NUMBER.match(unit["num"]):
            self.cnt[i].to(t + .08, 1.0, COUNT, ease_out)
        if self.layout == "checklist" and unit["kind"] == "item":
            self.ck[i].to(t + .42, 1.0, .36, ease_in_out)

    def _build(self, meta):
        count = len(self.units)
        units_kind = [unit["kind"] for unit in self.units]
        if not self.motion:
            # static pages: everything visible from the first frame, no camera
            self.v = [Track(1.0) for _ in self.units]
            self.ck = [Track(1.0) for _ in self.units]
            self.cnt = [Track(1.0) for _ in self.units]
            return
        # checklist ticks and metric counts start empty; everything else starts at its final look
        for i, unit in enumerate(self.units):
            if not (unit.get("num") and NUMBER.match(unit["num"])):
                self.cnt[i] = Track(1.0)
            if not (self.layout == "checklist" and unit["kind"] == "item"):
                self.ck[i] = Track(1.0)
        if not count:
            self._camera(meta)
            return
        changes = []
        for seg in self.segments:
            if not changes or changes[-1][1] != seg["unit"]:
                changes.append((seg["start"], seg["unit"]))
        # a long introduction shows the roadmap faintly instead of an empty page
        if changes and changes[0][1] == -1 and count >= 2:
            intro_end = changes[1][0] if len(changes) > 1 else self.audio_end
            if intro_end - changes[0][0] > LONG_INTRO:
                for i in self._items():
                    self.v[i].to(changes[0][0] + 1.0, GHOST, .7)
                self.beats.append({"time": round(changes[0][0] + 1.0, 2), "kind": "roadmap"})
        focus_start = {}
        previous = -1
        for number, (t, state) in enumerate(changes):
            at = max(t - ANTICIPATE, 0.0)
            if 0 <= state < count:
                newly = [i for i in range(0, state + 1) if self.v[i].last() < 1]
                for order, i in enumerate(newly):
                    self._reveal(i, at + order * STAGGER)
                aside = units_kind[state] == "callout"
                for i in range(count):
                    kind = units_kind[i]
                    if aside:
                        continue  # a callout is an aside: it appears, the points stay as they are
                    if kind in ("item", "callout"):
                        target = 1.0 if i < state and kind == "item" else 0.0
                        if i <= state and self.d[i].last() != target:
                            self.d[i].to(at, target, FOCUS)
                    else:
                        target = 1.0 if i == state else 0.0
                        if self.h[i].last() != target:
                            self.h[i].to(at, target, FOCUS)
                if 0 <= previous < count and previous != state and self.mk[previous].last() > 0:
                    self.mk[previous].to(at, 0.0, .3)
                focus_start[state] = t
                self.beats.append({"time": round(at, 2), "kind": "focus", "unit": state,
                                   "text": self.units[state]["text"][:24]})
            elif state == count:
                self._recap(at)
                self.beats.append({"time": round(at, 2), "kind": "recap"})
            next_t = changes[number + 1][0] if number + 1 < len(changes) else self.audio_end
            if 0 <= state < count and units_kind[state] == "item" and next_t - t >= MARK_AFTER:
                self.mk[state].to(t + 1.5, 1.0, .85, ease_in_out)
                self.beats.append({"time": round(t + 1.5, 2), "kind": "mark", "unit": state})
            previous = state
        # every unit must be on screen before the page ends
        last_t = max(changes[-1][0] - ANTICIPATE, 0.0)
        for i in range(count):
            if self.v[i].last() < 1:
                self._reveal(i, last_t)
        if changes[-1][1] != count and count >= 2:
            self._recap(self.audio_end + .04)
            self.beats.append({"time": round(self.audio_end + .04, 2), "kind": "recap"})
        self._camera(meta)

    def _recap(self, t):
        for i in range(len(self.units)):
            if self.d[i].last() != 0:
                self.d[i].to(t, 0.0, RECAP_TIME)
            if self.h[i].last() != 0:
                self.h[i].to(t, 0.0, RECAP_TIME)
            if self.mk[i].last() != 0:
                self.mk[i].to(t, 0.0, RECAP_TIME)

    def _camera(self, meta):
        shot = self.info.get("shot")
        if not shot or not shot.get("width"):
            return
        shown = shot["width"] * self.scale  # canvas px → output px
        self.max_zoom = max(1.25, min(2.2, 1.4 * shot["naturalWidth"] / max(shown, 1)))
        focus = meta.get("focus") or []
        item_units = [i for i, unit in enumerate(self.units) if unit["kind"] == "item"]
        full = (0.0, 0.0, 1.0)
        current, current_box, previous_state = full, None, None
        moves = []  # (time, framing, box)
        for seg in self.segments:
            state = seg["unit"]
            changed = state != previous_state
            previous_state = state
            box = None
            if state in item_units:
                point = item_units.index(state)
                if point < len(focus) and focus[point]:
                    box = tuple(focus[point])
            if box:
                target = framing_for(box, self.max_zoom)
            else:
                region = region_of(seg["text"])
                if region:
                    target = framing_for(region, self.max_zoom, fill=.92)
                elif changed:
                    target = full
                else:
                    continue
            target = tuple(round(v, 4) for v in target)
            if target == current and box == current_box:
                continue
            t = max(seg["start"] - .2, .05)
            if moves and t - moves[-1][0] < CAMERA_GAP:
                t = moves[-1][0] + CAMERA_GAP
            if t > self.audio_end:
                continue
            moves.append((t, target, box))
            current, current_box = target, box
        if current != full and moves:
            # back to the whole screenshot, finished before the page dissolves away
            latest = self.duration - RETURN - .08
            back = min(self.audio_end + .05, latest)
            if back >= moves[-1][0] + CAMERA + .2:
                moves.append((back, full, None))
        for number, (t, framing, box) in enumerate(moves):
            if self.spot_alpha.last() > 0:
                self.spot_alpha.to(t - .2, 0.0, .18)
            self.camera.to(t, framing, RETURN if framing == full and number == len(moves) - 1 and number else CAMERA)
            if box:
                self.spots.append((t + CAMERA * .8, spot_in_view(box, framing)))
                self.spot_alpha.to(t + CAMERA * .8, 1.0, .3)
            self.beats.append({"time": round(t, 2), "kind": "camera", "zoom": round(framing[2], 2),
                               "spotlight": bool(box)})

    # -- state
    def state(self, t):
        units = []
        for i, unit in enumerate(self.units):
            row = [r3(self.v[i].at(t)), r3(self.d[i].at(t)), r3(self.h[i].at(t)),
                   r3(self.mk[i].at(t)), r3(self.ck[i].at(t))]
            if unit.get("num") is not None:
                row.append(count_text(unit["num"], ease_out(min(max(self.cnt[i].at(t), 0.0), 1.0))))
            units.append(row)
        state = {"page": self.index, "te": [r3(track.at(t)) for track in self.te], "u": units}
        if self.info.get("shot"):
            x, y, zoom = self.camera.at(t)
            state["cam"] = [r4(x), r4(y), r4(zoom)]
            alpha = self.spot_alpha.at(t)
            box = None
            for t_from, candidate in self.spots:
                if t_from - .25 <= t:
                    box = candidate
            state["spot"] = [r4(v) for v in box] + [r3(alpha)] if box and alpha > 0 else None
        return state


def r3(value):
    return round(value + 0.0, 3)


def r4(value):
    return round(value + 0.0, 4)


# ---------------------------------------------------------------- subtitles
SUB_MAX = 22
SUB_BREAK = "，；：,;: "
SUB_BREAK_SOFT = "、"
TRAILING = "，。、；：,.;:"


def subtitle_chunks(cues, max_chars=SUB_MAX):
    """Readable one-line subtitles: break long sentences at punctuation, time by character weight."""
    result = []
    for cue in cues:
        text = cue["text"].strip()
        pieces, rest = [], text
        while len(rest) > max_chars:
            window = rest[:max_chars + 1]
            cut = max((i + 1 for i, ch in enumerate(window) if ch in SUB_BREAK and i >= 5), default=0)
            if not cut:
                cut = max((i + 1 for i, ch in enumerate(window) if ch in SUB_BREAK_SOFT and i >= 5), default=0)
            if not cut:
                cut = max_chars
            pieces.append(rest[:cut])
            rest = rest[cut:]
        if rest.strip():
            pieces.append(rest)
        weights = [text_weight(piece) for piece in pieces]
        total = sum(weights) or 1
        clock, span = cue["start"], cue["end"] - cue["start"]
        for piece, weight in zip(pieces, weights):
            length = span * weight / total
            shown = piece.strip().rstrip(TRAILING).strip().replace("，", "\u3000").replace(",", " ")
            if shown:
                result.append({"start": clock, "end": clock + length, "text": shown})
            clock += length
    return result


# ---------------------------------------------------------------- whole video
class Timeline:
    def __init__(self, plans, page_frames, fps, subtitles, crossfade=CROSSFADE):
        self.crossfade = crossfade
        self.plans = plans
        self.fps = fps
        self.page_frames = page_frames
        self.starts = []
        total = 0
        for frames in page_frames:
            self.starts.append(total)
            total += frames
        self.frames = total
        self.subtitles = subtitles  # per page: [{start,end,text}] in page time
        self._final = {}

    def locate(self, frame):
        page = 0
        for i, start in enumerate(self.starts):
            if frame >= start:
                page = i
        return page, (frame - self.starts[page]) / self.fps

    def state(self, frame):
        page, t = self.locate(frame)
        state = self.plans[page].state(t)
        prev, mix = -1, 1.0
        if page > 0 and t < self.crossfade:
            prev, mix = page - 1, r3(ease_in_out(t / self.crossfade))
            if prev not in self._final:
                self._final[prev] = self.plans[prev].state((self.page_frames[prev] - 1) / self.fps)
            state["prevState"] = self._final[prev]
        state["prev"], state["mix"] = prev, mix
        absolute = frame / self.fps
        total = self.frames / self.fps
        fade = 0.0
        if absolute < START_FADE:
            fade = 1 - ease_out(absolute / START_FADE)
        if absolute > total - END_FADE:
            fade = max(fade, ease_in_out(min(1.0, (absolute - (total - END_FADE)) / END_FADE)))
        state["fade"] = r3(fade)
        return state

    def subtitle(self, frame):
        page, t = self.locate(frame)
        chunks = self.subtitles[page]
        for number, chunk in enumerate(chunks):
            following = chunks[number + 1]["start"] if number + 1 < len(chunks) else None
            end = chunk["end"] + .18
            if following is not None and following - chunk["end"] < .45:
                end = following
            if chunk["start"] - .04 <= t < end:
                return page, chunk["text"]
        return page, ""


def estimate_cues(narration, rate=4.4):
    """Preview timing without TTS: about 4.4 Chinese characters per second plus punctuation pauses."""
    cues, clock = [], 0.0
    for sentence in [match.strip() for match in SENTENCE.findall(narration) if match.strip()]:
        duration = .2 + sum(1 / rate if ("一" <= ch <= "鿿") else (.5 / rate if ch.isalnum() else 0)
                            for ch in sentence) + sum(PUNCT_PAUSE.get(ch, 0) * .22 for ch in sentence)
        cues.append({"start": round(clock, 3), "end": round(clock + duration, 3), "text": sentence})
        clock += duration
    return cues


def page_timing(index, total_pages, audio_duration, fps):
    lead = FIRST_LEAD_IN if index == 0 else LEAD_IN
    tail = END_HOLD if index == total_pages - 1 else TAIL
    frames = math.ceil((lead + audio_duration + tail) * fps)
    return lead, frames


# ---------------------------------------------------------------- authoring check (no browser)
def units_from_slide(slide, index):
    """Reveal units as the video runtime will find them, derived from lesson data alone."""
    layout = slide.get("layout") or ""
    labels = slide.get("labels") or []
    points = slide.get("points") or []
    units = []
    if layout == "table" and slide.get("table"):
        units += [{"kind": "row", "text": " ".join(str(c) for c in row), "label": ""} for row in slide["table"].get("rows", [])]
    if layout == "formula" and slide.get("code"):
        raw_code = slide["code"].get("content", "") if isinstance(slide["code"], dict) else slide["code"]
        units += [{"kind": "line", "text": line.strip(), "label": ""}
                  for line in str(raw_code).split("\n") if line.strip()]
    for number, point in enumerate(points):
        label = labels[number] if number < len(labels) else ""
        num = None
        if layout == "metric" and label:
            match = re.match(r"^\D*?([+\-−]?\d[\d,.]*)", label.strip())
            num = match.group(1) if match else None
        units.append({"kind": "item", "text": (label + " " + point).strip(), "label": label, "num": num})
    if slide.get("callout"):
        units.append({"kind": "callout", "text": slide["callout"], "label": ""})
    shot = {"naturalWidth": 1600, "naturalHeight": 900, "width": 760, "height": 428} if slide.get("screenshot") else None
    return {"layout": layout or ("cover" if index == 0 else ""), "cover": layout == "cover", "units": units, "shot": shot}


def check_lesson(lesson, fps=25):
    """Estimate pacing from narration text only: which point each sentence lands on, and the longest still."""
    pages, slides = [], lesson.get("slides", [])
    for index, slide in enumerate(slides):
        narration = (slide.get("narration") or "").strip()
        cues = estimate_cues(narration) if narration else []
        audio = cues[-1]["end"] if cues else 0.0
        lead, frames = page_timing(index, len(slides), audio, fps)
        info = units_from_slide(slide, index)
        plan = PagePlan(index, info, slide, cues, frames / fps, lead, audio)
        times = sorted({0.0, frames / fps, *[beat["time"] for beat in plan.beats if beat["kind"] != "roadmap"]})
        gaps = [b - a for a, b in zip(times, times[1:])]
        focused = {seg["unit"] for seg in plan.segments}
        missed = [unit["text"][:20] for number, unit in enumerate(plan.units)
                  if number not in focused and unit["kind"] == "item"]
        warnings = []
        if gaps and max(gaps) > MAX_STILL_WARN:
            warnings.append(f"约 {max(gaps):.0f} 秒画面不变：拆成短句、按要点顺序讲，或给截图要点加 focus")
        if frames / fps > 40:
            warnings.append(f"旁白约 {frames / fps:.0f} 秒，偏长：考虑拆成两页")
        if missed and len(plan.units) > 1 and info["layout"] not in ("cover", "section"):
            warnings.append("旁白没有明显讲到：" + "、".join(missed) + "（复用要点里的关键词）")
        pages.append({"page": index + 1, "title": slide.get("title", ""), "layout": info["layout"],
                      "seconds": round(frames / fps, 1), "visual_changes": len(times) - 2,
                      "longest_still": round(max(gaps), 1) if gaps else 0.0,
                      "sentences": [{"text": seg["text"], "unit": seg["unit"]} for seg in plan.segments],
                      "warnings": warnings})
    total = sum(page["seconds"] for page in pages)
    changes = sum(page["visual_changes"] for page in pages) + len(pages)
    return {"estimated_seconds": round(total, 1), "pages": len(pages),
            "average_seconds_per_change": round(total / max(changes, 1), 1),
            "longest_still": max((page["longest_still"] for page in pages), default=0.0),
            "warnings": [f"第 {page['page']} 页：{text}" for page in pages for text in page["warnings"]],
            "detail": pages}


def _load_lesson(path):
    import json
    from pathlib import Path

    text = Path(path).read_text(encoding="utf-8-sig")
    if str(path).lower().endswith((".html", ".htm")):
        match = re.search(r'<script id="lesson-metadata" type="application/json">(.*?)</script>', text, re.S)
        if not match:
            raise ValueError("HTML has no lesson-metadata JSON")
        text = match.group(1).replace("\\u003c", "<")
    return json.loads(text)


def main():
    import argparse
    import json

    parser = argparse.ArgumentParser(description="Check narration pacing before rendering (fast, no browser, no TTS).")
    parser.add_argument("action", choices=["check"])
    parser.add_argument("lesson", help="lesson.json or the generated lesson HTML")
    parser.add_argument("--detail", action="store_true", help="Also print sentence-to-point alignment per page")
    args = parser.parse_args()
    report = check_lesson(_load_lesson(args.lesson))
    if not args.detail:
        report.pop("detail")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
