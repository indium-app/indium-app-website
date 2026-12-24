#!/usr/bin/env python3
"""Usage: python3 -I site/build.py <out-dir>

Builds the pages of indium-app.github.io: site/content (Markdown, or HTML for the pages with their own
layout) in its layout.html, plus the files in site/assets. Nothing but Python's own library is needed.

A link to a page or heading that does not exist fails the build. The signed lists and lists.json are
added afterwards by scripts/build-site.sh.
"""
import html
import json
import re
import shutil
import sys
from pathlib import Path

SITE = Path(__file__).resolve().parent
ROOT = SITE.parent
CONTENT = SITE / "content"

# Guides kept at the top of the repository, by the names they link to each other with.
GUIDES = {"CONTRIBUTING.md": "docs/publish", "README.md": "docs/directory", "STORE.md": "docs/directory"}

# The site's own words, and the developer documentation in reading order.
SITE_TEXTS = json.loads((CONTENT / "site.json").read_text(encoding="utf-8"))
DOCS = SITE_TEXTS["docs"]


# ---- Markdown: the part of it these pages use ----

def slug(text):
    """The anchor GitHub gives a heading, so the same links work in both places."""
    return re.sub(r"[^\w\- ]", "", text.strip().lower()).replace(" ", "-")


class Page:
    """One source file: its settings, its text and, once read, its headings."""

    def __init__(self, source, target):
        self.source, self.target = source, target
        text = source.read_text(encoding="utf-8")
        self.meta = {}
        if text.startswith("---\n"):
            head, text = text[4:].split("\n---\n", 1)
            for line in head.splitlines():
                key, value = line.split(":", 1)
                self.meta[key.strip()] = value.strip()
        if "include" in self.meta:  # a guide kept in the repository, with this page's settings
            text += "\n" + (ROOT / self.meta["include"]).read_text(encoding="utf-8")
        self.text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
        self.is_markdown = source.suffix == ".md"
        self.anchors = {}
        self.headings = []

    @property
    def url(self):
        return "/" if self.target == "index" else "/" + re.sub(r"(^|/)index$", r"\1", self.target).rstrip("/") + "/"

    def anchor(self, text):
        base = slug(re.sub(r"[`*]|\]\([^)]*\)|\[", "", text)) or "section"
        n = self.anchors.get(base, 0)
        self.anchors[base] = n + 1
        return base if n == 0 else f"{base}-{n}"


