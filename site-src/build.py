#!/usr/bin/env python3
"""Build index.html from content.yaml + templates/index.html.j2.

    python3 site-src/build.py           # write index.html
    python3 site-src/build.py --check   # exit 1 if index.html is out of date (used in CI)

The words live in content.yaml, the layout in the Jinja2 template, the styles in
style.css. This script joins them into one plain HTML file that GitHub Pages serves.
"""
from __future__ import annotations

import argparse
import difflib
import re
import sys
from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined
from markupsafe import Markup, escape

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
OUTPUT = ROOT / "index.html"
TESTS = ROOT / "tests"

REQUIRED = ("site", "person", "contact", "nav", "stats", "highlights", "code",
            "experience", "skills", "certifications", "education", "beyond", "footer")


def rich(text: str) -> Markup:
    """Escape text, then turn **bold** into <b>bold</b>. The only formatting allowed."""
    safe = str(escape(" ".join(str(text).split())))
    return Markup(re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", safe))


def digits(text: str) -> str:
    return re.sub(r"\D", "", str(text))


def count_robot_tests(folder: Path) -> int:
    """Number of test cases in all .robot files (what CI runs), so the site never states a stale count."""
    return sum(_count_in_file(f) for f in sorted(folder.rglob("*.robot")))


def _count_in_file(path: Path) -> int:
    count, in_tests = 0, False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("***"):
            in_tests = "test case" in line.lower()
        elif in_tests and line.strip() and not line[0].isspace() and not line.startswith("#"):
            count += 1
    return count


def load_content() -> dict:
    data = yaml.safe_load((SRC / "content.yaml").read_text(encoding="utf-8"))
    missing = [key for key in REQUIRED if key not in data]
    if missing:
        sys.exit(f"content.yaml is missing: {', '.join(missing)}")
    empty = list(_empty_values(data))
    if empty:
        sys.exit("content.yaml has empty values (often an unquoted comma inside { }): " + ", ".join(empty))
    return data


def _empty_values(node, path="content"):
    """Yield the path of every null/empty value, so a YAML slip can't silently blank part of the page."""
    if isinstance(node, dict):
        for key, value in node.items():
            yield from _empty_values(value, f"{path}.{key}")
    elif isinstance(node, list):
        for i, value in enumerate(node):
            yield from _empty_values(value, f"{path}[{i}]")
    elif node is None or (isinstance(node, str) and not node.strip()):
        yield path


def render() -> str:
    env = Environment(
        loader=FileSystemLoader(SRC / "templates"),
        autoescape=True,          # plain text in YAML can never break the HTML
        undefined=StrictUndefined,  # a typo in a field name fails the build instead of printing nothing
        keep_trailing_newline=True,
    )
    env.filters["rich"] = rich
    env.filters["digits"] = digits
    css = (SRC / "templates" / "style.css").read_text(encoding="utf-8").rstrip("\n")
    html = env.get_template("index.html.j2").render(
        **load_content(),
        css=Markup(css),
        test_count=count_robot_tests(TESTS),
        year=2026,  # the page script replaces this with the visitor's current year
    )
    return html


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true",
                        help="don't write; fail if index.html differs from what the source would build")
    args = parser.parse_args()

    html = render()
    if args.check:
        current = OUTPUT.read_text(encoding="utf-8") if OUTPUT.exists() else ""
        if current == html:
            print("index.html is up to date with site-src/")
            return 0
        diff = difflib.unified_diff(current.splitlines(), html.splitlines(),
                                    "index.html (committed)", "index.html (built)", lineterm="", n=1)
        print("index.html is out of date. Run: python3 site-src/build.py\n")
        print("\n".join(list(diff)[:60]))
        return 1

    OUTPUT.write_text(html, encoding="utf-8")
    print(f"Wrote {OUTPUT.relative_to(ROOT)} ({len(html):,} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
