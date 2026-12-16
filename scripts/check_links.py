#!/usr/bin/env python3
"""Check internal links, redirects, metadata, and a few accuracy guardrails."""

from __future__ import annotations

import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://krokobyte.com"
ALLOWED_PRICES = {"49", "119"}
BANNED = [
    "seamless",
    "leverage",
    "cutting-edge",
    "cutting edge",
    "game-changer",
    "game changer",
    "supercharge",
    "revolutionize",
    "next-gen",
    "world-class",
    "best-in-class",
    "delve",
    "empower",
    "synergy",
    "testimonial",
    "5-star",
    "five stars",
    "out of 5",
]
BANNED_LOOSE = ["million", "thousand", "%"]


class Parser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links = []  # (href, rel, target, text_so_far_holder)
        self.ids = set()
        self.h1 = 0
        self.title = []
        self.canonical = []
        self.metas = []
        self.og = []
        self.scripts = []
        self._capture = None
        self._buf = []
        self._pending_link = None
        self.text_parts = []
        self.skip_text = 0

    def handle_starttag(self, tag, attrs):
        ad = {k: (v or "") for k, v in attrs}
        if "id" in ad:
            self.ids.add(ad["id"])
        if tag == "h1":
            self.h1 += 1
        if tag == "a":
            self._pending_link = {
                "href": ad.get("href", ""),
                "rel": ad.get("rel", ""),
                "target": ad.get("target", ""),
                "text": [],
            }
        if tag == "title":
            self._capture = "title"
            self._buf = []
        if tag == "script" and ad.get("type") == "application/ld+json":
            self._capture = "ld"
            self._buf = []
        if tag == "meta":
            name = ad.get("name", "").lower()
            prop = ad.get("property", "").lower()
            content = ad.get("content", "")
            if name:
                self.metas.append((name, content))
            if prop:
                self.og.append((prop, content))
        if tag == "link" and ad.get("href"):
            if ad.get("rel") == "canonical":
                self.canonical.append(ad.get("href", ""))
            else:
                self.links.append(
                    {"href": ad.get("href", ""), "rel": ad.get("rel", ""), "target": "", "text": ""}
                )
        if tag == "script" and ad.get("src"):
            self.links.append({"href": ad["src"], "rel": "", "target": "", "text": ""})
        if tag in {"script", "style"}:
            self.skip_text += 1

    def handle_endtag(self, tag):
        if tag == "a" and self._pending_link is not None:
            self._pending_link["text"] = "".join(self._pending_link["text"]).strip()
            self.links.append(self._pending_link)
            self._pending_link = None
        if tag == "title" and self._capture == "title":
            self.title.append("".join(self._buf).strip())
            self._capture = None
        if tag == "script" and self._capture == "ld":
            self.scripts.append("".join(self._buf))
            self._capture = None
        if tag in {"script", "style"} and self.skip_text:
            self.skip_text -= 1

    def handle_data(self, data):
        if self._capture:
            self._buf.append(data)
        if self._pending_link is not None:
            self._pending_link["text"].append(data)
        if self.skip_text == 0:
            self.text_parts.append(data)


def page_files():
    files = []
    for path in ROOT.rglob("*.html"):
        if "scripts" in path.parts:
            continue
        files.append(path)
    return files


def url_path(file: Path) -> str:
    rel = file.relative_to(ROOT).as_posix()
    if rel == "index.html":
        return "/"
    if rel == "404.html":
        return "/404.html"
    if rel.endswith("/index.html"):
        return "/" + rel[: -len("index.html")]
    return "/" + rel


def split_href(path: str, href: str):
    if href.startswith("#"):
        return path, href[1:]
    base, sep, anchor = href.partition("#")
    if not base:
        return path, anchor
    if base.startswith("/"):
        full = base or "/"
    else:
        full = resolve_internal(path, base)
    if not full.startswith("/"):
        full = "/" + full
    return full, anchor if sep else ""


