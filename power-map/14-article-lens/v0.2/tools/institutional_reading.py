"""Read-only presentation projections; never rewrite reviewed research packets.

Hash-pinned studies supply the authored prose. A deliberately small Markdown
subset becomes text/link nodes, not executable HTML. Unconfigured future cases
get an explicitly labelled reading assembled from their exact saved claims.
"""
import hashlib
import json
from pathlib import Path
import re

STUDY = "power-map/14-article-lens/reports/grattan-gas-institutional-study.2026-10-20.md"
STUDY_SHA256 = "67cdbfc191df4c5013e9857ad2034cee403e4b868309a9aefc83a6d046e90c05"
SECTIONS = [
    ("central-finding", "### The central finding", "## 1. What Grattan is arguing—and what remains contested",
     ["c-purpose", "c-mechanism", "c-jurisdictions", "c-household", "c-peak", "c-malabar", "c-codesign", "c-esvsafety"]),
    ("argument-and-contestation", "## 1. What Grattan is arguing—and what remains contested", "## 2. The seven workstreams, translated into institutions",
     ["c-purpose", "c-counterposition", "c-forecast"]),
    ("seven-workstreams", "## 2. The seven workstreams, translated into institutions", "## 3. What the unnamed-actor investigation added",
     ["c-household", "c-rentalmade", "c-rentalguidance", "c-gems", "c-safeguardlaw", "c-baseline", "c-hptilaw", "c-fmialaw", "c-finance", "c-certificates", "c-malabar", "c-esvsafety", "c-eradec", "c-jecwork", "c-networkrules", "c-peak", "c-esemstage", "c-codesign", "c-jurisdictions", "c-laterisp", "c-aemopowers", "c-nonprogress", "c-solrlimit", "c-nzeafunction", "c-cleanup", "c-noptafuture"]),
]
TOKEN = re.compile(r"\[([^\]\n]+)\]\(([^)\n]+)\)|\*\*([^*\n]+)\*\*|\*([^*\n]+)\*")
AUTHORED_MANIFEST = "power-map/14-article-lens/v0.2/readings/manifest.json"
AUTHORED_CASES = {"bbc-openai-2026-09-24", "regis-underground-2024-05-07"}


def inlines(text, root, legacy):
    """Preserve visible text and deliberate HTTPS/repository citation links."""
    result, end = [], 0
    for match in TOKEN.finditer(text):
        if match.start() > end:
            result.append({"type": "text", "text": text[end:match.start()]})
        label, href, strong, emphasis = match.groups()
        if href is not None:
            href = href.strip("<>")
            if href.startswith("https://"):
                legacy.safe_url(href)
                kind = "remote"
            else:
                path = Path(href)
                if path.is_absolute():
                    try:
                        href = str(path.relative_to(root))
                    except ValueError as exc:
                        raise ValueError("Narrative link outside repository") from exc
                target = legacy.safe_path(root, href)
                if not target.is_file():
                    raise ValueError("Narrative local citation missing: " + href)
                kind = "local"
            result.append({"type": "link", "text": label, "href": href, "link_kind": kind})
        else:
            result.append({"type": "strong" if strong is not None else "emphasis", "text": strong or emphasis})
        end = match.end()
    if end < len(text):
        result.append({"type": "text", "text": text[end:]})
    return result


def blocks(markdown, root, legacy):
    result = []
    for raw in re.split(r"\n\s*\n", markdown.strip()):
        if raw.startswith("### "):
            if "\n" in raw:
                raise ValueError("Unexpected multiline narrative heading")
            result.append({"type": "heading", "level": 3, "inlines": inlines(raw[4:], root, legacy)})
        elif raw.startswith("- "):
            lines = raw.splitlines()
            if not all(line.startswith("- ") for line in lines):
                raise ValueError("Unsupported narrative list shape")
            result.append({"type": "list", "items": [inlines(line[2:], root, legacy) for line in lines]})
        else:
            if raw.startswith(("#", "|", "```", "~~~")):
                raise ValueError("Unsupported narrative block; do not silently omit it")
            result.append({"type": "paragraph", "inlines": inlines(raw.replace("\n", " "), root, legacy)})
    return result


def section_text(text, start, stop):
    lines = text.splitlines()
    if lines.count(start) != 1 or lines.count(stop) != 1:
        raise ValueError("Narrative section boundary missing or duplicated")
    first, last = lines.index(start), lines.index(stop)
    if first >= last:
        raise ValueError("Narrative section order changed")
    return "\n".join(lines[first + 1:last]).strip()


