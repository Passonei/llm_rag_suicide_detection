"""Convert the source PDFs into markdown files for the expert knowledge base.

The sources and how to read each one are listed in knowledge_base/sources/sources.json.
Headings come from font sizes (each layout has its own); repeated page headers, page
numbers and chart labels are dropped; wrapped lines are joined into paragraphs and
bullet lists are kept.

Usage (needs PyMuPDF):
    python scripts/pdf_to_markdown.py                 # every source
    python scripts/pdf_to_markdown.py doc.pdf         # one source, by file name
    python scripts/pdf_to_markdown.py --out /tmp/md   # write somewhere else
"""

import argparse
import hashlib
import json
import re
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ROOT / "knowledge_base" / "sources"
OUTPUT = ROOT / "knowledge_base" / "expert_knowledge"
BULLET = re.compile(r"^[•●▪■»–\-]\s*")


def lines_of(page):
    """Each text line of the page: (text, font size, bounding box), in reading order."""
    flags = pymupdf.TEXTFLAGS_DICT | pymupdf.TEXT_DEHYPHENATE
    for block in page.get_text("dict", flags=flags)["blocks"]:
        for line in block.get("lines", []):
            text = " ".join("".join(s["text"] for s in line["spans"]).split())
            if text:
                size = round(max(s["size"] for s in line["spans"]), 1)
                yield text, size, line["bbox"], id(block)


def is_noise(text: str) -> bool:
    """Chart labels, table numbers and the like: too few letters to be prose."""
    letters = sum(c.isalpha() for c in text)
    return len(text) < 3 or letters / len(text) < 0.5


def check(source: dict) -> str | None:
    """Why the source can't be converted, or None. The page ranges and font sizes fit one exact
    version of each PDF: a different download (same URL, new edition) would convert wrongly."""
    path = SOURCES / source["file"]
    if not path.exists():
        return f"missing, download it from {source['url']}"
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != source["sha256"]:
        return f"not the version the settings were made for (sha256 {digest[:12]}...)"
    return None


def convert(source: dict) -> str:
    doc = pymupdf.open(SOURCES / source["file"])
    levels = {float(size): level for size, level in source["headings"].items()}
    drop_from = source.get("drop_sizes_from", 1000)
    drop_sizes = {float(size) for size in source.get("drop_sizes", [])}  # e.g. chart labels
    min_chars = source.get("min_paragraph_chars", 0)  # shorter lines without a full stop are labels
    drop = [re.compile(p) for p in source.get("drop_patterns", [])]
    # Lines in a heading size that are not headings (pull quotes, big numbers, a story's first line).
    not_headings = [re.compile(p) for p in source.get("not_headings", [])]
    first, last = source.get("pages", [1, doc.page_count])

    items = []  # ("h", level, text) or ("p", text) or ("li", text)
    last_heading = None  # (level, page, y1) of the heading line just written
    paragraph, current_block = [], None

    def flush():
        nonlocal paragraph
        if paragraph:
            text = " ".join(paragraph)
            label = len(text) < min_chars and not text.rstrip().endswith((".", ":", "?", "!"))
            if not is_noise(text) and not label:
                if items and items[-1][0] == "li" and not BULLET.match(paragraph[0]) and current_kind == "li":
                    items[-1] = ("li", items[-1][1] + " " + text)
                else:
                    items.append((current_kind, BULLET.sub("", text)))
            paragraph = []

    current_kind = "p"
    for pno in range(first - 1, last):
        for text, size, bbox, block in lines_of(doc[pno]):
            if size in levels and not any(p.search(text) for p in not_headings):
                flush()
                level = levels[size]
                close = last_heading and last_heading[:2] == (level, pno) and bbox[1] - last_heading[2] < size
                if close and items and items[-1][0] == "h":
                    items[-1] = ("h", level, items[-1][2] + " " + text)
                else:
                    items.append(("h", level, text))
                last_heading = (level, pno, bbox[3])
                continue
            # Page headers repeat a section's title in a smaller size: drop them only here.
            if size >= drop_from or size in drop_sizes or any(p.search(text) for p in drop):
                continue
            last_heading = None
            if block != current_block or BULLET.match(text):
                flush()
                current_block = block
                current_kind = "li" if BULLET.match(text) else "p"
                # A block starting in lower case continues the previous paragraph (a wrapped line
                # that the PDF stores as a block of its own).
                if text[:1].islower() and not paragraph and items and items[-1][0] in ("p", "li"):
                    current_kind, previous = items.pop()
                    paragraph = [previous]
            paragraph.append(text)
        flush()
        current_block = None

    header = ["---"] + [f"{k}: {source[k]}" for k in ("title", "publisher", "year", "url", "license")]
    header += [f"pages: {first}-{last}", "---", ""]
    body = []
    for item in items:
        if item[0] == "h":
            body += ["", "#" * item[1] + " " + item[2], ""]
        elif item[0] == "li":
            body.append("- " + item[1])
        else:
            body += ["", item[1], ""]
    text = "\n".join(header + body)
    return re.sub(r"\n{3,}", "\n\n", text).strip() + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("files", nargs="*", help="only these source files")
    parser.add_argument("--out", type=Path, default=OUTPUT)
    args = parser.parse_args()

    sources = json.loads((SOURCES / "sources.json").read_text(encoding="utf-8"))
    args.out.mkdir(parents=True, exist_ok=True)
    for source in sources:
        if args.files and source["file"] not in args.files:
            continue
        problem = check(source)
        if problem:
            print(f"{source['file']}: skipped, {problem}")
            continue
        markdown = convert(source)
        (args.out / source["output"]).write_text(markdown, encoding="utf-8")
        headings = markdown.count("\n#")
        print(f"{source['output']}: {len(markdown)} chars, {headings} headings")


if __name__ == "__main__":
    main()
