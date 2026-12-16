#!/usr/bin/env python3
"""Build/check the frozen, self-contained Decision Case Workbench offline."""

import argparse
import base64
from hashlib import sha256
import html
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import tempfile
from types import ModuleType


REPO = Path(__file__).resolve().parents[4]
APP = Path(__file__).resolve().parents[1]
CONTRACT = "power-map/11-institutional-explanations/case-format.2026-10-05"
CASE_FILES = (
    (CONTRACT + "/cases/yfys-2021.case.json", "61ad483f288d797e7f7b76981f7421c43bbdc99aa99a8951fa17c033cab862bc"),
    (CONTRACT + "/cases/ndis-therapy-2024.case.json", "adbef5ec0ac4a33bc3ab7cfee78ab67fed26ffeb9790138738b5dc9b692d0c8e"),
)
RESOURCES = ("template.html", "style.css", "core.js", "browser.js")
MARKERS = ("STYLE", "DATA", "CORE", "UI", "CSP")
OUTPUTS = ("index.html", "build-verification.json")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def no_symlinks(path):
    path = Path(path).absolute()
    require(not any(p.is_symlink() for p in (path, *path.parents)),
            "Symlink paths are not allowed: " + str(path))
    return path


def checked_path(root, relative):
    relative = Path(relative)
    require(not relative.is_absolute() and ".." not in relative.parts,
            "Expected a repository-relative path")
    root = no_symlinks(root)
    path = no_symlinks(root / relative)
    require(path.resolve().is_relative_to(root.resolve()), "Input escapes repository")
    return path


def digest(raw):
    return sha256(raw).hexdigest()


def _load_module(path, name):
    """Execute the existing local module without writing import bytecode."""
    path = no_symlinks(path)
    module = ModuleType(name)
    module.__file__ = str(path)
    exec(compile(path.read_bytes(), str(path), "exec"), module.__dict__)
    return module


def contract_modules(root=REPO):
    tools = checked_path(root, CONTRACT + "/tools")
    validator = _load_module(tools / "validate_cases.py", "workbench_case_validator")
    builder = _load_module(tools / "build_cases.py", "workbench_case_adapter")
    return validator, builder


def decode_case(raw, expected_sha, validator, root=REPO, label="case"):
    require(digest(raw) == expected_sha, "Frozen case hash mismatch: " + label)
    case = json.loads(raw)
    errors = validator.validate_case(case, root=root)
    require(not errors, "Invalid approved case " + label + ": " + "; ".join(errors))
    return case


def load_cases(root=REPO):
    validator, adapter = contract_modules(root)
    regenerated = adapter.build_all()  # Existing deterministic adapters: read-only.
    require(set(regenerated) == {Path(path).name for path, _ in CASE_FILES},
            "Approved adapter case population changed")
    cases, bindings = [], []
    for relative, expected in CASE_FILES:
        raw = checked_path(root, relative).read_bytes()
        case = decode_case(raw, expected, validator, root, relative)
        require(adapter.encoded(regenerated[Path(relative).name]) == raw,
                "Approved case differs from read-only adapter generation: " + relative)
        cases.append(case)
        bindings.append({"path": relative, "sha256": expected})
    require(len({case["case_id"] for case in cases}) == 2, "Duplicate approved case IDs")
    return {"version": "0.1.0", "cases": cases, "case_files": bindings}


def safe_json(value):
    """Preserve JSON values while preventing HTML/script termination."""
    result = json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    for character, escaped in (("<", "\\u003c"), (">", "\\u003e"), ("&", "\\u0026"),
                               ("\u2028", "\\u2028"), ("\u2029", "\\u2029")):
        result = result.replace(character, escaped)
    require(json.loads(result) == value, "Embedded JSON semantic parity failed")
    return result


class InlineAssets(HTMLParser):
    """Collect the exact inline bodies the browser subjects to CSP hashing."""

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.current = None
        self.body = []
        self.assets = []
        self.csp = []

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        require(not any(key.startswith("on") or key == "style" for key in attrs),
                "Template must not use inline event handlers or style attributes")
        if tag == "script":
            require("src" not in attrs, "External script references are forbidden")
        if tag == "link":
            require("stylesheet" not in (attrs.get("rel") or "").lower().split(),
                    "External stylesheet references are forbidden")
        if tag in {"script", "style"}:
            require(self.current is None, "Nested inline asset tag")
            self.current, self.body = tag, []
        if tag == "meta" and (attrs.get("http-equiv") or "").lower() == "content-security-policy":
            self.csp.append(attrs.get("content"))

    def handle_endtag(self, tag):
        if tag in {"script", "style"}:
            require(self.current == tag, "Mismatched inline asset end tag")
            self.assets.append({"tag": tag, "body": "".join(self.body)})
            self.current, self.body = None, []

    def handle_data(self, data):
        if self.current:
            self.body.append(data)

    def handle_entityref(self, name):
        self.handle_data("&" + name + ";")

    def handle_charref(self, name):
        self.handle_data("&#" + name + ";")


def inspect_inline(document):
    parser = InlineAssets()
    parser.feed(document)
    parser.close()
    require(parser.current is None, "Unclosed inline asset")
    return parser


