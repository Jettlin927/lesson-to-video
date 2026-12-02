"""Shared lesson validation without presentation-runtime dependencies."""

import json
from pathlib import Path

from slide_layouts import LAYOUTS, TEXT_LAYOUTS, VISUAL_LAYOUTS


def load_lesson(source):
    source = Path(source)
    lesson = json.loads(source.read_text(encoding="utf-8-sig"))
    slides = lesson.get("slides")
    if not isinstance(slides, list) or not slides:
        raise ValueError("lesson.slides must be a non-empty array")
    screenshots = 0
    missing_screenshots = 0
    for number, page in enumerate(slides, 1):
        for field in ("title", "narration", "reference"):
            if not isinstance(page.get(field), str) or not page[field].strip():
                raise ValueError(f"Slide {number}: {field} is required")
        points = page.get("points")
        if not isinstance(points, list) or not 1 <= len(points) <= 3:
            raise ValueError(f"Slide {number}: points must contain 1–3 items")
        if any(not isinstance(point, str) or not point.strip() for point in points):
            raise ValueError(f"Slide {number}: points must be non-empty strings")
        layout = page.get("layout")
        if layout is not None:
            if layout not in LAYOUTS:
                raise ValueError(f"Slide {number}: unsupported layout {layout!r}")
            visual = bool(page.get("screenshot") or page.get("missing_screenshot"))
            if layout in VISUAL_LAYOUTS and not visual:
                raise ValueError(f"Slide {number}: {layout} needs a screenshot or missing_screenshot")
            if layout in TEXT_LAYOUTS | {"cover"} and visual:
                raise ValueError(f"Slide {number}: choose a visual layout to retain the screenshot")
            if layout == "comparison" and len(points) != 2:
                raise ValueError(f"Slide {number}: comparison needs two points")
            if layout == "statement" and len(points) != 1:
                raise ValueError(f"Slide {number}: statement needs one point")
            if layout == "cover" and number != 1:
                raise ValueError(f"Slide {number}: cover is only supported on the first slide")
        if "labels" in page:
            labels = page["labels"]
            if not isinstance(labels, list) or len(labels) != len(points):
                raise ValueError(f"Slide {number}: labels must match the number of points")
            if any(not isinstance(label, str) or not label.strip() or len(label) > 20 for label in labels):
                raise ValueError(f"Slide {number}: labels must be non-empty strings of at most 20 characters")
        if len(page["title"]) > 32:
            raise ValueError(f"Slide {number}: shorten title to 32 characters")
        if any(len(point) > 70 for point in points):
            raise ValueError(f"Slide {number}: split long points into another slide")
        if "【来源】" in page["narration"]:
            raise ValueError(f"Slide {number}: narration contains reserved metadata marker")
        if page.get("screenshot") and page.get("missing_screenshot"):
            raise ValueError(f"Slide {number}: resolve missing_screenshot after adding screenshot")
        if page.get("missing_screenshot"):
            if not isinstance(page["missing_screenshot"], str) or not page["missing_screenshot"].strip():
                raise ValueError(f"Slide {number}: missing_screenshot must describe the needed image")
            missing_screenshots += 1
        if page.get("screenshot"):
            image = (source.parent / page["screenshot"]).resolve()
            if not image.is_file():
                raise FileNotFoundError(image)
            if not page.get("source") or not page.get("caption"):
                raise ValueError(f"Slide {number}: screenshot needs source and caption")
            if len(page["caption"]) > 90:
                raise ValueError(f"Slide {number}: shorten screenshot caption")
            screenshots += 1
    if screenshots == 0 and missing_screenshots == 0:
        raise ValueError("The deck needs a sourced screenshot or a specific missing_screenshot request")
    return lesson


def write_missing_report(lesson, output):
    """Write the same page-level screenshot list for any delivery format."""
    output = Path(output)
    missing = [f"- 第 {number} 页「{page['title']}」\n\n  {page['missing_screenshot']}"
               for number, page in enumerate(lesson["slides"], 1)
               if page.get("missing_screenshot")]
    report = output.with_name(output.stem + "-待补截图.md")
    if missing:
        report.write_text("# 待补截图\n\n" + "\n\n".join(missing) + "\n", encoding="utf-8")
    else:
        report.unlink(missing_ok=True)
    return {"missing_screenshots": len(missing), "missing_report": str(report) if missing else None}
