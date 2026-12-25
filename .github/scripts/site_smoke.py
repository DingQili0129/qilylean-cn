#!/usr/bin/env python3
"""Read-only live smoke checks for QilyLean's public dual-site endpoints."""
from __future__ import annotations

from urllib.request import Request, urlopen
from urllib.parse import urlparse
import sys
import xml.etree.ElementTree as ET

TIMEOUT_SECONDS = 25
USER_AGENT = "QilyLean-Site-Smoke/1.0 (+https://qilylean.com/)"
ERRORS: list[str] = []


def fail(label: str, message: str) -> None:
    ERRORS.append(f"{label}: {message}")
    print(f"FAIL: {label}: {message}")


def fetch(label: str, url: str) -> tuple[bytes, str] | None:
    request = Request(url, headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
    try:
        with urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            status = response.status
            final_url = response.geturl()
            body = response.read()
    except Exception as exc:  # network, TLS, timeout, and HTTP errors are all actionable
        fail(label, f"request failed: {type(exc).__name__}: {exc}")
        return None

    expected_host = (urlparse(url).hostname or "").lower()
    final_host = (urlparse(final_url).hostname or "").lower()
    if status != 200:
        fail(label, f"expected HTTP 200, received {status}")
        return None
    if final_host != expected_host:
        fail(label, f"unexpected redirect host: {url} -> {final_url}")
        return None

    print(f"PASS: {label} HTTP {status} ({len(body)} bytes)")
    return body, final_url


def check_homepage(label: str, url: str) -> None:
    result = fetch(label, url)
    if result is None:
        return
    body, _ = result
    html = body.decode("utf-8", errors="replace")
    required = [
        "QilyLean",
        'lang="zh-CN"',
        'rel="canonical"',
        "https://qilylean.cn/",
    ]
    for token in required:
        if token not in html:
            fail(label, f"required homepage marker missing: {token}")
    if all(token in html for token in required):
        print(f"PASS: {label} contains title/language/canonical markers")


check_homepage("international homepage", "https://qilylean.com/")
check_homepage("China homepage", "https://qilylean.cn/")

robots_result = fetch("international robots.txt", "https://qilylean.com/robots.txt")
if robots_result is not None:
    robots = robots_result[0].decode("utf-8", errors="replace")
    expected_sitemap = "Sitemap: https://qilylean.com/sitemap.xml"
    if expected_sitemap not in robots:
        fail("international robots.txt", f"missing sitemap declaration: {expected_sitemap}")
    else:
        print("PASS: international robots.txt points to the expected sitemap")

sitemap_result = fetch("international sitemap.xml", "https://qilylean.com/sitemap.xml")
if sitemap_result is not None:
    try:
        root = ET.fromstring(sitemap_result[0])
    except ET.ParseError as exc:
        fail("international sitemap.xml", f"invalid XML: {exc}")
    else:
        locations = [
            node.text.strip()
            for node in root.iter()
            if node.tag.rsplit("}", 1)[-1] == "loc" and node.text and node.text.strip()
        ]
        if not locations:
            fail("international sitemap.xml", "no <loc> URLs found")
        else:
            wrong_hosts = [
                url for url in locations
                if (urlparse(url).hostname or "").lower() != "qilylean.com"
            ]
            if wrong_hosts:
                fail(
                    "international sitemap.xml",
                    f"{len(wrong_hosts)} URL(s) use a non-.com host; first: {wrong_hosts[0]}",
                )
            else:
                print(
                    f"PASS: international sitemap XML is valid; "
                    f"{len(locations)} URLs use qilylean.com"
                )

if ERRORS:
    print(f"\nSMOKE TEST FAILED: {len(ERRORS)} issue(s). No site content was changed.")
    sys.exit(1)

print("\nSMOKE TEST PASSED: both homepages and international discovery files are healthy.")
sys.exit(0)
