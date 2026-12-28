#!/usr/bin/env python3
"""Usage: gh release view v0.4.0 --repo HuJK/indium-download-manager --json tagName,assets | python3 -I scripts/downloads.py

Writes what a release of the app has into site/content/downloads.json, which the first page's downloads are made of. A file with a
name that is not in there is told of and left out; what the release does not have is shown as not there yet.
"""
import json
import sys
from pathlib import Path

PATH = Path(__file__).resolve().parent.parent / "site/content/downloads.json"


def names(downloads, version):
    return {one["file"].format(version=version, cpu=cpu) for system in downloads["systems"] for one in system["files"] for cpu in one.get("cpus", [])}


def main():
    release, downloads = json.load(sys.stdin), json.loads(PATH.read_text(encoding="utf-8"))
    version = release["tagName"].removeprefix("v")
    known, sizes = names(downloads, version), {asset["name"]: asset["size"] for asset in release["assets"]}
    for name in sorted(set(sizes) - known):
        print(f"not on the page: {name}", file=sys.stderr)
    for name in sorted(known - set(sizes)):
        print(f"not there yet: {name}", file=sys.stderr)
    text = PATH.read_text(encoding="utf-8")
    text = text.replace(f'"version": "{downloads["version"]}"', f'"version": "{version}"', 1)
    rows = ",\n".join(f"    {json.dumps(name)}: {sizes[name]}" for name in sorted(known & set(sizes)))
    text = text[:text.index('  "published": {')] + '  "published": {' + (f"\n{rows}\n  " if rows else "") + "}\n}\n"
    json.loads(text)
    PATH.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
