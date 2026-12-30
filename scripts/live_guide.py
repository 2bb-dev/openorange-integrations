#!/usr/bin/env python3
"""Take the agent guide OpenOrange serves today, as the next patch version once it changed.

The product writes the guide once, and https://app.openorange.ai/connect.md ends with it. CI runs this once a day, so the
packages say what the product says and nobody copies it by hand. It needs no credentials.
"""

import json
from pathlib import Path
import re
import sys
import urllib.request

sys.path.insert(0, str(Path(__file__).resolve().parent))
import package  # noqa: E402

PAGE = "https://app.openorange.ai/connect.md"
HEADINGS = ["## Staying in touch", "## What arrives"]
MARKETPLACES = (".claude-plugin/marketplace.json", ".cursor-plugin/marketplace.json")


def guide_in(page):
    """The guide at the end of the page: exactly its two sections, or nothing is taken."""
    guide = page[max(page.find(HEADINGS[0]), 0):].rstrip() + "\n"
    if re.findall(r"^#.*$", guide, re.MULTILINE) != HEADINGS or "<!--" in guide or len(guide) > 20_000:
        raise ValueError(f"{PAGE} doesn't end with the agent guide's two sections")
    return guide


def update(root, page):
    """Write a changed guide into every package and raise the version; returns that version, or None when it is the same."""
    guide = guide_in(page)
    if guide == package.guide_markdown(root):
        return None
    (root / package.GUIDE).write_text(json.dumps({"markdown": guide}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    manifests = [f"{folder}/{manifest}" for folder, manifest, *_ in package.HOSTS.values()]
    current = json.loads(package.read_file(root, manifests[0]))["version"]
    major, minor, patch = current.split(".")
    version = f"{major}.{minor}.{int(patch) + 1}"
    for relative in (*manifests, *MARKETPLACES):
        text = package.read_file(root, relative).decode("utf-8")
        (root / relative).write_text(text.replace(f'"version": "{current}"', f'"version": "{version}"'), encoding="utf-8")
    package.sync(root)
    package.check(root)
    return version


if __name__ == "__main__":
    request = urllib.request.Request(PAGE, headers={"user-agent": "openorange-integrations-ci"})
    with urllib.request.urlopen(request, timeout=30) as response:
        version = update(package.ROOT, response.read().decode("utf-8"))
    print(f"live guide: {version or 'unchanged'}")
