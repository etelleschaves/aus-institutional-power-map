"""Presentation-only evidence links; never translate printed pagination by guess."""
import re


def source_link(canonical_url: str, locator: str) -> str:
    base = canonical_url.split("#", 1)[0]
    if not base.lower().endswith(".pdf"):
        return canonical_url
    # A locator can contain both a printed page and the PDF viewer's page.
    # Prefer the explicit PDF page even when it appears second in the locator.
    page = re.search(r"\bPDF\s*(?:pages?|p\.?)\s*[:.]?\s*(\d+)", locator, re.IGNORECASE)
    if page is None:
        if re.search(r"\bprinted\s+(?:pages?|p\.?)", locator, re.IGNORECASE):
            return canonical_url
        page = re.search(r"\b(?:pages?|p\.?)\s*[:.]?\s*(\d+)", locator, re.IGNORECASE)
    if page is None or int(page.group(1)) < 1:
        return canonical_url
    return f"{base}#page={int(page.group(1))}"
