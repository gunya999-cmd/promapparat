#!/usr/bin/env python3
"""Read-only static release checks, no external dependencies."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import xml.etree.ElementTree as ET
import sys

ROOT = Path(__file__).resolve().parents[1]
errors = []
def target_exists(url):
    path = unquote(urlsplit(url).path).lstrip("/")
    return (ROOT/path).is_file() or (ROOT/path/"index.html").is_file()
class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.h1 = 0
        self.canonical = []
        self.links = []
        self.title = 0
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "h1": self.h1 += 1
        if tag == "title": self.title += 1
        if tag == "link" and a.get("rel") == "canonical": self.canonical.append(a.get("href"))
        for key in ("href", "src"):
            value = a.get(key, "")
            if value and value.startswith("/") and not value.startswith("//"):
                self.links.append(value)
def check(ok, message):
    if not ok: errors.append(message)
locations = [el.text for el in ET.parse(ROOT/"sitemap.xml").iter() if el.tag.endswith("}loc")]
check(len(locations) == len(set(locations)), "Duplicate sitemap URL")
for url in locations:
    path = unquote(urlsplit(url).path).lstrip("/")
    f = ROOT/path/"index.html"
    if not f.is_file():
        errors.append(f"Missing sitemap target: {url}")
        continue
    content = f.read_text(encoding="utf-8")
    p = Page()
    p.feed(content)
    check(p.h1 == 1, f"{path or '/'}: expected one static H1, found {p.h1}")
    check(p.title == 1, f"{path}: missing/duplicate title")
    check(p.canonical == [url], f"{path}: canonical {p.canonical} != {url}")
    check("\ufffd" not in content, f"{path}: Unicode replacement character")
    for link in set(p.links):
        check(target_exists(link), f"{path or '/'}: missing resource {link}")
seen = set()
count = 0
for line in (ROOT/"_redirects").read_text(encoding="utf-8").splitlines():
    if not line.strip() or line.lstrip().startswith("#"): continue
    parts = line.split()
    check(len(parts) >= 3, f"Invalid redirect: {line}")
    if len(parts) < 3: continue
    source, dest, status = parts[:3]
    count += 1
    check(source not in seen, f"Duplicate redirect: {source}")
    seen.add(source)
    if dest.startswith("/") and not any(c in dest for c in "*:"):
        check(target_exists(dest), f"Missing redirect target: {dest}")
print(f"Checked {len(locations)} sitemap pages, {count} redirects; {len(errors)} findings.")
for error in errors: print(error)
sys.exit(bool(errors))
