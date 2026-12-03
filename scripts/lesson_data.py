"""Shared lesson validation without presentation-runtime dependencies."""

import json
from pathlib import Path

from slide_layouts import LAYOUTS, TEXT_LAYOUTS, VISUAL_LAYOUTS


def _validate_table(number, table):
    if not isinstance(table, dict):
        raise ValueError(f"Slide {number}: table must be an object with headers and rows")
    headers = table.get("headers")
    rows = table.get("rows")
    if not isinstance(headers, list) or not 2 <= len(headers) <= 5:
        raise ValueError(f"Slide {number}: table.headers must contain 2–5 columns")
    if any(not isinstance(h, str) or not h.strip() for h in headers):
        raise ValueError(f"Slide {number}: table.headers must be non-empty strings")
    if not isinstance(rows, list) or not 1 <= len(rows) <= 6:
        raise ValueError(f"Slide {number}: table.rows must contain 1–6 rows")
    for r_idx, row in enumerate(rows, 1):
        if not isinstance(row, list) or len(row) != len(headers):
            raise ValueError(f"Slide {number}: table row {r_idx} must match header column count")
        if any(not isinstance(cell, str) or not cell.strip() for cell in row):
            raise ValueError(f"Slide {number}: table row {r_idx} cells must be non-empty strings")


def _validate_code(number, code):
    if isinstance(code, str):
        if not code.strip():
            raise ValueError(f"Slide {number}: code must be non-empty")
        return
    if not isinstance(code, dict) or not isinstance(code.get("content"), str) or not code["content"].strip():
        raise ValueError(f"Slide {number}: code must be a non-empty string or object with content")
    if "title" in code and (not isinstance(code["title"], str) or len(code["title"]) > 40):
        raise ValueError(f"Slide {number}: code.title must be a string of at most 40 characters")


def _validate_metrics(number, metrics):
    if not isinstance(metrics, list) or not 2 <= len(metrics) <= 4:
        raise ValueError(f"Slide {number}: metrics must contain 2–4 stat objects")
    for idx, item in enumerate(metrics, 1):
        if not isinstance(item, dict):
            raise ValueError(f"Slide {number}: metrics[{idx}] must be an object")
        for key in ("value", "label"):
            if not isinstance(item.get(key), str) or not item[key].strip():
                raise ValueError(f"Slide {number}: metrics[{idx}].{key} is required")
        if "detail" in item and item["detail"] is not None and not isinstance(item["detail"], str):
            raise ValueError(f"Slide {number}: metrics[{idx}].detail must be a string")


def strip_missing_screenshots(lesson):
    """Downgrade missing_screenshot placeholders to clean text slides when user skips them."""
    updated = json.loads(json.dumps(lesson))
    for page in updated.get("slides", []):
        if page.get("missing_screenshot"):
            page.pop("missing_screenshot", None)
            if page.get("layout") in VISUAL_LAYOUTS:
                page.pop("layout", None)
    return updated


def load_lesson(source, skip_missing=False):
    source = Path(source)
    lesson = json.loads(source.read_text(encoding="utf-8-sig"))
    if skip_missing:
        lesson = strip_missing_screenshots(lesson)
    slides = lesson.get("slides")
    if not isinstance(slides, list) or not slides:
        raise ValueError("lesson.slides must be a non-empty array")
    screenshots = 0
    missing_screenshots = 0
    for number, page in enumerate(slides, 1):
        for field in ("title", "narration", "reference"):
            if not isinstance(page.get(field), str) or not page[field].strip():
                raise ValueError(f"Slide {number}: {field} is required")
        layout = page.get("layout")
        points = page.get("points")
        structured_layout = layout in {"section", "table", "formula", "metrics"} or (
            layout is None and (page.get("table") or page.get("code") or page.get("metrics"))
        )
        if structured_layout and points is None:
            points = []
            page["points"] = points
        max_points = 4 if layout in {"steps", "checklist", "process"} else 3
        min_points = 0 if structured_layout else 1
        if not isinstance(points, list) or not min_points <= len(points) <= max_points:
            raise ValueError(f"Slide {number}: points must contain {min_points}–{max_points} items")
        if any(not isinstance(point, str) or not point.strip() for point in points):
            raise ValueError(f"Slide {number}: points must be non-empty strings")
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
            if layout in {"statement", "quote"} and len(points) != 1:
                raise ValueError(f"Slide {number}: {layout} needs one point")
            if layout == "cover" and number != 1:
                raise ValueError(f"Slide {number}: cover is only supported on the first slide")
            if layout == "table" and not page.get("table"):
                raise ValueError(f"Slide {number}: table layout requires a table field")
            if layout == "formula" and not page.get("code"):
                raise ValueError(f"Slide {number}: formula layout requires a code field")
            if layout == "metrics" and not page.get("metrics"):
                raise ValueError(f"Slide {number}: metrics layout requires a metrics field")
        if page.get("table") is not None:
            _validate_table(number, page["table"])
        if page.get("code") is not None:
            _validate_code(number, page["code"])
        if page.get("metrics") is not None:
            _validate_metrics(number, page["metrics"])
        if "callout" in page and page["callout"] is not None:
            if not isinstance(page["callout"], str) or not page["callout"].strip() or len(page["callout"]) > 80:
                raise ValueError(f"Slide {number}: callout must be a non-empty string of at most 80 characters")
        if "section_number" in page and page["section_number"] is not None:
            if not isinstance(page["section_number"], str) or len(page["section_number"]) > 24:
                raise ValueError(f"Slide {number}: section_number must be a string of at most 24 characters")
        if "labels" in page:
            labels = page["labels"]
            if not isinstance(labels, list) or len(labels) != len(points):
                raise ValueError(f"Slide {number}: labels must match the number of points")
            if any(not isinstance(label, str) or not label.strip() or len(label) > 20 for label in labels):
                raise ValueError(f"Slide {number}: labels must be non-empty strings of at most 20 characters")
        if len(page["title"]) > 36:
            raise ValueError(f"Slide {number}: shorten title to 36 characters")
        if any(len(point) > 75 for point in points):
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
    if screenshots == 0 and missing_screenshots == 0 and not skip_missing:
        raise ValueError("The deck needs a sourced screenshot or a specific missing_screenshot request")
    return lesson


def write_missing_report(lesson, output):
    """Write the same page-level screenshot list for any delivery format."""
    output = Path(output)
    missing = [
        f"- 第 {number} 页「{page['title']}」\n\n  {page['missing_screenshot']}"
        for number, page in enumerate(lesson["slides"], 1)
        if page.get("missing_screenshot")
    ]
    report = output.with_name(output.stem + "-待补截图.md")
    if missing:
        report.write_text("# 待补截图\n\n" + "\n\n".join(missing) + "\n", encoding="utf-8")
    else:
        report.unlink(missing_ok=True)
    return {"missing_screenshots": len(missing), "missing_report": str(report) if missing else None}
