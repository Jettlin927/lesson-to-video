"""Build an offline comparison gallery from the same slides used for production.

    python scripts/style_picker.py assets/style-picker/index.html
    python scripts/style_picker.py assets/style-picker/index.html --standalone 独立模板
"""

import argparse
import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory

from html_deck import build as build_deck
from style_catalog import STYLES
from slide_layouts import choose_layout

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets" / "style-picker"


def standalone_name(index, key, meta):
    return f"{index:02d} {meta['title']}（{key}）.html"


def build(output, sample=None, standalone=None):
    source = Path(sample or ASSETS / "sample.json").resolve()
    lesson = json.loads(source.read_text(encoding="utf-8-sig"))
    # Images recur on covers, operation slides and across themes. Store each only once.
    image_keys = {}
    def intern_image(match):
        image = match.group()
        if image not in image_keys:
            image_keys[image] = f"__LESSON_PREVIEW_IMAGE_{len(image_keys)}__"
        return image_keys[image]

    # Show three ways to teach with the same screenshot in the gallery only.
    # The authored lesson on disk retains its original page count.
    example = next((slide for slide in lesson["slides"] if slide.get("screenshot")), None)
    if example:
        layouts_present = {choose_layout(slide, i) for i, slide in enumerate(lesson["slides"])}
        insert_at = lesson["slides"].index(example) + 1
        alternatives = [dict(example, layout=layout)
                        for layout in ("visual-focus", "visual-split", "visual-caption")
                        if layout not in layouts_present]
        lesson["slides"][insert_at:insert_at] = alternatives
    for slide in lesson["slides"]:
        if slide.get("screenshot"):
            slide["screenshot"] = str((source.parent / slide["screenshot"]).resolve())

    if standalone:
        standalone = Path(standalone).resolve()
        standalone.mkdir(parents=True, exist_ok=True)
        for old in standalone.glob("*.html"):
            old.unlink()

    styles = []
    with TemporaryDirectory(prefix="course-style-picker-") as tmp:
        preview = Path(tmp) / "preview.json"
        preview.write_text(json.dumps(lesson, ensure_ascii=False), encoding="utf-8")
        for number, (key, meta) in enumerate(STYLES.items(), 1):
            dest = Path(tmp) / (key + ".html")
            build_deck(preview, dest, key)
            full = dest.read_text(encoding="utf-8")
            if standalone:
                (standalone / standalone_name(number, key, meta)).write_text(full, encoding="utf-8")
            document = re.sub(r"data:image/[\w.+-]+;base64,[A-Za-z0-9+/=]+", intern_image, full)
            styles.append(dict(id=key, number=number, title=meta["title"], category=meta.get("category", "教学"),
                               description=meta.get("description", ""), lineage=meta.get("lineage", ""),
                               palette=meta.get("palette", []), document=document))
    layouts = []
    for index, page in enumerate(lesson["slides"]):
        layouts.append(choose_layout(page, index, layouts[-1] if layouts else None))
    payload = dict(styles=styles, layouts=layouts, pages=[p["title"] for p in lesson["slides"]],
                   sections=[p.get("section") or p["title"] for p in lesson["slides"]],
                   images={key: image for image, key in image_keys.items()})
    shell = (ASSETS / "shell.html").read_text(encoding="utf-8")
    output = Path(output).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(shell.replace("__SAMPLE_DOCUMENTS__", json.dumps(payload, ensure_ascii=False).replace("<", "\\u003c")), encoding="utf-8")
    result = dict(html=str(output), styles=len(styles), sample_slides_per_style=len(lesson["slides"]))
    if standalone:
        result["standalone"] = str(standalone)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("output", nargs="?", type=Path, default=ASSETS / "index.html")
    parser.add_argument("--sample", type=Path, help="A short course-specific lesson.json with local screenshots")
    parser.add_argument("--standalone", type=Path, help="Also write one self-contained HTML per style into this folder")
    args = parser.parse_args()
    print(json.dumps(build(args.output, args.sample, args.standalone), ensure_ascii=False))
