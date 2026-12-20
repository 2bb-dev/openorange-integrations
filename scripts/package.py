#!/usr/bin/env python3
"""Build self-contained host packages from the shared usage guides."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]
HOSTS = {
    "claude": ("plugins/openorange", ".claude-plugin/plugin.json", ".mcp.json", "http",
               "https://app.openorange.ai/mcp"),
    "openai": ("packages/openai/openorange-connect", "plugin.json", "mcp.json", "streamable-http",
               "https://app.openorange.ai/mcp/openorange-usage"),
    "grok-bot": ("packages/grok-bot/openorange-grok-bot", ".cursor-plugin/plugin.json", "mcp.json", "http",
                 "https://app.openorange.ai/mcp"),
}
# Grok Bot offers sign-in only for plugin servers placed on Cursor's service, and signs in as this public
# client ID, which the app names "Grok Bot or Cursor", as Cursor's editor signs in with it too. It asks for the
# conversation scopes only: without them Cursor asks for every scope the server lists, and the connections ones
# need an account, so no trial.
CONNECTION = {"grok-bot": {"placement": "server",
                           "auth": {"CLIENT_ID": "openorange-grok-bot", "scopes": ["agents:read", "agents:chat"]}}}
# Grok Bot reads Cursor's plugin format, and the Cursor marketplace lists this plugin for both: Cursor's editor from
# 3.13.0, the version Cursor's own server-placed plugins ask for.
CLIENTS = {"grok-bot": {"cursor": "3.13.0", "grokbot": "0.49.0", "sand": "0.49.0"}}
# Cursor's format also loads rules, skills and variables named in a manifest, so the package declares these fields only.
CURSOR_MANIFEST = {"name", "displayName", "version", "minClientVersions", "description", "author", "homepage", "repository",
                   "license", "keywords", "category", "logo", "mcpServers"}
# Where people write to OpenOrange about these packages: the support team's address, never a person's own inbox.
SUPPORT_EMAIL = "support@openorange.ai"
CURSOR_OWNER = {"name": "OpenOrange", "email": SUPPORT_EMAIL}
SHARED = {
    "README.md": "usage/README.md",
    "LICENSE": "LICENSE",
    "assets/openorange.svg": "assets/openorange.svg",
    "skills/openorange/SKILL.md": "usage/SKILL.md",
    "skills/openorange/references/mcp.md": "usage/references/mcp.md",
    "skills/openorange/references/cli.md": "usage/references/cli.md",
}
# A host's own files from the repository's: the ChatGPT/Codex card logo, the ring on charcoal.
HOST_FILES = {"openai": {"assets/openorange-logo-512.png": "assets/openorange-logo-512.png"}}
# Buzz Desktop installs this folder from the repository as it is, so nothing here generates or builds it: its manifest,
# one self-contained plugin.js and a README. Buzz refuses a manifest with any other key, updates an installed plugin by
# its id, and shows the person the computer access it asks for at install: starting `oo acp` (an agent answering while
# Buzz Desktop is open) and `oo buzz hosted` (setting up an always-on one), nothing else.
BUZZ = "packages/buzz/openorange-buzz"
BUZZ_FILES = ("manifest.json", "plugin.js", "README.md")
BUZZ_MANIFEST = {"id", "name", "apiVersion", "description", "discovery", "host"}
BUZZ_HOST = {"processes": [{"id": "oo", "program": "oo", "args": ["acp"]},
                           {"id": "oo-buzz", "program": "oo", "args": ["buzz", "hosted"]}]}
SOURCE_FILES = {
    "README.md", "LICENSE", ".gitignore", ".claude-plugin/marketplace.json", ".cursor-plugin/marketplace.json",
    "assets/openorange.svg", "assets/openorange-icon-1024.png", "assets/openorange-logo-512.png", "usage/README.md", "usage/SKILL.md", "usage/references/mcp.md",
    "usage/references/cli.md", "usage/agent-guide.json", "scripts/package.py", "scripts/live_tools.py", "tests/test_package.py",
    "tests/test_buzz_plugin.mjs", "tests/acp_stub.mjs", "tests/hosted_stub.mjs", ".github/workflows/ci.yml",
}
# How an agent stays in touch with its Sunport comes from one source in the Layer
# (packages/billing/src/contracts/agent-guide.ts). Its guideJson() export is vendored
# here, with a `layer` field naming the commit it came from; sync writes its Markdown
# into the marked block of each guide doc, and check fails when a block is stale.
GUIDE = "usage/agent-guide.json"
GUIDE_DOCS = ("usage/SKILL.md", "usage/references/mcp.md")
GUIDE_START = "<!-- agent-guide:start: generated from usage/agent-guide.json by scripts/package.py sync -->"
GUIDE_END = "<!-- agent-guide:end -->"


def read_file(root, relative):
    path = root / relative
    for part in (path, *path.parents):
        if part == root:
            break
        if part.is_symlink():
            raise ValueError(f"Symlink is not permitted: {relative}")
    if not path.is_file() or not path.resolve().is_relative_to(root.resolve()):
        raise ValueError(f"Missing or uncontained file: {relative}")
    return path.read_bytes()


def package_files(root, host):
    folder, manifest_name, mcp_name, *_ = HOSTS[host]
    names = sorted({*SHARED, *HOST_FILES.get(host, {}), manifest_name, mcp_name})
    package = root / folder
    actual = {str(p.relative_to(package)) for p in package.rglob("*") if p.is_file() or p.is_symlink()}
    if actual != set(names):
        raise ValueError(f"Unexpected or missing package files: {host}")
    return {name: read_file(root, f"{folder}/{name}") for name in names}


def guide_markdown(root):
    guide = json.loads(read_file(root, GUIDE))
    if not isinstance(guide.get("layer"), str) or not guide["layer"].strip():
        raise ValueError("Agent guide must name the Layer commit it came from")
    markdown = guide.get("markdown")
    lines = markdown.splitlines() if isinstance(markdown, str) else []
    ways = [f"{index}. {way['when']}: {way['how']}" for index, way in enumerate(guide.get("stayInTouch") or [], 1)]
    rules = [f"- {rule}" for rule in guide.get("rules") or []]
    if not ways or not rules or any(line not in lines for line in ways + rules):
        raise ValueError("Agent guide Markdown differs from its ways and rules")
    return markdown


def with_guide(root, relative, markdown):
    text = read_file(root, relative).decode("utf-8")
    if text.count(GUIDE_START) != 1 or text.count(GUIDE_END) != 1 or text.index(GUIDE_END) < text.index(GUIDE_START):
        raise ValueError(f"Agent guide markers are missing: {relative}")
    start, end = text.index(GUIDE_START), text.index(GUIDE_END) + len(GUIDE_END)
    return text, text[:start] + f"{GUIDE_START}\n{markdown}{GUIDE_END}" + text[end:]


def sync(root):
    markdown = guide_markdown(root)
    for relative in GUIDE_DOCS:
        path = root / relative
        path.write_text(with_guide(root, relative, markdown)[1], encoding="utf-8")
    for host, (folder, *_) in HOSTS.items():
        for destination, source in {**SHARED, **HOST_FILES.get(host, {})}.items():
            data = read_file(root, source)
            path = root / folder / destination
            if path.is_symlink() or any(p.is_symlink() for p in path.parents if p.is_relative_to(root) and p != root):
                raise ValueError("Cannot synchronize through a symlink")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)


def check(root):
    markdown = guide_markdown(root)
    for relative in GUIDE_DOCS:
        current, generated = with_guide(root, relative, markdown)
        if current != generated:
            raise ValueError(f"Agent guide is stale: {relative}; run sync")
    expected = set(SOURCE_FILES)
    versions = set()
    for host, (folder, manifest_name, mcp_name, transport, endpoint) in HOSTS.items():
        files = package_files(root, host)
        expected.update(f"{folder}/{name}" for name in files)
        for destination, source in {**SHARED, **HOST_FILES.get(host, {})}.items():
            if files[destination] != read_file(root, source):
                raise ValueError(f"Usage guides differ: {host}/{destination}; run sync")
        manifest = json.loads(files[manifest_name])
        if manifest.get("name") != Path(folder).name:
            raise ValueError(f"Unexpected plugin identity: {host}")
        if not re.fullmatch(r"\d+\.\d+\.\d+", manifest["version"]):
            raise ValueError("Version must be semantic")
        versions.add(manifest["version"])
        if manifest["author"]["name"] != "OpenOrange" or manifest["author"]["email"] != SUPPORT_EMAIL:
            raise ValueError("Unexpected publisher")
        components = {key: manifest[key] for key in ("hooks", "commands", "agents", "apps", "mcpServers") if key in manifest}
        if components != ({"mcpServers": f"./{mcp_name}"} if host in CLIENTS else {}):
            raise ValueError("Unexpected executable component or app binding")
        if host in CLIENTS and manifest.get("minClientVersions") != CLIENTS[host]:
            raise ValueError(f"{host} package must be listed only in its apps, from their minimum versions")
        if host in CLIENTS and (set(manifest) != CURSOR_MANIFEST or manifest["logo"] != "assets/openorange.svg"):
            raise ValueError(f"Unexpected {host} manifest field or logo")
        config = json.loads(files[mcp_name])
        server = config.get("mcpServers", {}).get("openorange")
        expected_server = {"type": transport, "url": endpoint, **CONNECTION.get(host, {})}
        if (set(config.get("mcpServers", {})) != {"openorange"} or server != expected_server
                or (host in CLIENTS and set(config) != {"mcpServers"})):
            raise ValueError("Only the public OpenOrange MCP connection is permitted")
        if host == "openai":
            extension = manifest["extensions"]["com.openai"]
            if extension.get("apps") is not None:
                raise ValueError("Public package cannot include an app binding")
            interface = extension["interface"]
            for field in ("composerIcon", "logo"):
                if str(interface.get(field, "")).removeprefix("./") not in files:
                    raise ValueError(f"{field} must name a file in the package")
            if len(interface["shortDescription"]) > 30:
                raise ValueError("Subtitle is too long")
            prompts = interface["defaultPrompt"]
            if len(prompts) > 3 or any(not p.strip() or len(p) > 128 or "\n" in p for p in prompts):
                raise ValueError("Invalid starter prompts")
    if len(versions) != 1:
        raise ValueError("Host versions differ")
    marketplace = json.loads(read_file(root, ".claude-plugin/marketplace.json"))
    entries = marketplace["plugins"]
    if len(entries) != 1 or entries[0]["name"] != "openorange" or entries[0]["source"] != "./plugins/openorange":
        raise ValueError("Marketplace must use the contained OpenOrange package")
    if entries[0]["version"] not in versions or marketplace["metadata"]["version"] not in versions:
        raise ValueError("Marketplace version differs")
    cursor = json.loads(read_file(root, ".cursor-plugin/marketplace.json"))
    # Entry fields merge into the plugin, so an entry may add nothing beyond its description.
    entries = [{key: value for key, value in entry.items() if key != "description"} for entry in cursor["plugins"]]
    listed = [{"name": Path(HOSTS[host][0]).name, "source": HOSTS[host][0], "minClientVersions": clients}
              for host, clients in CLIENTS.items()]
    if (set(cursor) != {"name", "owner", "metadata", "plugins"} or cursor["name"] != "openorange" or cursor["owner"] != CURSOR_OWNER
            or set(cursor["metadata"]) != {"description", "version"} or entries != listed):
        raise ValueError("Cursor marketplace must use the contained Grok Bot package")
    if cursor["metadata"]["version"] not in versions:
        raise ValueError("Cursor marketplace version differs")
    buzz = json.loads(read_file(root, f"{BUZZ}/manifest.json"))
    if (not set(buzz) <= BUZZ_MANIFEST or buzz.get("id") != "openorange.agents" or buzz.get("apiVersion") != 1
            or buzz.get("host") != BUZZ_HOST):
        raise ValueError("Buzz plugin must keep its id, the manifest keys Buzz accepts and only oo acp and oo buzz hosted")
    expected.update(f"{BUZZ}/{name}" for name in BUZZ_FILES)
    actual = set()
    for path in root.rglob("*"):
        relative = path.relative_to(root)
        if relative.parts[0] in (".git", "dist") or "__pycache__" in relative.parts:
            continue
        if path.is_symlink():
            raise ValueError(f"Repository symlink is not permitted: {relative}")
        if path.is_file():
            actual.add(str(relative))
    if actual != expected:
        raise ValueError(f"Repository inventory differs: {sorted(actual ^ expected)}")
    for relative in expected:
        read_file(root, relative)


def build(root, output):
    check(root)
    output.mkdir(parents=True, exist_ok=True)
    sums = []
    for host, (_, manifest_name, *_) in HOSTS.items():
        files = package_files(root, host)
        manifest = json.loads(files[manifest_name])
        filename = f"openorange-{host}-{manifest['version']}.zip"
        archive = output / filename
        with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as bundle:
            for name, content in files.items():
                info = zipfile.ZipInfo(f"{manifest['name']}/{name}", date_time=(2026, 1, 1, 0, 0, 0))
                info.external_attr = 0o100644 << 16
                info.compress_type = zipfile.ZIP_DEFLATED
                bundle.writestr(info, content)
        sums.append(f"{hashlib.sha256(archive.read_bytes()).hexdigest()}  {filename}")
    (output / "SHA256SUMS").write_text("\n".join(sums) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("sync", "check", "build"))
    args = parser.parse_args()
    if args.command == "sync":
        sync(ROOT)
    elif args.command == "check":
        check(ROOT)
    else:
        build(ROOT, ROOT / "dist")
    print(f"{args.command}: passed")
