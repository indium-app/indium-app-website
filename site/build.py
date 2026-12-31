#!/usr/bin/env python3
"""Usage: python3 -I site/build.py <out-dir>

Builds the pages of indium-app.github.io: site/content (Markdown, or HTML for the pages with their own
layout) in its layout.html, plus the files in site/assets. Nothing but Python's own library is needed.

Every page is there in Chinese (site/content) and in English (site/content/en, published under /en/), with the
same headings in the same order. A heading has the same anchor in both, made of the English one; the one of the
Chinese text works, too. assets/language.js sends the reader to the language of the browser.

A link to a page or heading that does not exist fails the build, and so does a page that is not the same in both
languages. The signed lists and lists.json are added afterwards by scripts/build-site.sh.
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

# The languages, by the folder their pages are in, and the site's own words in each.
PLACES = ("", "en/")
WORDS = {place: json.loads((CONTENT / place / "site.json").read_text(encoding="utf-8")) for place in PLACES}


def documents(words):
    """The developer documentation in reading order: groups with their pages. (A list in between are the pages under the one before it.)"""
    return [(group, [t for item in items for t in (item if isinstance(item, list) else [item])]) for group, items in words["docs"]]


LISTED = [target for _, targets in documents(WORDS[""]) for target in targets]

# Under the signature of a function: its name in the interface of the other runtimes (Wasm/wit/indium.wit). `call`: the program
# calls it; `called`: the app does. `{{calls}}` and `{{called}}` alone are the tables of all of them.
CALL = re.compile(r"\{\{(call|called) ([^}]+)\}\}\s*$")


# ---- Markdown: the part of it these pages use ----

def slug(text):
    """The anchor GitHub gives a heading, so the same links work in both places."""
    return re.sub(r"[^\w\- ]", "", text.strip().lower()).replace(" ", "-")


class Page:
    """One source file: its settings, its text and its headings. `key` is what it is called in every language."""

    def __init__(self, source, target):
        self.source, self.target = source, target
        self.place = "en/" if target.startswith("en/") else ""
        self.key, self.words = target.removeprefix(self.place), WORDS[self.place]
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
        self.headings = [(level, self.anchor(text), text) for level, text in self.titles()] if self.is_markdown else []
        # What a heading is called in the address: `match` makes it the English one.
        self.ids = {anchor: anchor for _, anchor, _ in self.headings}
        # Its other names, by that one: the Chinese one, and those it had before (site.json, "renamed").
        self.others = {}

    def titles(self):
        fence = None
        for line in self.text.splitlines():
            if m := re.match(r"\s*(```+)", line):
                fence = m[1] if fence is None else None if line.strip().startswith(fence) else fence
            elif fence is None and (m := re.match(r"(#{1,4}) +(.*)", line)):
                yield len(m[1]), m[2].strip()

    def match(self, english):
        """The same page in English says what the headings are called."""
        for mine, its in zip(self.headings + [None], english.headings + [None]):
            if mine is None and its is None:
                break
            if mine is None or its is None or mine[0] != its[0]:
                sys.exit(f"{self.source.relative_to(ROOT)} and {english.source.relative_to(ROOT)} differ: {mine and mine[2]} / {its and its[2]}")
            self.ids[mine[1]] = its[1]
            others = [old for page, heading in ((self, mine), (english, its)) for old, new in page.words["renamed"].items() if new == heading[1]] + [mine[1]] * (mine[1] != its[1])
            self.others[its[1]] = english.others[its[1]] = others

    @property
    def url(self):
        return "/" if self.target == "index" else "/" + re.sub(r"(^|/)index$", r"\1", self.target).rstrip("/") + "/"

    def anchor(self, text):
        base = slug(re.sub(r"[`*]|\]\([^)]*\)|\[", "", text)) or "section"
        n = self.anchors.get(base, 0)
        self.anchors[base] = n + 1
        return base if n == 0 else f"{base}-{n}"


def calls(pages, place, kind):
    """What the pages say with `{{call ...}}`: interface -> [(function, page, heading)]."""
    found = {}
    for target in LISTED:
        heading = ""
        for line in pages[place + target].text.splitlines():
            if m := re.match(r"#{2,4} +(.*)", line):
                heading = m[1].strip()
            elif (m := CALL.match(line)) and m[1] == kind:
                for name in m[2].split():
                    interface, function = name.split(".")
                    found.setdefault(interface, []).append((function, target, heading))
    return found


class Markdown:
    def __init__(self, page, resolve, pages):
        self.page, self.resolve, self.pages = page, resolve, pages
        self.words, self.heading = page.words, iter(page.headings)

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
                while i < len(lines) and (not lines[i].strip() or CALL.match(lines[i])):
                    i += 1
                about = lines[i].strip() if i < len(lines) and not re.match(r"#|\||`{3}|\{\{|- ", lines[i]) else ""
                about = about or ("" if "(" in m[1] else self.words["type"])
                rows += self.row(f"| [{m[1]}](#{slug(m[1].strip('`'))}) | {re.split('(?<=。)|(?<=[.]) ', about)[0].rstrip('。.').replace('|', chr(92) + '|')} |", "td")
            else:
                i += 1
        return f'<div class="table summary"><table><tbody>{rows}</tbody></table></div>'

    def link(self, target):
        """A link of site.json: "docs/page#anchor"."""
        path, _, anchor = target.partition("#")
        page = self.pages[self.page.place + path]
        return html.escape(self.resolve(page.url + (f"#{page.ids.get(anchor, anchor)}" if anchor else "")))

    def map(self):
        """`{{map}}`: what a plugin is made of and what goes between it and the app, each a link (site.json, "map"). The places
        ("at") are areas of the grid in site.css, which arranges them differently on a phone."""
        def link(item, css, body, label=""):
            label = f' aria-label="{html.escape(label)}"' if label else ""
            return f'<a class="{css}" href="{self.link(item["to"])}" data-tip="{html.escape(item["tip"])}"{label}>{body}</a>'

        def block(item, css="block"):
            return link(item, css, f'<b>{self.inline(item["name"])}</b><span>{html.escape(item["about"])}</span>')

        def edge(item):
            ways = "".join(f'<span class="{way}"><b>{html.escape(item[way])}</b><i></i></span>' for way in ("in", "out") if way in item)
            return link(item, f'edge at-{item["at"]}', ways, f'{names.get(item["at"], item["in"])}{the["colon"]}{the["how"]}')

        the, program = self.words["map"], self.words["map"]["program"]
        names = {b["at"]: b["name"] for b in the["blocks"] if b.get("by") != "you"}
        runs = "".join(link({"to": to, "tip": tip}, "run", html.escape(name)) for name, to, tip in program["runs"])
        out = [f'<span class="app">{html.escape(the["app"])}</span>', '<div class="plugin"></div>', link(the["plugin"], "name", html.escape(the["plugin"]["name"])),
               f'<span class="left">{html.escape(the["left"])}</span><span class="right">{html.escape(the["right"])}</span>']
        for item in the["blocks"]:
            out.append(block(item, f'block {item.get("by", "")} in-{item["at"]}'.replace("  ", " ")))
        out += [edge(item) for item in the["edges"]]
        out.append(f'<div class="program"><p>{link(program, "name", html.escape(program["name"]))}{runs}</p>'
                   + "".join(block(item, "block you") for item in program["parts"]) + "</div>")
        return f'<div class="map-box"><div class="map" role="group" aria-label="{html.escape(the["name"])}">{"".join(out)}</div></div>'

    def all_calls(self, kind):
        rows = ""
        for interface, functions in calls(self.pages, self.page.place, kind).items():
            names = self.words["comma"].join(f'<a href="{self.link(f"{t}#{slug(re.sub(chr(96), str(), h))}")}"><code>{html.escape(f)}</code></a>' for f, t, h in functions)
            rows += f"<tr><td><code>{html.escape(interface)}</code></td><td>{names}</td></tr>"
        return f'<div class="table"><table><tbody>{rows}</tbody></table></div>'

    def fields(self, head, rows):
        """A table of names with their types, as manuals list options: the name, the type, and under them what it is."""
        out = ""
        for row in rows:
            cells = [c.strip().replace(chr(92) + "|", "|") for c in re.split(r"(?<!\\)\|", row.strip()[1:].removesuffix("|"))]
            kind = f' <span class="type">{self.inline(cells[1])}</span>' if cells[1] else ""
            other = f' <span class="other">{self.words["default"].format(self.inline(cells[2]))}</span>' if len(head) == 4 and cells[2] else ""
            about = self.inline(cells[-1])
            out += f"<dt>{self.inline(cells[0])}{kind}{other}</dt>" + (f"<dd>{about}</dd>" if about else "<dd></dd>")
        return f"<dl>{out}</dl>"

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
            elif line.strip() == "{{map}}":
                out.append(self.map())
                i += 1
            elif line.strip() in ("{{calls}}", "{{called}}"):
                out.append(self.all_calls("call" if "calls" in line else "called"))
                i += 1
            elif m := CALL.match(line):
                names = self.words["comma"].join(f"<code>{html.escape(n)}</code>" for n in m[2].split())
                out.append(f'<p class="call"><a href="{self.link("docs/runtime#" + self.words["callsHeading"])}">{self.words["interface"]}</a> {names}</p>')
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
                level, anchor, text = next(self.heading)
                anchor = self.page.ids[anchor]
                others = "".join(f'<span id="{other}"></span>' for other in self.page.others.get(anchor, []))
                out.append(f'<h{level} id="{anchor}">{others}{self.inline(text)}</h{level}>')
                i += 1
            elif line.lstrip().startswith("|") and i + 1 < len(lines) and re.match(r"\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
                end = i + 2
                while end < len(lines) and lines[end].lstrip().startswith("|"):
                    end += 1
                head = [c.strip() for c in line.strip().strip("|").split("|")]
                if len(head) in (3, 4) and head[1] == self.words["type"]:
                    out.append(self.fields(head, lines[i + 2:end]))
                    i = end
                    continue
                body = "".join(self.row(r, "td") for r in lines[i + 2:end])
                # Two columns, the first with long names: on a phone they go under each other.
                first = [re.split(r"(?<!\\)\|", r.strip()[1:])[0] for r in lines[i + 2:end]]
                pairs = " pairs" if len(head) == 2 and any(len(re.sub(r"\]\([^)]*\)|[`\[]", "", c)) > 18 for c in first) else ""
                head = f'<thead>{self.row(line, "th")}</thead>' if line.strip(" |") else ""  # "| | |": a table without one
                out.append(f'<div class="table{pairs}"><table>{head}<tbody>{body}</tbody></table></div>')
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


# ---- The downloads of the first page (site/content/downloads.json, filled in by scripts/downloads.py) ----

def downloads(page, changes):
    """A panel for each system, with its files by CPU. assets/download.js picks the visitor's; without it all are shown.
    `changes` is the page of what is new, which has to know the version that is offered here."""
    the, words = json.loads((CONTENT / "downloads.json").read_text(encoding="utf-8")), page.words["downloads"]

    def say(text):  # (It is written in Chinese.)
        return html.escape(text if text.isascii() or "texts" not in words else words["texts"][text])

    left, tabs, panels = dict(the["published"]), "", ""
    version, place = the["version"], the["from"].format(tag=the["tag"])
    for system in the["systems"]:
        name, short, rows = say(system["name"]), say(system.get("short", system["name"])), ""
        for one in system["files"]:
            got = ""
            for cpu in one.get("cpus", ["any"]) if "file" in one else []:
                file = one["file"].format(version=the["version"], cpu=cpu)
                if size := left.pop(file, None):
                    url = place + file
                    got += f'<a class="button quiet" href="{html.escape(url)}" data-cpu="{cpu}">{the["cpus"].get(cpu, words["file"])}<small>{size / 1048576:.0f} MB</small></a>'
            # A source to subscribe to, when there is something in it. (AltStore's own page opens the app: its guide has no other link.)
            if "source" in one and one["of"].format(version=the["version"]) in the["published"]:
                got = f'<a class="button quiet" href="https://altstore.io/source/indium-app.github.io/{one["source"]}" data-cpu="any">{words["source"]}</a>'
            got = got or f'<em>{words["soon"]}</em>'
            rows += f'<li><b>{say(one["name"])}</b><span>{got}</span></li>'
        needs = f'<p class="needs">{say(system["needs"])}</p>' if "needs" in system else ""
        tabs += f'<button type="button" role="tab" id="tab-{system["id"]}" aria-controls="for-{system["id"]}" data-system="{system["id"]}">{name}</button>'
        panels += (f'<div class="system" id="for-{system["id"]}" role="tabpanel" aria-labelledby="tab-{system["id"]}" data-system="{system["id"]}" data-get="{words["get"].format(short)}" '
                   f'data-soon="{words["notYet"].format(short)}"><h3>{name}</h3><ul>{rows}</ul>{needs}</div>')
    if left:
        sys.exit(f"downloads.json: published, but of no system: {', '.join(left)}")
    if version not in [text for level, _, text in changes.headings if level == 2]:
        sys.exit(f"{changes.source.relative_to(ROOT)} has nothing about {version}")
    return f'<p class="sub">{version}{words["dot"]}<a href="{changes.url}">{words["changes"]}</a></p>' + f'<div class="downloads"><div class="systems" role="tablist" aria-label="{words["systems"]}" hidden>{tabs}</div><div>{panels}</div></div>'


# ---- The site ----

def main(out):
    out.mkdir(parents=True, exist_ok=True)
    pages = {}
    for source in sorted(CONTENT.rglob("*")):
        if source.suffix in (".md", ".html") and not source.name.startswith("layout"):
            page = Page(source, source.relative_to(CONTENT).with_suffix("").as_posix())
            pages[page.target] = page
    if missing := {t for t in pages if t.startswith("docs/")} ^ set(LISTED):
        sys.exit(f"site/content/site.json and site/content/docs differ: {', '.join(sorted(missing))}")
    if missing := {p.key for p in pages.values() if p.place} ^ {p.key for p in pages.values() if not p.place}:
        sys.exit(f"not in both languages: {', '.join(sorted(missing))}")
    if [t for _, t in documents(WORDS["en/"])] != [t for _, t in documents(WORDS[""])]:
        sys.exit("site/content/site.json and site/content/en/site.json list the documentation differently")
    for page in pages.values():
        if not page.place:
            page.match(pages["en/" + page.key])

    links, bodies = [], {}

    def resolver(page):
        def resolve(href):
            if re.match(r"[a-z]+:", href) or href.startswith("/"):
                if href.startswith("/"):
                    links.append((page, href))
                return href
            path, _, anchor = href.partition("#")
            if not path:
                anchor = page.ids.get(anchor, anchor)
                links.append((page, page.url + "#" + anchor))
                return "#" + anchor
            # A link to another source file, as it works on GitHub too.
            target = (page.source.parent / path).resolve()
            try:
                found = pages[page.place + GUIDES[path] if path in GUIDES else target.relative_to(CONTENT).with_suffix("").as_posix()]
            except (ValueError, KeyError):
                sys.exit(f"{page.source.relative_to(ROOT)}: no such page: {href}")
            url = found.url + (f"#{found.ids.get(anchor, anchor)}" if anchor else "")
            links.append((page, url))
            return url
        return resolve

    for page in pages.values():
        if page.is_markdown:
            bodies[page.target] = Markdown(page, resolver(page), pages).blocks(page.text.splitlines())
        else:
            bodies[page.target] = page.text
            for href in re.findall(r'href="(/[^"]*)"', page.text):
                links.append((page, href))
            page.anchors.update({a: 1 for a in re.findall(r'id="([^"]+)"', page.text)})

    layout = (CONTENT / "layout.html").read_text(encoding="utf-8")
    for page in pages.values():
        other = next(p for p in pages.values() if p.key == page.key and p.place != page.place)
        title = page.meta.get("title") or next((t for level, _, t in page.headings if level == 1), None)
        if not title:
            sys.exit(f"{page.source.relative_to(ROOT)} has no title")
        plain = re.sub(r"[`*]", "", title)
        body = bodies[page.target].replace("{{downloads}}", downloads(page, pages[page.place + "changelog"])) if page.key == "index" else bodies[page.target]
        if page.key in LISTED:
            body = docs_page(page, pages, body)
        elif page.is_markdown:
            body = f'<main class="text">{body}</main>'
        values = {
            **{name: html.escape(text) for name, text in page.words["site"].items()},
            **{"other" + name.capitalize(): html.escape(text) for name, text in other.words["site"].items() if name in ("lang", "code", "name")},
            "home": f"/{page.place}",
            "other": other.url,
            "chinese": page.url if not page.place else other.url,
            "english": page.url if page.place else other.url,
            "title": html.escape(plain if page.key == "index" else page.words["title"].format(plain)),
            "description": html.escape(page.meta.get("description", ""), quote=True),
            "url": f"https://indium-app.github.io{page.url}",
            "head": page.meta.get("head", ""),
            "section": page.key.split("/")[0],
            "body": body,
        }
        text = re.sub(r"\{\{(\w+)\}\}", lambda m: values[m[1]], layout)
        text = text.replace(f'data-section="{values["section"]}"', 'aria-current="page"')
        file = out / page.url.strip("/") / "index.html"
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8")

    # Pages that were once somewhere else.
    for old, new in WORDS[""]["moved"].items():
        path, _, anchor = new.partition("#")
        url = pages[path].url + (f"#{pages[path].ids.get(anchor, anchor)}" if anchor else "")
        links.append((pages["docs/index"], url))
        file = out / old / "index.html"
        if old in pages:
            sys.exit(f"site.json: {old} is still a page")
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(f'<!doctype html><meta charset="utf-8"><title>{html.escape(old)}</title><meta http-equiv="refresh" content="0; url={url}"><a href="{url}">{url}</a>\n', encoding="utf-8")

    shutil.copytree(SITE / "assets", out / "assets", dirs_exist_ok=True)
    source = json.loads((CONTENT / "downloads.json").read_text(encoding="utf-8"))["altstore"]
    source["apps"] = [app for app in source["apps"] if app["versions"]]  # AltStore takes none without one
    (out / "altstore.json").write_text(json.dumps(source, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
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
            if not (out / path.strip("/")).is_file() and path not in ("/se.json", "/extra.json"):
                bad.append(f"{page.source.relative_to(ROOT)}: {href}")
        elif anchor and anchor not in set(found.ids.values()) | set(found.anchors):
            bad.append(f"{page.source.relative_to(ROOT)}: no heading for {href}")
    if bad:
        sys.exit("broken links:\n  " + "\n  ".join(bad))
    print(f"{len(pages)} pages, {len(links)} links checked", file=sys.stderr)


def docs_page(page, pages, body):
    words, at = page.words, LISTED.index(page.key)
    pages = {t: pages[page.place + t] for t in LISTED}

    def name(target):
        text = pages[target].meta.get("nav") or pages[target].meta["title"]
        return re.sub(r"`([^`]+)`", r"<code>\1</code>", html.escape(text))

    nav = ""
    for group, items in words["docs"]:
        rows = "".join(f'<li{" class=under" if isinstance(item, list) else ""}><a href="{pages[t].url}"{" aria-current=page" if t == page.key else ""}>{name(t)}</a></li>'
                       for item in items for t in (item if isinstance(item, list) else [item]))
        nav += (f"<h2>{group}</h2>" if group else "") + f"<ul>{rows}</ul>"
    toc = "".join(f'<li><a href="#{page.ids[a]}">{html.escape(re.sub(r"[`*]", "", t))}</a></li>' for level, a, t in page.headings if level == 2)
    toc = f'<aside class="toc"><h2>{words["onThisPage"]}</h2><ul>{toc}</ul></aside>' if toc.count("<li>") > 1 else ""
    # Where this is in the map, and what it is about, before anything else.
    group = next(g for g, targets in documents(words) if page.key in targets)
    crumb = f'<p class="crumb"><a href="{pages["docs/index"].url}">{name("docs/index")}</a>{" / " + html.escape(group) if group else ""}</p>' if at else ""
    about = f'<p class="lead">{html.escape(page.meta.get("description", ""))}</p>'
    body = crumb + body.replace("</h1>", "</h1>" + about, 1)
    before = f'<a href="{pages[LISTED[at - 1]].url}">{words["previous"].format(name(LISTED[at - 1]))}</a>' if at else "<span></span>"
    after = f'<a href="{pages[LISTED[at + 1]].url}">{words["next"].format(name(LISTED[at + 1]))}</a>' if at + 1 < len(LISTED) else ""
    return (f'<div class="docs"><nav class="side" aria-label="{words["documentation"]}"><details open><summary>{words["contents"]}</summary>{nav}</details></nav>'
            f'<main class="text">{body}<p class="next">{before}{after}</p></main>{toc}</div>')


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(Path(sys.argv[1]).resolve())