def resolve_internal(path: str, href: str):
    if href.startswith("/"):
        target = href
    else:
        base = path if path.endswith("/") else path.rsplit("/", 1)[0] + "/"
        target = base + href
    target = target.split("#", 1)[0]
    while "/./" in target:
        target = target.replace("/./", "/")
    parts = []
    for part in target.split("/"):
        if part == "..":
            if parts:
                parts.pop()
        else:
            parts.append(part)
    return "/".join(parts) or "/"


def file_for(url_path_value: str):
    if url_path_value in {"", "/"}:
        return ROOT / "index.html"
    if url_path_value == "/404.html":
        return ROOT / "404.html"
    rel = url_path_value.strip("/")
    candidate = ROOT / rel
    if candidate.is_file():
        return candidate
    index = ROOT / rel / "index.html"
    if index.is_file():
        return index
    return None


def load_redirects():
    text = (ROOT / "_redirects").read_text(encoding="utf-8")
    rules = {}
    pending_todo = False
    for lineno, line in enumerate(text.splitlines(), 1):
        raw = line.strip()
        if not raw:
            pending_todo = False
            continue
        if raw.startswith("#"):
            if "TODO: replace with affiliate URL" in raw:
                pending_todo = True
            continue
        bits = raw.split()
        if len(bits) < 3:
            raise SystemExit(f"_redirects:{lineno}: expected source destination code")
        source, dest, code = bits[0], bits[1], bits[2]
        rules[source] = {"dest": dest, "code": code, "todo": pending_todo, "line": lineno}
        pending_todo = False
    return rules


