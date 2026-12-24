"""Rebuild the table in docs/HA_RELEASES.md.

Reads this repo's GitHub releases (through `gh`), the original repo's version
tags and the Snap Store's public channel data. Stops without touching the file
if any of them looks incomplete.
"""

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import urllib.request

ORIGINAL_SNAP = "home-assistant-snap"
ORIGINAL_REPO = "https://github.com/giaever-online-iot/home-assistant-snap"
THIS_SNAP = "home-assistant-core-snap"
# The first release this repo built; older ones are left out of the table.
FIRST_VERSION = "2025.12.5"
HEADER = "| HA release | HA Snap release | This snap release |\n|---|---|---|\n"
VERSION = re.compile(r"\d{4}\.\d{1,2}\.\d+")
CORE_URL = "https://github.com/home-assistant/core/releases/tag/"
RISKS = ("stable", "candidate", "beta", "edge")


def version_key(version):
    return tuple(int(part) for part in version.split("."))


def store_channels(info):
    """Map each version to the channels that offer it now, version tracks first."""
    found = {}
    for item in info["channel-map"]:
        if VERSION.fullmatch(item["version"]):
            channel = (item["channel"]["track"], item["channel"]["risk"])
            found.setdefault(item["version"], set()).add(channel)
    return {
        version: [
            f"`{track}/{risk}`"
            for track, risk in sorted(
                channels, key=lambda c: (c[0] == "latest", c[0], RISKS.index(c[1]))
            )
        ]
        for version, channels in found.items()
    }


def release_cells(releases):
    """Map each version to a link to this repo's published release of it."""
    cells = {}
    for release in releases:
        tag = release["tag_name"]
        version = tag.removesuffix("-selfbuild")
        if release["draft"] or version == tag or not VERSION.fullmatch(version):
            continue
        names = [asset["name"] for asset in release["assets"]]
        arches = [
            arch for arch in ("amd64", "arm64")
            if any(name.endswith(f"_{arch}.snap") for name in names)
        ]
        if not arches:
            continue
        only = f" ({arches[0]} only)" if len(arches) == 1 else ""
        cells[version] = f"[{tag}]({release['html_url']}){only}"
    return cells


def newest_per_month(versions):
    """Keep only the highest patch version of each month."""
    newest = {}
    for version in sorted(versions, key=version_key):
        newest[version_key(version)[:2]] = version
    return set(newest.values())


def build_rows(releases, tags, original_info, this_info):
    original = store_channels(original_info)
    this_store = store_channels(this_info)
    this = release_cells(releases)
    if not (tags and original and this_store and this):
        raise ValueError("A source returned no releases; leaving the table alone.")
    # Every tag that matches a row is shown, but only the last tag of a month
    # adds a row of its own.
    versions = {*original, *this_store, *this, *newest_per_month(tags)}
    rows = []
    for version in sorted(versions, key=version_key, reverse=True):
        if version_key(version) < version_key(FIRST_VERSION):
            break
        theirs = [f"[{version}]({ORIGINAL_REPO}/tree/{version})"] if version in tags else []
        if version in original:
            theirs.append("Snap Store " + ", ".join(original[version]))
        mine = [this[version]] if version in this else []
        if version in this_store:
            mine.append("Snap Store " + ", ".join(this_store[version]))
        rows.append(
            f"| [{version}]({CORE_URL}{version}) "
            f"| {', '.join(theirs) or '—'} "
            f"| {', '.join(mine) or '—'} |\n"
        )
    return "".join(rows)


def update_text(text, rows, today):
    """Replace the table and, only if it changed, the "Last checked" date."""
    intro, header, old_rows = text.partition(HEADER)
    if not header:
        raise ValueError("Table header not found.")
    if old_rows == rows:
        return text
    date = f"Last checked: {today.day} {today:%B %Y}."
    intro, count = re.subn(r"^Last checked: .*$", date, intro, flags=re.MULTILINE)
    if count != 1:
        raise ValueError('"Last checked" line not found.')
    return intro + header + rows


def fetch_store(name):
    request = urllib.request.Request(
        f"https://api.snapcraft.io/v2/snaps/info/{name}?fields=revision,version",
        headers={"Snap-Device-Series": "16"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def parse_tags(output):
    """Return the version tags in `git ls-remote --tags --refs` output."""
    names = (line.rpartition("refs/tags/")[2] for line in output.splitlines())
    return {name for name in names if VERSION.fullmatch(name)}


def fetch_tags(url):
    return parse_tags(
        subprocess.check_output(["git", "ls-remote", "--tags", "--refs", url], text=True)
    )


def fetch_releases(repo):
    output = subprocess.check_output(
        ["gh", "api", "--paginate", "--slurp", f"repos/{repo}/releases?per_page=100"]
    )
    return [release for page in json.loads(output) for release in page]


def main():
    path = Path(sys.argv[1])
    rows = build_rows(
        fetch_releases(os.environ["GITHUB_REPOSITORY"]),
        fetch_tags(ORIGINAL_REPO),
        fetch_store(ORIGINAL_SNAP),
        fetch_store(THIS_SNAP),
    )
    text = path.read_text(encoding="utf-8")
    path.write_text(
        update_text(text, rows, datetime.now(timezone.utc)), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
