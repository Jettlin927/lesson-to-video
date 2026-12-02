"""Extract a PDF or DOCX in reading order, with source locations."""
import argparse
from pathlib import Path

import pymupdf
from docx import Document
from docx.table import Table


def extract(source, output):
    output.mkdir(parents=True, exist_ok=True)
    parts = []
    if source.suffix.lower() == ".pdf":
        with pymupdf.open(source) as doc:
            for number, page in enumerate(doc, 1):
                text = page.get_text(sort=True).strip()
                if not text:
                    image = output / f"scan-{number:03}.png"
                    page.get_pixmap(matrix=pymupdf.Matrix(1.75, 1.75)).save(image)
                    text = f"【扫描页，请识读并校对 {image.name}】"
                parts.append(f"## PDF 第 {number} 页\n\n{text}")
    elif source.suffix.lower() == ".docx":
        for index, block in enumerate(Document(source).iter_inner_content(), 1):
            if isinstance(block, Table):
                text = "\n".join(" | ".join(c.text for c in r.cells) for r in block.rows)
            else:
                text = block.text
            if text.strip():
                parts.append(f"## Word 区块 {index}\n\n{text.strip()}")
    else:
        raise ValueError("请使用 PDF 或 DOCX，旧版 DOC 可先另存为 DOCX。")
    target = output / "教材.md"
    target.write_text("\n\n".join(parts), encoding="utf-8")
    print(target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    extract(args.source, args.output)