def main():
    errors = []
    files = page_files()
    parsed = {}
    for file in files:
        parser = Parser()
        parser.feed(file.read_text(encoding="utf-8"))
        parsed[file] = parser

    redirects = load_redirects()
    indexable = []

    for file, parser in parsed.items():
        path = url_path(file)
        text = " ".join(parser.text_parts)
        folded = text.lower()
        is_404 = path == "/404.html"

        if parser.h1 != 1:
            errors.append(f"{path}: expected 1 h1, found {parser.h1}")
        if not parser.title or not parser.title[0]:
            errors.append(f"{path}: missing title")

        robots = dict(parser.metas).get("robots", "")
        description = dict(parser.metas).get("description", "")
        if is_404:
            if "noindex" not in robots:
                errors.append("404.html must be noindex")
        else:
            indexable.append(path)
            if not description:
                errors.append(f"{path}: missing meta description")
            elif not (70 <= len(description) <= 170):
                errors.append(f"{path}: description length {len(description)} (want 70-170)")
            if parser.canonical != [SITE + path]:
                errors.append(f"{path}: canonical {parser.canonical!r}")
            og = dict(parser.og)
            for key in ("og:title", "og:description", "og:url", "og:type", "og:site_name"):
                if key not in og or not og[key]:
                    errors.append(f"{path}: missing {key}")
            if og.get("og:url") and og.get("og:url") != SITE + path:
                errors.append(f"{path}: og:url mismatch")
            if not parser.scripts:
                errors.append(f"{path}: missing JSON-LD")
            for block in parser.scripts:
                try:
                    json.loads(block)
                except json.JSONDecodeError as exc:
                    errors.append(f"{path}: invalid JSON-LD ({exc})")

        for word in BANNED:
            if word in folded:
                errors.append(f"{path}: banned phrase {word!r}")
        for word in BANNED_LOOSE:
            if word in folded:
                errors.append(f"{path}: avoid unsupported claim token {word!r}")
        if re.search(r"\bbest\b", folded):
            errors.append(f"{path}: visible copy uses 'best'")
        for amount in re.findall(r"\$(\d+)", text):
            if amount not in ALLOWED_PRICES:
                errors.append(f"{path}: unexpected price ${amount}")

        has_go = False
        for link in parser.links:
            href = link["href"]
            if href.startswith("/go/"):
                has_go = True
                rel = set(link["rel"].split())
                needed = {"sponsored", "nofollow", "noopener"}
                if not needed <= rel:
                    errors.append(f"{path}: {href} rel missing {needed - rel}")
                if link["target"] != "_blank":
                    errors.append(f"{path}: {href} should open in a new tab")
                if href not in redirects:
                    errors.append(f"{path}: {href} has no _redirects rule")
            elif href.startswith(("http://", "https://")):
                rel = set(link["rel"].split())
                if "sponsored" in rel:
                    errors.append(f"{path}: external link marked sponsored: {href}")
                if link["target"] == "_blank" and "noopener" not in rel:
                    errors.append(f"{path}: external link missing noopener: {href}")
            elif href.startswith("mailto:"):
                continue
            else:
                full, anchor = split_href(path, href)
                target = file_for(full)
                if target is None:
                    errors.append(f"{path}: broken internal link {href}")
                elif anchor:
                    target_parser = parsed.get(target)
                    if target_parser is None:
                        probe = Parser()
                        probe.feed(target.read_text(encoding="utf-8"))
                        parsed[target] = probe
                        target_parser = probe
                    if anchor not in target_parser.ids:
                        errors.append(f"{path}: missing anchor #{anchor} from {href}")

        if has_go and "/disclosure/" not in {link["href"] for link in parser.links}:
            errors.append(f"{path}: affiliate links without a disclosure link")

    sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    locs = re.findall(r"<loc>(.*?)</loc>", sitemap)
    expected = sorted(SITE + path for path in indexable)
    if sorted(locs) != expected:
        missing = sorted(set(expected) - set(locs))
        extra = sorted(set(locs) - set(expected))
        errors.append(f"sitemap mismatch missing={missing} extra={extra}")

    home = parsed[ROOT / "index.html"]
    home_hrefs = set()
    for link in home.links:
        href = link["href"]
        if href.startswith("/") and not href.startswith("/go/"):
            home_hrefs.add(href.split("#", 1)[0])
    for path in indexable:
        if path not in home_hrefs and path != "/":
            errors.append(f"home navigation does not link to {path}")

    linked_go = set()
    for parser in parsed.values():
        for link in parser.links:
            if link["href"].startswith("/go/"):
                linked_go.add(link["href"])
    for source, rule in redirects.items():
        if rule["code"] != "302":
            errors.append(f"{source}: expected 302, found {rule['code']}")
        if not rule["dest"].startswith("https://"):
            errors.append(f"{source}: destination is not an https URL")
        if not rule["todo"]:
            errors.append(f"{source}: missing '# TODO: replace with affiliate URL'")
        if re.search(r"[?&](aff|affiliate|ref|utm_)", rule["dest"], re.I):
            errors.append(f"{source}: destination looks like a tracking URL")
        if source not in linked_go:
            errors.append(f"{source}: redirect is not used by any page")

    robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
    if "Sitemap: https://krokobyte.com/sitemap.xml" not in robots:
        errors.append("robots.txt missing sitemap")
    if "Disallow: /go/" not in robots:
        errors.append("robots.txt should disallow /go/")

    # Reachability from the home page, following only internal HTML links.
    seen = set()
    queue = ["/"]
    while queue:
        current = queue.pop()
        if current in seen:
            continue
        seen.add(current)
        file = file_for(current)
        if file is None or file not in parsed:
            continue
        for link in parsed[file].links:
            href = link["href"]
            if not href or href.startswith(("#", "mailto:", "http://", "https://", "/go/")):
                continue
            nxt = href.split("#", 1)[0]
            if not nxt.startswith("/"):
                nxt = resolve_internal(current, href).split("#", 1)[0]
            if nxt and nxt not in seen:
                queue.append(nxt)
    for path in indexable:
        if path not in seen:
            errors.append(f"not reachable from home: {path}")

    if errors:
        print(f"{len(errors)} problem(s):")
        for error in errors:
            print(f" - {error}")
        return 1
    print(f"OK: {len(indexable)} indexable pages, {len(redirects)} affiliate redirects, no broken internal links.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
