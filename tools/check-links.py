#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Checks the internal links, anchors and images of the Markdown files, and that every page is in the index.

    python3 tools/check-links.py            from any folder. Exit code 1 if something is wrong
"""
import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
SKIP = {"book", ".git", "node_modules", "legacy"}
LINK = re.compile(r"!?\[(?:[^\[\]]|\[[^\]]*\])*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
HTML = re.compile(r"<(?:a|img)\b[^>]*?\b(?:href|src)=\"([^\"]+)\"")
INCLUDE = re.compile(r"\{\{#(?:include|rustdoc_include)\s+([^}:\s]+)")


def prose(text):
    """Without code: there, brackets are not links."""
    text = re.sub(r"^(```+|~~~+).*?^\1[^\n]*$", lambda m: "\n" * m[0].count("\n"), text, flags=re.S | re.M)
    return re.sub(r"(`+)(?:(?!\1).)+?\1", "", text)


def anchors(path):
    found, seen = set(), {}
    text = re.sub(r"^(```+|~~~+).*?^\1[^\n]*$", "", path.read_text(encoding="utf-8"), flags=re.S | re.M)
    for title in re.findall(r"^#{1,6}\s+(.+?)\s*#*$", text, flags=re.M):
        title = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", title)
        base = re.sub(r"\s", "-", re.sub(r"[^\w\s-]", "", title.lower()).strip())
        n = seen.get(base, 0)
        seen[base] = n + 1
        found.add("%s-%d" % (base, n) if n else base)
    return found | set(re.findall(r"\bid=\"([^\"]+)\"", text))


def main():
    files = [p for p in ROOT.rglob("*.md") if not SKIP & set(p.relative_to(ROOT).parts[:-1])]
    errors, checked, used = [], 0, set()
    for f in files:
        raw = f.read_text(encoding="utf-8")
        text = prose(raw)
        targets = LINK.findall(text) + HTML.findall(text)
        for t in INCLUDE.findall(raw):
            targets.append(t)
        for t in targets:
            if re.match(r"[a-z][a-z0-9+.-]*:|//", t, re.I):
                continue                                    # other sites are not visited
            checked += 1
            name, _, anchor = unquote(t).partition("#")
            to = (f.parent / name).resolve() if name else f
            if ROOT not in to.parents and to != ROOT:
                errors.append("%s: %s leaves the repository" % (f.relative_to(ROOT), t))
            elif not to.exists() and "legacy" not in to.relative_to(ROOT).parts:
                errors.append("%s: %s does not exist" % (f.relative_to(ROOT), t))
            elif anchor and to.suffix == ".md" and to.exists() and anchor not in anchors(to):
                errors.append("%s: %s has no such section" % (f.relative_to(ROOT), t))
            used.add(to)
    src = ROOT / "src"
    index = {(src / t).resolve() for t in LINK.findall((src / "SUMMARY.md").read_text(encoding="utf-8"))}
    for p in sorted(src.rglob("*.md")):
        if p.name != "SUMMARY.md" and p.resolve() not in index:
            errors.append("%s is not in SUMMARY.md" % p.relative_to(ROOT))
    css = (ROOT / "theme" / "aris.css").read_text(encoding="utf-8")
    for p in sorted((src / "images").iterdir()):
        if p.resolve() not in used and p.name not in css:
            errors.append("%s is not used" % p.relative_to(ROOT))
    for e in errors:
        print(e)
    print("%d files, %d internal links, %d errors" % (len(files), checked, len(errors)))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