class Markdown:
    def __init__(self, page, resolve):
        self.page, self.resolve = page, resolve

    def inline(self, text):
        kept = []

        def keep(value):
            kept.append(value)
            return f"\x00{len(kept) - 1}\x00"

        text = re.sub(r"(`+)(.+?)\1", lambda m: keep(f"<code>{html.escape(m[2].strip() if len(m[1]) > 1 else m[2], quote=False)}</code>"), text)
        text = html.escape(text, quote=False)
        text = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)", lambda m: keep(f'<img src="{html.escape(self.resolve(html.unescape(m[2])))}" alt="{html.escape(m[1])}">'), text)
        text = re.sub(r"\[((?:[^\[\]]|\[[^\]]*\])+)\]\(([^)\s]+)\)",
                      lambda m: keep(f'<a href="{html.escape(self.resolve(html.unescape(m[2])))}">') + m[1] + keep("</a>"), text)
        text = re.sub(r"&lt;(https?://[^\s&]+)&gt;", lambda m: keep(f'<a href="{m[1]}">{m[1]}</a>'), text)
        text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
        text = re.sub(r"~~(.+?)~~", r"<del>\1</del>", text)
        while "\x00" in text:
            text = re.sub("\x00(\\d+)\x00", lambda m: kept[int(m[1])], text)
        return text

    @staticmethod
    def joined(lines):
        """Lines of a paragraph: a break between two Chinese characters is no space."""
        out = lines[0]
        for line in lines[1:]:
            wide = lambda c: ord(c) > 0x2E7F
            out += ("" if out and line and (wide(out[-1]) or wide(line[0])) else " ") + line
        return out

    def row(self, line, tag):
        cells = re.split(r"(?<!\\)\|", line.strip().strip("|") if not line.strip().endswith("\\|") else line.strip()[1:])
        return "<tr>" + "".join(f"<{tag}>{self.inline(c.strip().replace(chr(92) + '|', '|'))}</{tag}>" for c in cells) + "</tr>"

    def code(self, text, language, caption=None):
        name = f'<figcaption>{html.escape(caption)}</figcaption>' if caption else ""
        body = f'<pre><code class="language-{html.escape(language or "text")}">{html.escape(text, quote=False)}</code></pre>'
        return f"<figure>{name}{body}</figure>" if name else body

    def summary(self, lines):
        """`{{summary}}`: every name the page has as a heading of its own, with the first line about it."""
        rows, i = "", 0
        while i < len(lines):
            if m := re.match(r"## +(`[^`]+`)\s*$", lines[i]):
                i += 1
                while i < len(lines) and not lines[i].strip():
                    i += 1
                if i < len(lines) and lines[i].startswith("```"):
                    i = next(j for j in range(i + 1, len(lines)) if lines[j].startswith("```")) + 1
                while i < len(lines) and not lines[i].strip():
                    i += 1
                about = lines[i].strip() if i < len(lines) and not re.match(r"#|\||`{3}|\{\{|- ", lines[i]) else ""
                about = about or ("" if "(" in m[1] else SITE_TEXTS["type"])
                rows += self.row(f"| [{m[1]}](#{slug(m[1].strip('`'))}) | {re.split('(?<=。)', about)[0].rstrip('。').replace('|', chr(92) + '|')} |", "td")
            else:
                i += 1
        return f'<div class="table summary"><table><tbody>{rows}</tbody></table></div>'

    def blocks(self, lines, tight=False):
        out, i = [], 0
        item = re.compile(r"( *)([-*]|\d+\.) +(.*)")
        while i < len(lines):
            line = lines[i]
            if not line.strip():
                i += 1
                continue
            if line.strip() == "{{summary}}":
                out.append(self.summary(lines[i + 1:]))
                i += 1
            elif m := re.match(r"(```+)(\w*)\s*$", line):
                end = next(j for j in range(i + 1, len(lines)) if lines[j].startswith(m[1]))
                code = self.code("\n".join(lines[i + 1:end]) + "\n", m[2])
                # Right under the name of a function: its signature.
                out.append(code.replace("<pre>", '<pre class="signature">', 1) if m[2] == "ts" and out and out[-1].startswith("<h") else code)
                i = end + 1
            elif m := re.match(r"\{\{file ([^}]+)\}\}\s*$", line):
                file = SITE / m[1].strip()
                out.append(self.code(file.read_text(encoding="utf-8"), file.suffix[1:], "/".join(file.relative_to(SITE / "examples").parts)))
                i += 1
            elif m := re.match(r"(#{1,4}) +(.*)", line):
                level, text = len(m[1]), m[2].strip()
                anchor = self.page.anchor(text)
                self.page.headings.append((level, anchor, text))
                out.append(f'<h{level} id="{anchor}">{self.inline(text)}</h{level}>')
                i += 1
            elif line.lstrip().startswith("|") and i + 1 < len(lines) and re.match(r"\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
                end = i + 2
                while end < len(lines) and lines[end].lstrip().startswith("|"):
                    end += 1
                body = "".join(self.row(r, "td") for r in lines[i + 2:end])
                head = f'<thead>{self.row(line, "th")}</thead>' if line.strip(" |") else ""  # "| | |": a table without one
                out.append(f'<div class="table"><table>{head}<tbody>{body}</tbody></table></div>')
                i = end
            elif line.startswith(">"):
                end = i
                while end < len(lines) and lines[end].startswith(">"):
                    end += 1
                out.append(f"<blockquote>{self.blocks([re.sub(r'^> ?', '', x) for x in lines[i:end]])}</blockquote>")
                i = end
            elif m := item.match(line):
                indent, ordered, items = len(m[1]), m[2][0].isdigit(), []
                loose = False
                while i < len(lines) and (m := item.match(lines[i])) and len(m[1]) == indent and m[2][0].isdigit() == ordered:
                    width = len(lines[i]) - len(m[3])
                    body, i = [m[3]], i + 1
                    while i < len(lines):
                        text = lines[i]
                        if text.strip() and len(text) - len(text.lstrip()) <= indent:
                            break
                        if not text.strip():
                            rest = next((x for x in lines[i:] if x.strip()), "")
                            if len(rest) - len(rest.lstrip()) <= indent and not item.match(rest):
                                break
                            if len(rest) - len(rest.lstrip()) <= indent:
                                i += 1
                                continue
                        body.append(text[min(width, len(text) - len(text.lstrip())):] if text.strip() else "")
                        i += 1
                    loose = loose or any(not x.strip() for x in body[:-1])
                    items.append(body)
                tag = "ol" if ordered else "ul"
                out.append(f"<{tag}>" + "".join(f"<li>{self.blocks(b, tight=not loose)}</li>" for b in items) + f"</{tag}>")
            else:
                end = i
                while end < len(lines) and lines[end].strip() and (end == i or not re.match(r"```|#{1,4} |\||>|\{\{| *([-*]|\d+\.) ", lines[end])):
                    end += 1
                text = self.inline(self.joined([x.strip() for x in lines[i:end]]))
                out.append(text if tight else f"<p>{text}</p>")
                i = end
        return "\n".join(out)


# ---- The site ----

def main(out):
    out.mkdir(parents=True, exist_ok=True)
    pages = {}
    for source in sorted(CONTENT.rglob("*")):
        if source.suffix in (".md", ".html") and source != CONTENT / "layout.html":
            page = Page(source, source.relative_to(CONTENT).with_suffix("").as_posix())
            pages[page.target] = page
    listed = [target for _, targets in DOCS for target in targets]
    missing = {t for t in pages if t.startswith("docs/")} ^ set(listed)
    if missing:
        sys.exit(f"site/content/site.json and site/content/docs differ: {', '.join(sorted(missing))}")

    links, bodies = [], {}

    def resolver(page):
        def resolve(href):
            if re.match(r"[a-z]+:", href) or href.startswith("/"):
                if href.startswith("/"):
                    links.append((page, href))
                return href
            path, _, anchor = href.partition("#")
            if not path:
                links.append((page, page.url + "#" + anchor))
                return "#" + anchor
            # A link to another source file, as it works on GitHub too.
            target = (page.source.parent / path).resolve()
            try:
                found = pages[GUIDES.get(path) or target.relative_to(CONTENT).with_suffix("").as_posix()]
            except (ValueError, KeyError):
                sys.exit(f"{page.source.relative_to(ROOT)}: no such page: {href}")
            url = found.url + (f"#{anchor}" if anchor else "")
            links.append((page, url))
            return url
        return resolve

    for page in pages.values():
        if page.is_markdown:
            bodies[page.target] = Markdown(page, resolver(page)).blocks(page.text.splitlines())
        else:
            bodies[page.target] = page.text
            for href in re.findall(r'href="(/[^"]*)"', page.text):
                links.append((page, href))
            page.anchors.update({a: 1 for a in re.findall(r'id="([^"]+)"', page.text)})

    layout = (CONTENT / "layout.html").read_text(encoding="utf-8")
    for page in pages.values():
        title = page.meta.get("title") or next((t for level, _, t in page.headings if level == 1), None)
        if not title:
            sys.exit(f"{page.source.relative_to(ROOT)} has no title")
        plain = re.sub(r"[`*]", "", title)
        body = bodies[page.target]
        if page.target in listed:
            body = docs_page(page, pages, listed, body)
        elif page.is_markdown:
            body = f'<main class="text">{body}</main>'
        values = {
            "title": html.escape(plain if page.target == "index" else SITE_TEXTS["title"].format(plain)),
            "description": html.escape(page.meta.get("description", ""), quote=True),
            "url": f"https://indium-app.github.io{page.url}",
            "head": page.meta.get("head", ""),
            "section": page.url.split("/")[1] or "home",
            "body": body,
        }
        text = re.sub(r"\{\{(\w+)\}\}", lambda m: values[m[1]], layout)
        text = text.replace(f'data-section="{values["section"]}"', 'aria-current="page"')
        file = out / page.url.strip("/") / "index.html"
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8")

    shutil.copytree(SITE / "assets", out / "assets", dirs_exist_ok=True)
    for name in ("app.js", "cards.css"):  # the directory pages, shared with every other store
        shutil.copy(ROOT / "pages" / name, out / "assets" / name)
    shutil.copytree(ROOT / "pages" / "locales", out / "assets" / "locales", dirs_exist_ok=True)
    (out / ".nojekyll").touch()

    urls = {p.url: p for p in pages.values()}
    bad = []
    for page, href in links:
        path, _, anchor = href.partition("#")
        path = path.split("?")[0]
        found = urls.get(path)
        if found is None:
            if not (out / path.strip("/")).is_file() and path not in ("/store.json", "/full.json"):
                bad.append(f"{page.source.relative_to(ROOT)}: {href}")
        elif anchor and anchor not in {a for _, a, _ in found.headings} | set(found.anchors):
            bad.append(f"{page.source.relative_to(ROOT)}: no heading for {href}")
    if bad:
        sys.exit("broken links:\n  " + "\n  ".join(bad))
    print(f"{len(pages)} pages, {len(links)} links checked", file=sys.stderr)


def docs_page(page, pages, listed, body):
    def name(target):
        text = pages[target].meta.get("nav") or pages[target].meta["title"]
        return re.sub(r"`([^`]+)`", r"<code>\1</code>", html.escape(text))

    nav = ""
    for group, targets in DOCS:
        rows = "".join(f'<li><a href="{pages[t].url}"{" aria-current=page" if t == page.target else ""}>{name(t)}</a></li>' for t in targets)
        nav += (f"<h2>{group}</h2>" if group else "") + f"<ul>{rows}</ul>"
    toc = "".join(f'<li><a href="#{a}">{html.escape(re.sub(r"[`*]", "", t))}</a></li>' for level, a, t in page.headings if level == 2)
    toc = f'<aside class="toc"><h2>{SITE_TEXTS["onThisPage"]}</h2><ul>{toc}</ul></aside>' if toc.count("<li>") > 1 else ""
    at = listed.index(page.target)
    before = f'<a href="{pages[listed[at - 1]].url}">{SITE_TEXTS["previous"].format(name(listed[at - 1]))}</a>' if at else "<span></span>"
    after = f'<a href="{pages[listed[at + 1]].url}">{SITE_TEXTS["next"].format(name(listed[at + 1]))}</a>' if at + 1 < len(listed) else ""
    return (f'<div class="docs"><nav class="side" aria-label="{SITE_TEXTS["documentation"]}"><details open><summary>{SITE_TEXTS["contents"]}</summary>{nav}</details></nav>'
            f'<main class="text">{body}<p class="next">{before}{after}</p></main>{toc}</div>')


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(Path(sys.argv[1]).resolve())
