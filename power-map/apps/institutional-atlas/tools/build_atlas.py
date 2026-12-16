#!/usr/bin/env python3
"""Deterministic offline build. Checks by default; --write replaces new app outputs only."""
import argparse
import base64
import hashlib
import html
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import tempfile
import build_data

APP = Path(__file__).absolute().parents[1]
ASSETS = ("template.html", "style.css", "core.js", "browser.js")
OUTPUTS = ("index.html", "build-verification.json")


def require(value, message):
    if not value:
        raise ValueError(message)


def checked(path):
    path = Path(path).absolute()
    require(not any(p.is_symlink() for p in (path, *path.parents)), f"Symlink rejected: {path}")
    return path


def digest(value):
    return hashlib.sha256(value).hexdigest()


def safe_json(value):
    result = json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    for raw, escaped in (("<", "\\u003c"), (">", "\\u003e"), ("&", "\\u0026"),
                         ("\u2028", "\\u2028"), ("\u2029", "\\u2029")):
        result = result.replace(raw, escaped)
    require(json.loads(result) == value, "Payload semantic parity failed")
    return result


class Assets(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.current = None
        self.chunks = []
        self.assets = []
        self.ids = []
        self.csp = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        require(not any(k.startswith("on") or k == "style" for k in attrs), "Inline handlers/styles prohibited")
        require(not (tag in ("script", "img", "iframe") and "src" in attrs), "External assets prohibited")
        require(tag != "link", "Linked resources prohibited")
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "meta" and attrs.get("http-equiv", "").lower() == "content-security-policy":
            self.csp.append(attrs.get("content"))
        if tag in ("script", "style"):
            require(self.current is None, "Nested inline asset")
            self.current = tag
            self.chunks = []

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            require(self.current == tag, "Mismatched inline asset")
            self.assets.append((tag, "".join(self.chunks)))
            self.current = None

    def handle_data(self, value):
        if self.current:
            self.chunks.append(value)

    def handle_entityref(self, value):
        self.handle_data("&" + value + ";")

    def handle_charref(self, value):
        self.handle_data("&#" + value + ";")


def inspect(document):
    parser = Assets()
    parser.feed(document)
    parser.close()
    require(parser.current is None, "Unclosed inline asset")
    require(len(parser.ids) == len(set(parser.ids)), "Duplicate DOM IDs")
    return parser


def render(template, style, core, ui, data):
    require(sorted(re.findall(r"@@([A-Z]+)@@", template)) == sorted(("CSP", "STYLE", "CORE", "UI", "DATA")),
            "Expected each template marker exactly once")
    require(inspect(template).csp == ["@@CSP@@"], "Expected one CSP marker")
    require(not re.search(r"</style\b", style, re.I), "Unsafe style close")
    require(not re.search(r"</script\b", core + ui, re.I), "Unsafe script close")
    require(not re.search(r"\b(?:fetch|XMLHttpRequest|WebSocket|sendBeacon)\s*\(", core + ui),
            "Automatic networking prohibited")
    require(not re.search(r"\b(?:localStorage|sessionStorage|indexedDB)\b", core + ui), "Browser storage prohibited")
    payload = safe_json(data)
    substitutions = {"CSP": "@@CSP@@", "STYLE": style, "CORE": core, "UI": ui, "DATA": payload}
    draft = re.sub(r"@@([A-Z]+)@@", lambda m: substitutions[m[1]], template)
    parsed = inspect(draft)
    hashes = {
        tag: ["'sha256-" + base64.b64encode(hashlib.sha256(body.encode()).digest()).decode() + "'"
              for kind, body in parsed.assets if kind == tag]
        for tag in ("script", "style")
    }
    policy = ("default-src 'none'; script-src " + " ".join(hashes["script"])
              + "; style-src " + " ".join(hashes["style"])
              + "; connect-src 'none'; img-src 'none'; font-src 'none'; object-src 'none';"
                " base-uri 'none'; form-action 'none'")
    result = draft.replace("@@CSP@@", html.escape(policy, quote=True), 1)
    final = inspect(result)
    require(final.csp == [policy] and final.assets == parsed.assets, "CSP round-trip failed")
    require(json.loads(next(body for tag, body in final.assets if tag == "script")) == data,
            "Embedded data differs from saved model")
    return result.encode(), {"content_security_policy": policy, "inline_hashes": hashes,
                             "payload_parity": True, "payload_sha256": digest(payload.encode())}


def build(app=APP):
    checked(app)
    build_data.check()
    data_path = checked(app / "data/atlas.v0.1.0.json")
    data_bytes = data_path.read_bytes()
    data = json.loads(data_bytes)
    resources = {name: checked(app / name).read_bytes() for name in ASSETS}
    document, security = render(*(resources[name].decode() for name in ASSETS), data)
    report = {
        "application": "institutional-atlas", "version": "0.1.0", "built_on": "2026-10-20",
        "mode": "local_only_read_only_frozen_prototype", "data_sha256": digest(data_bytes),
        "input_files": data["metadata"]["input_files"],
        "asset_sha256": {name: digest(content) for name, content in resources.items()},
        "builder_sha256": digest(checked(Path(__file__)).read_bytes()),
        "index_sha256": digest(document), "security": security,
        "canonical_writes": 0, "source_changes": 0, "research_admissions": 0,
        "mcp_activation": False, "deployment": False,
    }
    return {"index.html": document, "build-verification.json": (json.dumps(report, sort_keys=True, indent=2) + "\n").encode()}


def write(outputs, app=APP):
    require(set(outputs) == set(OUTPUTS), "Unexpected output")
    checked(app)
    for name in OUTPUTS:
        target = checked(app / name)
        require(not target.exists() or target.is_file(), "Output is not a file")
    staged = []
    try:
        for name, content in outputs.items():
            fd, temporary = tempfile.mkstemp(prefix=".atlas-build-", dir=app)
            staged.append((Path(temporary), app / name))
            with os.fdopen(fd, "wb") as stream:
                stream.write(content)
                stream.flush()
                os.fsync(stream.fileno())
        for temporary, target in staged:
            checked(target)
            os.replace(temporary, target)
    finally:
        for temporary, _ in staged:
            if temporary.exists():
                temporary.unlink()


def check(outputs, app=APP):
    for name, content in outputs.items():
        target = checked(app / name)
        require(target.is_file() and target.read_bytes() == content, "Generated output drift: " + name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--write", action="store_true")
    modes.add_argument("--check", action="store_true")
    args = parser.parse_args()
    outputs = build()
    if args.write:
        write(outputs)
    check(outputs)
    print(json.dumps({"status": "passed", "mode": "write_and_check" if args.write else "check",
                      "index_sha256": digest(outputs["index.html"]), "bytes": len(outputs["index.html"])}))


if __name__ == "__main__":
    main()
