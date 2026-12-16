"""Rights-only in-memory inspection; stdout text/images, no source files written."""
import base64
import hashlib
import io
import json
from pathlib import Path
import subprocess
from urllib.request import HTTPRedirectHandler, Request, build_opener
from pypdf import PdfReader
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise ValueError("Redirect refused")


def main():
    inventory = json.loads((ROOT / "scope-review.2026-10-03/source-inventory.proposed.json").read_text())
    row = next(r for r in inventory["records"] if r["id"] == "W75")
    request = Request(row["url"], headers={"User-Agent": "MAW-AUS bounded rights inspection", "Accept-Encoding": "identity"})
    with build_opener(NoRedirect()).open(request, timeout=30) as response:
        if response.status != 200 or response.url != row["url"]:
            raise ValueError("Unexpected response")
        data = response.read(8 * 1024 * 1024 + 1)
    if len(data) > 8 * 1024 * 1024 or hashlib.sha256(data).hexdigest() != "50a7bfa05aa39598316e5332717cfe8d8512e0f88eafaa9a8123b74edc15b560":
        raise ValueError("Source too large or changed from inspected baseline")
    reader = PdfReader(io.BytesIO(data))
    images = []
    for page in range(1, 6):
        png = subprocess.run(["/opt/homebrew/bin/pdftoppm", "-f", str(page), "-l", str(page), "-scale-to", "500", "-singlefile", "-png", "-"], input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True).stdout
        images.append(Image.open(io.BytesIO(png)).convert("RGB"))
    width, height = images[0].size
    sheet = Image.new("RGB", (width * 3, height * 2), "#aaaaaa")
    for i, img in enumerate(images):
        sheet.paste(img, ((i % 3) * width, (i // 3) * height))
    output = io.BytesIO()
    sheet.save(output, format="JPEG", quality=35)
    print(json.dumps({"inventory_id": "W75", "sha256": hashlib.sha256(data).hexdigest(), "byte_length": len(data), "pages": len(reader.pages), "page_texts": [p.extract_text() for p in reader.pages], "source_bytes_retained": False, "render_files_retained": False, "contact_sheet": "data:image/jpeg;base64," + base64.b64encode(output.getvalue()).decode()}))


if __name__ == "__main__":
    main()
