"""Check temporary print QA PDFs and assemble their pre-rendered page contact sheets.

Usage: bundled-python tests/check_print.py /absolute/QA/directory
Run print_review.cjs then pdftoppm -scale-to 800 -png PDF KEY-page first.
This checks application output, not original research sources or human approval.
"""
import json
from pathlib import Path
import re
import sys
import unicodedata

from PIL import Image, ImageDraw
import pdfplumber
from pypdf import PdfReader


def tidy(value):
    value = unicodedata.normalize("NFKC", value)
    # Join a printed line break after an existing hyphen without dropping it.
    value = re.sub(r"(?<=-)\s*\n\s*(?=\w)", "", value)
    return re.sub(r"\s+", " ", value).strip()


def main():
    directory = Path(sys.argv[1])
    assert directory.is_absolute() and directory.is_dir() and not directory.is_symlink()
    repository = Path(__file__).resolve().parents[4]
    results = []
    for key in ("yfys-2021", "ndis-therapy-2024"):
        pdf = directory / (key + ".pdf")
        case = json.loads((repository / "power-map/11-institutional-explanations/case-format.2026-10-05/cases" / (key + ".case.json")).read_text())
        pages = PdfReader(pdf).pages
        text = tidy(" ".join(page.extract_text() for page in pages))
        passages = [q["answer"] for q in case["questions"]]
        passages += [r["statement"] for r in case["records"]]
        passages += [limit for r in case["records"] for limit in r["limits"]]
        passages += [g[field] for g in case["gaps"] for field in ("description", "boundary")]
        passages += [s["title"] for s in case["sources"]]
        passages += [a["label"] for a in case["actors"]]
        missing = [value for value in passages if tidy(value) not in text]
        assert not missing, missing
        outside, nonblack = [], []
        with pdfplumber.open(pdf) as doc:
            for number, page in enumerate(doc.pages, 1):
                assert len(page.chars) > 100, (key, number, "near-empty page")
                for char in page.chars:
                    if char["x0"] < -1 or char["x1"] > page.width + 1 or char["top"] < -1 or char["bottom"] > page.height + 1:
                        outside.append((number, char["text"]))
                    color = char.get("non_stroking_color")
                    if color not in (None, 0, (0,), (0, 0, 0), [0, 0, 0]):
                        nonblack.append((number, char["text"], color))
        assert not outside, outside[:10]
        assert not nonblack, nonblack[:10]
        renders = sorted(directory.glob(key + "-page-*.png"))
        assert len(renders) == len(pages), (len(renders), len(pages))
        sheets = []
        for start in range(0, len(renders), 6):
            sheet = Image.new("RGB", (1200, 1710), "#dddddd")
            draw = ImageDraw.Draw(sheet)
            for offset, page_path in enumerate(renders[start:start + 6]):
                with Image.open(page_path) as original:
                    page_image = original.copy()
                page_image.thumbnail((590, 540))
                x, y = (offset % 2) * 600, (offset // 2) * 570
                draw.text((x + 10, y + 6), f"{key} page {start + offset + 1}", fill="black")
                sheet.paste(page_image, (x + 10, y + 24))
            output = directory / f"{key}-contact-{start // 6 + 1}.png"
            assert not output.exists(), "Do not overwrite prior QA"
            sheet.save(output)
            sheets.append(output.name)
        results.append({"case": key, "pages": len(pages), "passages_checked": len(passages), "missing_passages": missing,
                        "out_of_page_characters": len(outside), "nonblack_characters": len(nonblack), "contact_sheets": sheets})
    result = {"status": "pass", "human_signoff": False, "visual_inspection_required_separately": True, "cases": results}
    output = directory / "print-content-check.json"
    assert not output.exists(), "Do not overwrite prior QA"
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
