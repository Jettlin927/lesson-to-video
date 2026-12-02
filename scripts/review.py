"""Record an explicit chat approval for an exact HTML lesson and verify it."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path


def approval_path(html):
    return html.with_name(html.name + ".review.json")


def file_hash(html):
    return hashlib.sha256(html.read_bytes()).hexdigest()


def verify(html):
    html = Path(html).resolve(strict=True)
    path = approval_path(html)
    if not path.is_file():
        raise ValueError(f"HTML is awaiting explicit review approval: {html.name}")
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except (ValueError, UnicodeError):
        raise ValueError("The HTML review record is invalid; record the user's approval again") from None
    if not isinstance(record, dict) or record.get("status") != "approved":
        raise ValueError("The HTML review record does not contain an explicit approval")
    if not isinstance(record.get("confirmation"), str) or not record["confirmation"].strip():
        raise ValueError("The HTML review record does not contain an explicit approval")
    if record.get("sha256") != file_hash(html):
        raise ValueError("The HTML changed after approval; review the revised lesson and obtain a new explicit approval")
    return record


def approve(html, confirmation):
    """Call only after the user has explicitly approved this HTML in chat."""
    html = Path(html).resolve(strict=True)
    if html.suffix.lower() not in {".html", ".htm"}:
        raise ValueError("Review approval applies to an HTML lesson")
    if not confirmation.strip():
        raise ValueError("Provide the user's actual explicit approval wording")
    record = {"status": "approved", "html": html.name, "sha256": file_hash(html),
              "confirmation": confirmation.strip(), "approved_at": datetime.now(timezone.utc).isoformat()}
    approval_path(html).write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    for action in ("approve", "check"):
        command = actions.add_parser(action)
        command.add_argument("--html", type=Path, required=True)
        if action == "approve":
            command.add_argument("--confirmation", required=True,
                                 help="Exact user approval from chat; never generate this wording automatically")
    args = parser.parse_args()
    try:
        record = approve(args.html, args.confirmation) if args.action == "approve" else verify(args.html)
    except (OSError, ValueError) as error:
        parser.exit(1, str(error) + "\n")
    print(json.dumps({"review": str(approval_path(args.html.resolve())), **record}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
