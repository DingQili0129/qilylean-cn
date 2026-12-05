#!/usr/bin/env python3
"""Read-only preflight for QilyLean's dual-site GitHub Pages source.

The repository root is published on qilylean.com. The Chinese-language root
homepage intentionally declares qilylean.cn as its canonical URL, while the
English/global knowledge entry belongs to qilylean.com. This distinction is
an explicit site policy, not a domain mismatch.
"""
from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse
import json
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
PAGES_DOMAIN = "qilylean.com"
CN_CANONICAL = "https://qilylean.cn/"
GLOBAL_KNOWLEDGE = "https://qilylean.com/global-knowledge/"
EXPECTED_SITEMAP = f"https://{PAGES_DOMAIN}/sitemap.xml"

ERRORS: list[str] = []


def fail(message: str) -> None:
    ERRORS.append(message)
    print(f"FAIL: {message}")


def host_of(value: str) -> str:
    try:
        return (urlparse(value.strip()).hostname or "").lower()
    except ValueError:
        return ""


class HomepageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.html_lang = ""
        self.canonicals: list[str] = []
        self.alternates: dict[str, list[str]] = {}
        self.jsonld_blocks: list[str] = []
        self._in_jsonld = False
        self._jsonld_buffer: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {key.lower(): (value or "") for key, value in attrs}
        if tag.lower() == "html":
            self.html_lang = values.get("lang", "").strip()
        if tag.lower() == "link":
            rels = {part.lower() for part in values.get("rel", "").split()}
            href = values.get("href", "").strip()
            if "canonical" in rels:
                self.canonicals.append(href)
            if "alternate" in rels and values.get("hreflang"):
                language = values["hreflang"].strip()
                self.alternates.setdefault(language, []).append(href)
        if tag.lower() == "script" and values.get("type", "").lower() == "application/ld+json":
            self._in_jsonld = True
            self._jsonld_buffer = []

    def handle_data(self, data: str) -> None:
        if self._in_jsonld:
            self._jsonld_buffer.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "script" and self._in_jsonld:
            self.jsonld_blocks.append("".join(self._jsonld_buffer))
            self._in_jsonld = False
            self._jsonld_buffer = []


print("QilyLean dual-site static preflight (read-only)")
print(f"Repository root: {ROOT}")

required = ["index.html", "404.html", "CNAME", "robots.txt", "sitemap.xml", "README.md"]
for relative in required:
    if not (ROOT / relative).is_file():
        fail(f"Required file missing: {relative}")

cname_path = ROOT / "CNAME"
if cname_path.is_file():
    cname = cname_path.read_text(encoding="utf-8").strip().lower()
    if cname != PAGES_DOMAIN:
        fail(f"GitHub Pages CNAME must be {PAGES_DOMAIN}; found {cname!r}")
    else:
        print(f"PASS: GitHub Pages custom domain is {cname}")

