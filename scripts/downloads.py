#!/usr/bin/env python3
"""Usage: gh release view v0.4.0-alpha --repo HuJK/indium-download-manager --json tagName,publishedAt,assets | python3 -I scripts/downloads.py BUILD

Writes what a release of the app has into site/content/downloads.json, which the first page's downloads and AltStore's source
(altstore.json) are made of. BUILD is the app's build number (CURRENT_PROJECT_VERSION), which AltStore wants. A file with a name that
is not in there is told of and left out; what the release does not have is shown as not there yet.
"""
import json
import sys
from pathlib import Path

PATH = Path(__file__).resolve().parent.parent / "site/content/downloads.json"


def names(downloads, version):
    return {one["file"].format(version=version, cpu=cpu) for system in downloads["systems"] for one in system["files"] for cpu in one.get("cpus", [""]) if "file" in one}


def main():
    if len(sys.argv) != 2 or not sys.argv[1].isdigit():
        sys.exit(__doc__)
    release, downloads = json.load(sys.stdin), json.loads(PATH.read_text(encoding="utf-8"))
    # v0.4.0-alpha: the version, and what it is called beside it (nothing for a finished one).
    version, _, stage = release["tagName"].removeprefix("v").partition("-")
    known, sizes = names(downloads, version), {asset["name"]: asset["size"] for asset in release["assets"]}
    for name in sorted(set(sizes) - known):
        print(f"not on the page: {name}", file=sys.stderr)
    for name in sorted(known - set(sizes)):
        print(f"not there yet: {name}", file=sys.stderr)
    text = PATH.read_text(encoding="utf-8")
    text = text.replace(f'"version": "{downloads["version"]}"', f'"version": "{version}"', 1)
    text = text.replace(f'"stage": "{downloads["stage"]}"', f'"stage": "{stage}"', 1)
    # AltStore's list of versions: the one that is there now.
    versions, ipa = [], next(one["file"].format(version=version) for system in downloads["systems"] if system["id"] == "ios" for one in system["files"] if "file" in one)
    if asset := next((a for a in release["assets"] if a["name"] == ipa), None):
        versions.append({"version": version, "buildVersion": sys.argv[1], "date": release["publishedAt"], "downloadURL": downloads["from"].format(tag=release["tagName"]) + ipa,
                         "size": asset["size"], "minOSVersion": "17.0"})
        if stage:
            versions[0]["marketingVersion"] = f"{version} {stage}"
        if (asset.get("digest") or "").startswith("sha256:"):
            versions[0]["sha256"] = asset["digest"].removeprefix("sha256:")
    at = text.index('        "versions": [')
    text = text[:at] + '        "versions": ' + json.dumps(versions) + text[text.index("\n", at):]
    rows = ",\n".join(f"    {json.dumps(name)}: {sizes[name]}" for name in sorted(known & set(sizes)))
    text = text[:text.index('  "published": {')] + '  "published": {' + (f"\n{rows}\n  " if rows else "") + "}\n}\n"
    json.loads(text)
    PATH.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
