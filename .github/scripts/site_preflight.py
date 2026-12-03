#!/usr/bin/env python3
"""Read-only preflight for the QilyLean static-site repository.

This script never modifies site files or deployment settings. Domain-source
mismatches are warnings until the GitHub Pages source and site ownership are
confirmed; structural failures stop the check.
"""
from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
ERRORS: list[str] = []
WARNINGS: list[str] = []


def fail(message: str) -> None:
    ERRORS.append(message)
    print(f"FAIL: {message}")


def warn(message: str) -> None:
    WARNINGS.append(message)
    print(f"WARN: {message}")


def host_of(value: str) -> str:
    try:
        return (urlparse(value.strip()).hostname or "").lower()
    except ValueError:
        return ""


class CanonicalParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.canonicals: list[str] = []
        self.alternates: list[tuple[str, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() != "link":
            return
        values = {key.lower(): (value or "") for key, value in attrs}
        rels = {part.lower() for part in values.get("rel", "").split()}
        href = values.get("href", "").strip()
        if "canonical" in rels:
            self.canonicals.append(href)
        if "alternate" in rels and values.get("hreflang"):
            self.alternates.append((values["hreflang"], href))


print("QilyLean static-site preflight (read-only)")
print(f"Repository root: {ROOT}")

required = ["index.html", "404.html", "CNAME", "robots.txt", "sitemap.xml"]
for relative in required:
    if not (ROOT / relative).is_file():
        fail(f"Required file missing: {relative}")

cname_path = ROOT / "CNAME"
site_domain = ""
if cname_path.is_file():
    site_domain = cname_path.read_text(encoding="utf-8").strip().lower()
    if not re.fullmatch(r"[a-z0-9.-]+\.[a-z]{2,}", site_domain):
        fail(f"CNAME is not a single valid hostname: {site_domain!r}")
    else:
        print(f"PASS: CNAME declares {site_domain}")

index_path = ROOT / "index.html"
if index_path.is_file():
    parser = CanonicalParser()
    try:
        parser.feed(index_path.read_text(encoding="utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        fail(f"index.html could not be parsed: {exc}")
    else:
        if len(parser.canonicals) != 1:
            fail(f"Expected exactly one canonical link in index.html; found {len(parser.canonicals)}")
        else:
            canonical = parser.canonicals[0]
            canonical_host = host_of(canonical)
            print(f"PASS: index.html has one canonical URL: {canonical}")
            if site_domain and canonical_host != site_domain:
                warn(
                    "CNAME and homepage canonical disagree: "
                    f"CNAME={site_domain}, canonical host={canonical_host or '(missing)'}"
                )
        for language, href in parser.alternates:
            if not host_of(href):
                warn(f"hreflang {language!r} does not use an absolute URL: {href!r}")

robots_path = ROOT / "robots.txt"
if robots_path.is_file():
    robots_text = robots_path.read_text(encoding="utf-8")
    sitemap_urls = re.findall(r"(?im)^\s*Sitemap:\s*(\S+)\s*$", robots_text)
    if not sitemap_urls:
        warn("robots.txt does not declare a Sitemap URL")
    for sitemap_url in sitemap_urls:
        sitemap_host = host_of(sitemap_url)
        print(f"INFO: robots.txt sitemap: {sitemap_url}")
        if site_domain and sitemap_host != site_domain:
            warn(
                "CNAME and robots.txt sitemap host disagree: "
                f"CNAME={site_domain}, sitemap host={sitemap_host or '(missing)'}"
            )

sitemap_path = ROOT / "sitemap.xml"
if sitemap_path.is_file():
    try:
        document = ET.parse(sitemap_path)
        locations = [
            node.text.strip()
            for node in document.iter()
            if node.tag.rsplit("}", 1)[-1] == "loc" and node.text and node.text.strip()
        ]
    except ET.ParseError as exc:
        fail(f"sitemap.xml is not well-formed XML: {exc}")
    else:
        if not locations:
            fail("sitemap.xml contains no <loc> entries")
        else:
            hosts = sorted({host_of(location) for location in locations})
            hosts = [host for host in hosts if host]
            print(f"PASS: sitemap.xml is valid with {len(locations)} URLs")
            print(f"INFO: sitemap host(s): {', '.join(hosts) if hosts else '(none)'}")
            if site_domain and any(host != site_domain for host in hosts):
                warn(
                    "CNAME and sitemap.xml host set disagree: "
                    f"CNAME={site_domain}, sitemap hosts={hosts}"
                )

readme_path = ROOT / "README.md"
if readme_path.is_file() and site_domain:
    readme = readme_path.read_text(encoding="utf-8")
    declared_live_sites = re.findall(r"(?im)^\s*-?\s*\*\*Live site:\*\*\s*(https?://\S+)", readme)
    for declared in declared_live_sites:
        declared_host = host_of(declared)
        if declared_host and declared_host != site_domain:
            warn(
                "README live-site declaration disagrees with CNAME: "
                f"README={declared_host}, CNAME={site_domain}"
            )

if WARNINGS:
    print(f"\nCompleted with {len(WARNINGS)} warning(s) and {len(ERRORS)} error(s).")
else:
    print(f"\nCompleted with {len(ERRORS)} error(s) and no warnings.")

if ERRORS:
    sys.exit(1)
sys.exit(0)