index_path = ROOT / "index.html"
if index_path.is_file():
    parser = HomepageParser()
    try:
        parser.feed(index_path.read_text(encoding="utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        fail(f"index.html could not be parsed: {exc}")
    else:
        if parser.html_lang != "zh-CN":
            fail(f"Expected homepage html lang=zh-CN; found {parser.html_lang!r}")

        if parser.canonicals != [CN_CANONICAL]:
            fail(
                "Chinese homepage canonical must remain "
                f"{CN_CANONICAL}; found {parser.canonicals!r}"
            )
        else:
            print(f"PASS: Chinese homepage canonical is {CN_CANONICAL}")

        expected_alternates = {
            "zh-CN": CN_CANONICAL,
            "en": GLOBAL_KNOWLEDGE,
            "x-default": GLOBAL_KNOWLEDGE,
        }
        for language, expected_url in expected_alternates.items():
            actual = parser.alternates.get(language, [])
            if actual != [expected_url]:
                fail(
                    f"hreflang {language} must point to {expected_url}; "
                    f"found {actual!r}"
                )
            else:
                print(f"PASS: hreflang {language} -> {expected_url}")

        if not parser.jsonld_blocks:
            fail("Homepage is missing its JSON-LD structured data block")
        else:
            valid_jsonld = False
            for raw in parser.jsonld_blocks:
                try:
                    data = json.loads(raw)
                except json.JSONDecodeError:
                    continue
                if (
                    data.get("@type") == "WebSite"
                    and data.get("@id") == f"{CN_CANONICAL.rstrip('/')}/#website"
                    and data.get("url") == CN_CANONICAL
                ):
                    valid_jsonld = True
                    break
            if not valid_jsonld:
                fail(
                    "Homepage WebSite JSON-LD must identify the Chinese canonical "
                    f"URL {CN_CANONICAL}"
                )
            else:
                print("PASS: WebSite JSON-LD agrees with the Chinese canonical URL")

robots_path = ROOT / "robots.txt"
if robots_path.is_file():
    robots_text = robots_path.read_text(encoding="utf-8")
    sitemap_urls = re.findall(r"(?im)^\s*Sitemap:\s*(\S+)\s*$", robots_text)
    if sitemap_urls != [EXPECTED_SITEMAP]:
        fail(f"robots.txt must declare exactly {EXPECTED_SITEMAP}; found {sitemap_urls!r}")
    else:
        print(f"PASS: robots.txt sitemap is {EXPECTED_SITEMAP}")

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
            invalid = [url for url in locations if host_of(url) != PAGES_DOMAIN]
            if invalid:
                fail(
                    f"All sitemap URLs must use {PAGES_DOMAIN}; "
                    f"found {len(invalid)} off-domain URL(s), first: {invalid[0]}"
                )
            else:
                print(
                    f"PASS: sitemap.xml is valid with {len(locations)} URLs, "
                    f"all on {PAGES_DOMAIN}"
                )

readme_path = ROOT / "README.md"
if readme_path.is_file():
    readme = readme_path.read_text(encoding="utf-8")
    normalized_readme = readme.replace("**", "").replace("`", "")
    required_statements = [
        "GitHub Pages production: https://qilylean.com/",
        "China site (Tencent Cloud): https://qilylean.cn/",
        "Canonical for the Chinese-language homepage: https://qilylean.cn/",
        "GitHub Pages source: branch main, directory /(root), custom domain qilylean.com, HTTPS enforced.",
    ]
    for statement in required_statements:
        if statement not in normalized_readme:
            fail(f"README.md is missing the current deployment statement: {statement}")

    obsolete_statements = [
        "Private backup of the live QilyLean China site",
        "this repo never deploys by itself",
    ]
    for statement in obsolete_statements:
        if statement in readme:
            fail(f"README.md contains an obsolete deployment statement: {statement!r}")
    if not any("Public repository" in line for line in readme.splitlines()):
        fail("README.md must state that the repository is public")


# 6. Resource page content boundary and the unchanged 100-company directory
resource_page = ROOT / "resources" / "index.html"
directory_script = ROOT / "assets" / "cn-public-tech-directory-v1.js"

if not resource_page.is_file():
    fail("Resource page is missing: resources/index.html")
else:
    resource_html = resource_page.read_text(encoding="utf-8")
    knowledge_match = re.search(
        r'<section\b[^>]*id="qilyHometownManufacturingKnowledge"[^>]*>(.*?)</section>',
        resource_html,
        re.IGNORECASE | re.DOTALL,
    )
    if not knowledge_match:
        fail("Resource page is missing the manufacturing knowledge index")
    else:
        knowledge_html = knowledge_match.group(1)
        forbidden_resource_patterns = re.compile(
            r"mailto:|tel:|wa\.me|whatsapp|line\.me|"
            r"询价|报价|采购|招商|代理|下单|支付|购买|联系销售|立即联系|"
            r"contact sales|request a quote|buy now|shop now",
            re.IGNORECASE,
        )
        if re.search(r'href\s*=\s*["]https?://', knowledge_html, re.IGNORECASE):
            fail("Manufacturing knowledge index contains an external link")
        elif forbidden_resource_patterns.search(knowledge_html):
            fail("Manufacturing knowledge index contains a contact or commercial-action marker")
        else:
            print("PASS: manufacturing knowledge index is a non-commercial, internal-reference section")

    required_resource_labels = [
        "汽车电子与零部件",
        "PCBA／SMT与电子制造",
        "半导体与光电制造",
        "电气与机电制造",
        "新能源与装备制造",
        "小家电与智能硬件",
        "模具、工装与注塑制造",
        "工业工程与工厂规划",
        "包装工程与工业辅料",
    ]
    missing_labels = [label for label in required_resource_labels if label not in resource_html]
    if missing_labels:
        for label in missing_labels:
            fail(f"Resource page is missing the approved classification item: {label}")
    else:
        print("PASS: all nine manufacturing knowledge categories are present")

    removed_personal_content = [
        "qilyCareerIndustryIndex",
        "个人职业经历与产业实践背景",
        "库柏电子",
        "伟创力",
        "广东恒润光电",
        "天星电子",
        "广东精工智能系统有限公司",
    ]
    remaining_personal_content = [label for label in removed_personal_content if label in resource_html]
    if remaining_personal_content:
        fail("Removed personal career content is still present: " + ", ".join(remaining_personal_content))
    else:
        print("PASS: personal career-history section and company names are absent")

public_knowledge_match = re.search(
    r'<section\b[^>]*id="qilyPublicKnowledgeInitiative"[^>]*>(.*?)</section>',
    resource_html if resource_page.is_file() else "",
    re.IGNORECASE | re.DOTALL,
)
if not public_knowledge_match:
    fail("Resource page is missing the public-knowledge paper entry")
else:
    public_knowledge_html = public_knowledge_match.group(1)
    required_public_knowledge = [
        "PUBLIC KNOWLEDGE INITIATIVE",
        "公益知识传播",
        "精益改善与数智化：给家乡制造业的一点思考",
        "立足醴陵",
        "服务株洲",
        "面向湖南",
        "配套17段语音讲课",
    ]
    missing_public_knowledge = [label for label in required_public_knowledge if label not in public_knowledge_html]
    if missing_public_knowledge:
        fail("Public-knowledge paper entry is missing required content: " + ", ".join(missing_public_knowledge))
    elif not re.search(r'href="/links/hometown-manufacturing/"', public_knowledge_html):
        fail("Public-knowledge paper entry is missing its direct article link")
    else:
        print("PASS: public-knowledge paper has a clear resource-page entry and 17-part lecture reference")

    public_knowledge_forbidden = re.compile(
        r"mailto:|tel:|wa\.me|whatsapp|line\.me|"
        r"询价|报价|采购|招商|代理|下单|支付|购买|联系销售|立即联系|"
        r"contact sales|request a quote|buy now|shop now",
        re.IGNORECASE,
    )
    # Narrow exemption (2026-12-05): the entry carries an explicit
    # non-commercial disclaimer, "不提供商业撮合、报价、采购或招商服务".
    # The words 报价/采购/招商 there are negated by 不提供, so they are not
    # commercial-action markers. Strip only that exact disclaimer before the
    # forbidden-word scan; the forbidden list itself is unchanged.
    public_knowledge_scanned = public_knowledge_html.replace(
        "不提供商业撮合、报价、采购或招商服务", ""
    )
    if public_knowledge_forbidden.search(public_knowledge_scanned):
        fail("Public-knowledge paper entry contains a contact or commercial-action marker")

paper_page = ROOT / "links" / "hometown-manufacturing" / "index.html"
paper_audio_dir = ROOT / "links" / "hometown-manufacturing" / "assets" / "audio"
if not paper_page.is_file():
    fail("Public-knowledge paper source is missing: links/hometown-manufacturing/index.html")
else:
    paper_html = paper_page.read_text(encoding="utf-8")
    if "精益改善与数智化：给家乡制造业的一点思考" not in paper_html:
        fail("Public-knowledge paper title is missing from its original page")
    else:
        print("PASS: original public-knowledge paper page is present")

expected_paper_audio = [paper_audio_dir / f"full{index:02d}.mp3.b64" for index in range(17)]
missing_paper_audio = [str(path.relative_to(ROOT)) for path in expected_paper_audio if not path.is_file()]
if missing_paper_audio:
    fail("Public-knowledge paper lecture audio assets are missing: " + ", ".join(missing_paper_audio))
else:
    print("PASS: all 17 original public-knowledge lecture audio assets are present")

if not directory_script.is_file():
    fail("Global technology directory dataset is missing")
else:
    directory_text = directory_script.read_text(encoding="utf-8")
    tick = chr(96)
    rows_match = re.search(r"var rows=" + tick + r"(.*?)" + tick + r";", directory_text, re.DOTALL)
    if not rows_match:
        fail("Global technology directory data block could not be found")
    else:
        company_rows = [line.strip() for line in rows_match.group(1).splitlines() if line.strip()]
        if len(company_rows) != 100 or len(set(company_rows)) != 100:
            fail(
                "Global technology directory must remain exactly 100 unique entries; "
                f"found {len(company_rows)} rows / {len(set(company_rows))} unique"
            )
        else:
            print("PASS: global technology directory remains exactly 100 unique entries")

if ERRORS:
    print(f"\nFAILED: {len(ERRORS)} error(s). No deployment settings or site files were changed.")
    sys.exit(1)

print("\nPASS: all dual-site preflight checks passed. No deployment settings or site files were changed.")
sys.exit(0)
