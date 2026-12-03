"""Extract a PDF or DOCX in reading order, including embedded images and source locations."""
import argparse
import hashlib
import io
from pathlib import Path

from docx import Document
from docx.table import Table
from PIL import Image
import pymupdf


MIN_IMAGE_WIDTH = 120
MIN_IMAGE_HEIGHT = 80


def _is_usable_image(raw_bytes):
    try:
        with Image.open(io.BytesIO(raw_bytes)) as img:
            w, h = img.size
            return w >= MIN_IMAGE_WIDTH and h >= MIN_IMAGE_HEIGHT
    except Exception:
        return False


def extract(source, output):
    source = Path(source)
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    images_dir = output / "extracted-images"
    parts = []
    seen_hashes = set()
    extracted_count = 0

    if source.suffix.lower() == ".pdf":
        with pymupdf.open(source) as doc:
            for number, page in enumerate(doc, 1):
                text = page.get_text(sort=True).strip()
                if not text:
                    image = output / f"scan-{number:03}.png"
                    page.get_pixmap(matrix=pymupdf.Matrix(1.75, 1.75)).save(image)
                    text = f"【扫描页，请识读并校对 {image.name}】"
                page_images = []
                for img_index, info in enumerate(page.get_images(full=True), 1):
                    xref = info[0]
                    try:
                        base = doc.extract_image(xref)
                    except Exception:
                        continue
                    raw = base.get("image")
                    ext = base.get("ext", "png")
                    if not raw or not _is_usable_image(raw):
                        continue
                    digest = hashlib.sha256(raw).hexdigest()
                    if digest in seen_hashes:
                        continue
                    seen_hashes.add(digest)
                    images_dir.mkdir(exist_ok=True)
                    img_path = images_dir / f"pdf-p{number:03d}-img{img_index:02d}.{ext}"
                    img_path.write_bytes(raw)
                    extracted_count += 1
                    page_images.append(f"extracted-images/{img_path.name}")
                block = f"## PDF 第 {number} 页\n\n{text}"
                if page_images:
                    block += "\n\n【本页提取原图】\n" + "\n".join(f"- `{p}`" for p in page_images)
                parts.append(block)
    elif source.suffix.lower() == ".docx":
        document = Document(source)
        rels = document.part.rels
        for index, block in enumerate(document.iter_inner_content(), 1):
            block_images = []
            for blip in block._element.xpath(".//*[local-name()='blip']"):
                rid = blip.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed")
                if not rid or rid not in rels:
                    continue
                part = rels[rid].target_part
                raw = part.blob
                if not raw or not _is_usable_image(raw):
                    continue
                digest = hashlib.sha256(raw).hexdigest()
                if digest in seen_hashes:
                    continue
                seen_hashes.add(digest)
                ext = Path(str(part.partname)).suffix.lstrip(".") or "png"
                images_dir.mkdir(exist_ok=True)
                img_path = images_dir / f"docx-b{index:03d}-img{len(block_images)+1:02d}.{ext}"
                img_path.write_bytes(raw)
                extracted_count += 1
                block_images.append(f"extracted-images/{img_path.name}")
            if isinstance(block, Table):
                text = "\n".join(" | ".join(c.text.strip().replace("\n", " ") for c in r.cells) for r in block.rows)
            else:
                text = block.text
            if text.strip() or block_images:
                section = f"## Word 区块 {index}"
                if text.strip():
                    section += f"\n\n{text.strip()}"
                if block_images:
                    section += "\n\n【本区块提取原图】\n" + "\n".join(f"- `{p}`" for p in block_images)
                parts.append(section)
    else:
        raise ValueError("请使用 PDF 或 DOCX，旧版 DOC 可先另存为 DOCX。")
    target = output / "教材.md"
    target.write_text("\n\n".join(parts) + "\n", encoding="utf-8")
    print(target)
    if extracted_count:
        print(f"Extracted {extracted_count} embedded image(s) to {images_dir}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    extract(args.source, args.output)