def authored_project(case, root, legacy):
    """Fail closed on changed or incompletely mapped studies, not on old packets."""
    manifest = json.loads(legacy.safe_path(root, AUTHORED_MANIFEST).read_text())
    if manifest.get("version") != "1" or set(manifest.get("cases", {})) != AUTHORED_CASES:
        raise ValueError("Authored reading manifest must identify both configured cases")
    spec = manifest["cases"][case["packet_id"]]
    if set(spec) != {"path", "sha256", "title", "note", "sections"}:
        raise ValueError("Unexpected authored reading configuration fields")
    if not all(isinstance(spec[key], str) and spec[key].strip() for key in ("path", "sha256", "title", "note")):
        raise ValueError("Authored reading metadata must be nonempty text")
    raw = legacy.safe_path(root, spec["path"]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != spec["sha256"]:
        raise ValueError("Authored institutional study hash changed")
    text = raw.decode("utf-8")
    configured = spec["sections"]
    if not isinstance(configured, list) or not configured:
        raise ValueError("Authored reading sections missing")
    ids, claim_ids = set(), {c["id"] for c in case["claims"]}
    for item in configured:
        if not isinstance(item, dict) or set(item) != {"id", "heading", "claim_ids"}:
            raise ValueError("Unexpected authored section configuration fields")
        if not isinstance(item["heading"], str) or not item["heading"].strip() or "\n" in item["heading"]:
            raise ValueError("Authored section heading must be one line of text")
        if not isinstance(item["id"], str) or not re.fullmatch(r"[a-z][a-z0-9-]*", item["id"]) or item["id"] in ids:
            raise ValueError("Authored section IDs must be safe and unique")
        ids.add(item["id"])
        related = item["claim_ids"]
        if not isinstance(related, list) or not all(isinstance(cid, str) for cid in related) or len(set(related)) != len(related) or not set(related) <= claim_ids:
            raise ValueError("Authored related-claim reference invalid")
    headings = [item["heading"] for item in configured]
    if len(set(headings)) != len(headings) or re.findall(r"^## (.+)$", text, re.M) != headings:
        raise ValueError("Authored study sections missing, duplicated, reordered or omitted")
    sections = []
    for index, item in enumerate(configured):
        start = "## " + item["heading"]
        if index + 1 < len(configured):
            body = section_text(text, start, "## " + configured[index + 1]["heading"])
        else:
            body = text.split(start + "\n", 1)[1].strip()
        if not body:
            raise ValueError("Authored reading section is empty")
        sections.append({"id": item["id"], "title": item["heading"],
                         "claim_ids": list(item["claim_ids"]), "blocks": blocks(body, root, legacy)})
    return {"title": spec["title"], "kind": "authored_study",
            "source": {"path": spec["path"], "sha256": spec["sha256"]},
            "note": spec["note"], "sections": sections}


def project(packet, root, legacy):
    case = packet["case"]
    claim_ids = {c["id"] for c in case["claims"]}
    if case["packet_id"] in AUTHORED_CASES:
        return authored_project(case, root, legacy)
    if case["packet_id"] != "grattan-gas-2026-05-31":
        # An exact-claim reading is not represented as a separately researched essay.
        sections = []
        claims = {c["id"]: c for c in case["claims"]}
        for number, group in enumerate(case["report"], 1):
            body = []
            for cid in group["claim_ids"]:
                c = claims[cid]
                body.append({"type": "paragraph", "inlines": [{"type": "text", "text": c["text"]}]})
                body.append({"type": "paragraph", "inlines": [
                    {"type": "emphasis", "text": "Qualification: " + " ".join(c["limits"])}]})
            sections.append({"id": "reading-" + str(number), "title": group["heading"], "claim_ids": group["claim_ids"], "blocks": body})
        return {"title": "An institutional reading of the case", "kind": "claim_reading", "source": None,
                "note": "A reading assembled from the exact saved case claims and their qualifications, not a separately authored study or fresh source review. Open related claims for attribution, dates and evidence. All sections are shown, including later enrichment.",
                "sections": sections}
    path = legacy.safe_path(root, STUDY)
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != STUDY_SHA256:
        raise ValueError("Preserved institutional study hash changed")
    text = raw.decode("utf-8")
    sections = []
    for id, start, stop, related in SECTIONS:
        if not set(related).issubset(claim_ids):
            raise ValueError("Narrative related-claim reference is missing")
        body = section_text(text, start, stop)
        if id == "seven-workstreams" and re.findall(r"^### (2\.[1-7]) ", body, re.M) != ["2." + str(i) for i in range(1, 8)]:
            raise ValueError("The seven narrative workstreams must all be present in order")
        sections.append({"id": id, "title": start.lstrip("# "), "claim_ids": related, "blocks": blocks(body, root, legacy)})
    return {"title": "Who can manage the decline of gas?", "kind": "preserved_study",
            "source": {"path": STUDY, "sha256": STUDY_SHA256},
            "note": "The central finding and sections 1–2 of the preserved institutional study, written 20 October 2026. Prose, qualifications and citations are retained. This reading includes labelled later enrichment; claim filters do not hide narrative passages. Related claims aid navigation, not sentence-level verification or a new approval of the study.",
            "sections": sections}