def csp_hash(body):
    encoded = base64.b64encode(sha256(body.encode("utf-8")).digest()).decode("ascii")
    return "sha256-" + encoded


def render(template, style, core, ui, envelope):
    found = re.findall(r"\{\{([A-Z_]+)\}\}", template)
    require(sorted(found) == sorted(MARKERS), "Template must contain each approved marker exactly once")
    template_check = inspect_inline(template)
    require(template_check.csp == ["{{CSP}}"], "CSP marker must be the content of exactly one CSP meta tag")
    require(not re.search(r"</style\b", style, re.I), "Style contains an unsafe closing tag")
    require(not re.search(r"</script\b", core + ui, re.I), "JavaScript contains an unsafe closing tag")
    payload = safe_json(envelope)
    replacements = {"STYLE": style, "CORE": core, "UI": ui, "DATA": payload, "CSP": "{{CSP}}"}
    draft = re.sub(r"\{\{([A-Z_]+)\}\}", lambda m: replacements[m[1]], template)
    parsed = inspect_inline(draft)
    script_hashes = [csp_hash(asset["body"]) for asset in parsed.assets if asset["tag"] == "script"]
    style_hashes = [csp_hash(asset["body"]) for asset in parsed.assets if asset["tag"] == "style"]
    require(len(script_hashes) >= 2 and style_hashes, "Template requires inline application scripts and style")
    script_policy = " ".join("'" + value + "'" for value in dict.fromkeys(script_hashes))
    style_policy = " ".join("'" + value + "'" for value in dict.fromkeys(style_hashes))
    csp = ("default-src 'none'; script-src " + script_policy + "; style-src " + style_policy
           + "; img-src data:; connect-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'")
    document = draft.replace("{{CSP}}", html.escape(csp, quote=True), 1)
    final = inspect_inline(document)
    require(final.csp == [csp], "CSP attribute did not round-trip")
    require(final.assets == parsed.assets, "CSP injection changed inline bodies")
    require(payload in document, "Embedded payload is missing")
    return document.encode("utf-8"), {
        "embedded_json_sha256": digest(payload.encode("utf-8")),
        "literal_payload_parity": json.loads(payload) == envelope,
        "script_hashes": script_hashes, "style_hashes": style_hashes,
        "content_security_policy": csp,
    }


def build(app=APP, root=REPO):
    app = no_symlinks(app)
    envelope = load_cases(root)
    raw_assets = {name: no_symlinks(app / name).read_bytes() for name in RESOURCES}
    assets = {name: raw.decode("utf-8") for name, raw in raw_assets.items()}
    document, security = render(assets["template.html"], assets["style.css"], assets["core.js"],
                                assets["browser.js"], envelope)
    original_inputs = {row["path"]: row["sha256"] for case in envelope["cases"] for row in case["inputs"]}
    contract_paths = [CONTRACT + suffix for suffix in ("/schema.json", "/tools/validate_cases.py", "/tools/build_cases.py")]
    report = {
        "version": "0.1.0", "application": "decision-case-workbench",
        "mode": "offline_read_only_frozen_cases", "case_files": envelope["case_files"],
        "case_ids": [case["case_id"] for case in envelope["cases"]],
        "input_hashes": original_inputs,
        "case_contract_hashes": {path: digest(checked_path(root, path).read_bytes()) for path in contract_paths},
        "asset_hashes": {name: digest(raw) for name, raw in raw_assets.items()},
        "builder_sha256": digest(Path(__file__).read_bytes()),
        "index_sha256": digest(document), "security": security,
        "canonical_writes": 0, "staging_writes": 0, "source_changes": 0,
        "mcp_activation": False, "network_access": False,
        "prior_adapter_parity": True,
    }
    report_bytes = (json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
    return {"index.html": document, "build-verification.json": report_bytes}


def write_outputs(outputs, app=APP):
    """Stage both files before replacing either; every individual replacement is atomic."""
    require(set(outputs) == set(OUTPUTS), "Unexpected output target")
    app = no_symlinks(app)
    for name in OUTPUTS:
        target = no_symlinks(app / name)
        require(not target.exists() or target.is_file(), "Output is not a regular file: " + name)
    staged = []
    try:
        for name in OUTPUTS:
            descriptor, temporary = tempfile.mkstemp(prefix=".workbench-", suffix=".tmp", dir=app)
            temporary = Path(temporary)
            staged.append((temporary, app / name))
            with os.fdopen(descriptor, "wb") as handle:
                handle.write(outputs[name])
                handle.flush()
                os.fsync(handle.fileno())
        for temporary, target in staged:
            no_symlinks(app)
            no_symlinks(target)
            os.replace(temporary, target)
    finally:
        for temporary, _ in staged:
            if temporary.exists():
                temporary.unlink()


def check_outputs(outputs, app=APP):
    app = no_symlinks(app)
    for name in OUTPUTS:
        target = no_symlinks(app / name)
        require(target.is_file() and target.read_bytes() == outputs[name], "Generated output drift: " + name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true", help="Read-only verification (default)")
    args = parser.parse_args()
    outputs = build()
    if args.write:
        write_outputs(outputs)
    else:
        check_outputs(outputs)
    print("PASS: 2 unchanged local cases; " + ("2 generated outputs written" if args.write else "outputs match; no files written"))


if __name__ == "__main__":
    main()
