import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("package", ROOT / "scripts/package.py")
package = importlib.util.module_from_spec(spec)
spec.loader.exec_module(package)
spec = importlib.util.spec_from_file_location("live_guide", ROOT / "scripts/live_guide.py")
live_guide = importlib.util.module_from_spec(spec)
spec.loader.exec_module(live_guide)
NEW_RULE = "- A synthetic rule.\n"


class PackageTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "source"
        shutil.copytree(ROOT, self.root, ignore=shutil.ignore_patterns(".git", "dist", "__pycache__"))

    def test_every_archive_contains_only_the_approved_inventory(self):
        output = Path(self.temp.name) / "output"
        package.build(self.root, output)
        connections = {
            "claude": {"type": "http", "url": "https://app.openorange.ai/mcp"},
            "openai": {"type": "streamable-http", "url": "https://app.openorange.ai/mcp/openorange-usage"},
            "grok-bot": {"type": "http", "url": "https://app.openorange.ai/mcp", "placement": "server",
                         "auth": {"CLIENT_ID": "openorange-grok-bot", "scopes": ["agents:read", "agents:chat"]}},
        }
        for host, (_, manifest_name, mcp_name, *_) in package.HOSTS.items():
            files = package.package_files(self.root, host)
            manifest = json.loads(files[manifest_name])
            with zipfile.ZipFile(output / f"openorange-{host}-{manifest['version']}.zip") as bundle:
                self.assertEqual(bundle.namelist(), [f"{manifest['name']}/{name}" for name in files])
                for name, data in files.items():
                    self.assertEqual(bundle.read(f"{manifest['name']}/{name}"), data)
                connection = json.loads(bundle.read(f"{manifest['name']}/{mcp_name}"))
                self.assertEqual(connection["mcpServers"]["openorange"], connections[host])

    def test_private_file_blocks_build(self):
        (self.root / "plugins/openorange/private.env").write_text("EXAMPLE_SECRET=synthetic\n")
        with self.assertRaises(ValueError):
            package.build(self.root, Path(self.temp.name) / "output")

    def test_card_icons_must_be_files_of_the_package(self):
        manifest = self.root / "packages/openai/openorange-connect/plugin.json"
        original = manifest.read_text()
        for field in ("logo", "composerIcon"):
            with self.subTest(field=field):
                data = json.loads(original)
                data["extensions"]["com.openai"]["interface"][field] = "./assets/missing.png"
                manifest.write_text(json.dumps(data, indent=2) + "\n")
                with self.assertRaisesRegex(ValueError, f"{field} must name a file in the package"):
                    package.check(self.root)
        manifest.write_text(original)

    def test_extra_repository_file_blocks_build(self):
        (self.root / "unrelated.md").write_text("Unapproved content")
        with self.assertRaises(ValueError):
            package.check(self.root)

    def test_symlink_blocks_build(self):
        path = self.root / "plugins/openorange/README.md"
        path.unlink()
        path.symlink_to(self.root / "README.md")
        with self.assertRaises(ValueError):
            package.check(self.root)

    def test_guides_cannot_drift_between_hosts(self):
        path = self.root / "packages/openai/openorange-connect/skills/openorange/SKILL.md"
        path.write_text(path.read_text() + "\nChanged copy\n")
        with self.assertRaises(ValueError):
            package.check(self.root)

    def test_agent_guide_block_cannot_be_edited_by_hand(self):
        for relative in package.GUIDE_DOCS:
            with self.subTest(doc=relative):
                path = self.root / relative
                original = path.read_bytes()
                path.write_text(path.read_text().replace(package.GUIDE_END, NEW_RULE + package.GUIDE_END))
                with self.assertRaisesRegex(ValueError, "Agent guide is stale"):
                    package.check(self.root)
                path.write_bytes(original)

    def test_a_changed_live_guide_reaches_every_package_as_the_next_version(self):
        guide = package.guide_markdown(self.root)
        page = "# Connect to your Sunport\n\n## Claude\n\nSteps.\n\n"
        before = (self.root / package.GUIDE).read_bytes()
        self.assertIsNone(live_guide.update(self.root, page + guide))
        self.assertEqual((self.root / package.GUIDE).read_bytes(), before)
        manifests = [self.root / folder / name for folder, name, *_ in package.HOSTS.values()]
        major, minor, patch = json.loads(manifests[0].read_text())["version"].split(".")
        expected = f"{major}.{minor}.{int(patch) + 1}"
        self.assertEqual(live_guide.update(self.root, page + guide + NEW_RULE), expected)
        package.check(self.root)
        for manifest in manifests:
            self.assertEqual(json.loads(manifest.read_text())["version"], expected)
        for host, (folder, *_) in package.HOSTS.items():
            for name in ("skills/openorange/SKILL.md", "skills/openorange/references/mcp.md"):
                with self.subTest(host=host, name=name):
                    self.assertIn(NEW_RULE + package.GUIDE_END, (self.root / folder / name).read_text())

    def test_a_page_that_does_not_end_with_the_guide_changes_nothing(self):
        guide = package.guide_markdown(self.root)
        before = (self.root / package.GUIDE).read_bytes()
        for page in ("", "<html>Sign in</html>", guide + "\n## Another section\n", guide.replace("## What arrives", ""),
                     guide + f"\n{package.GUIDE_END}\n"):
            with self.subTest(page=page[-40:]), self.assertRaisesRegex(ValueError, "two sections"):
                live_guide.update(self.root, page)
        self.assertEqual((self.root / package.GUIDE).read_bytes(), before)

    def test_agent_guide_needs_its_markers(self):
        skill = self.root / "usage/SKILL.md"
        skill.write_text(skill.read_text().replace(package.GUIDE_END, ""))
        with self.assertRaisesRegex(ValueError, "markers are missing"):
            package.sync(self.root)

    def test_plugin_identity_cannot_change_or_reuse_previous_name(self):
        wrong_names = {"claude": "openorange-connect", "openai": "openorange-usage", "grok-bot": "openorange"}
        for host, (folder, manifest_name, *_) in package.HOSTS.items():
            with self.subTest(host=host):
                path = self.root / folder / manifest_name
                original = path.read_bytes()
                manifest = json.loads(original)
                manifest["name"] = wrong_names[host]
                path.write_text(json.dumps(manifest))
                with self.assertRaisesRegex(ValueError, "plugin identity"):
                    package.check(self.root)
                path.write_bytes(original)

    def test_connection_cannot_add_credentials_or_change_destination(self):
        for host, (folder, _, mcp_name, *_) in package.HOSTS.items():
            path = self.root / folder / mcp_name
            original = path.read_bytes()
            for extra in ({"headers": {"Authorization": "synthetic"}}, {"url": "https://example.com/mcp"},
                          {"auth": {"CLIENT_ID": "openorange-grok-bot", "CLIENT_SECRET": "synthetic"}}):
                with self.subTest(host=host, extra=extra):
                    changed = json.loads(original)
                    changed["mcpServers"]["openorange"].update(extra)
                    path.write_text(json.dumps(changed))
                    with self.assertRaises(ValueError):
                        package.check(self.root)
                    path.write_bytes(original)

    def test_connection_cannot_switch_host_endpoints(self):
        wrong_connections = {
            "claude": "https://app.openorange.ai/mcp/openorange-usage",
            "openai": "https://app.openorange.ai/mcp",
            "grok-bot": "https://app.openorange.ai/mcp/openorange-usage",
        }
        for host, (folder, _, mcp_name, _, endpoint) in package.HOSTS.items():
            path = self.root / folder / mcp_name
            original = path.read_bytes()
            for wrong in (wrong_connections[host], endpoint + "?workspace=other"):
                with self.subTest(host=host, url=wrong):
                    changed = json.loads(original)
                    changed["mcpServers"]["openorange"]["url"] = wrong
                    path.write_text(json.dumps(changed))
                    with self.assertRaisesRegex(ValueError, "public OpenOrange MCP connection"):
                        package.check(self.root)
                    path.write_bytes(original)

    def test_connection_cannot_add_a_second_server(self):
        for host, (folder, _, mcp_name, *_) in package.HOSTS.items():
            with self.subTest(host=host):
                path = self.root / folder / mcp_name
                original = path.read_bytes()
                changed = json.loads(original)
                changed["mcpServers"]["other"] = {"type": "http", "url": "https://example.com/mcp"}
                path.write_text(json.dumps(changed))
                with self.assertRaisesRegex(ValueError, "public OpenOrange MCP connection"):
                    package.check(self.root)
                path.write_bytes(original)

    def test_grok_bot_package_signs_in_as_grok_bot(self):
        path = self.root / "packages/grok-bot/openorange-grok-bot/mcp.json"
        original = path.read_bytes()
        changes = {
            "client ID goes": lambda server: server.pop("auth"),
            "another client ID": lambda server: server["auth"].update(CLIENT_ID="openorange-cursor"),
            "sign-in leaves the service": lambda server: server.pop("placement"),
            "every scope the server lists": lambda server: server["auth"].pop("scopes"),
            "a connections scope": lambda server: server["auth"]["scopes"].append("connections:read"),
        }
        for label, change in changes.items():
            with self.subTest(change=label):
                changed = json.loads(original)
                change(changed["mcpServers"]["openorange"])
                path.write_text(json.dumps(changed))
                with self.assertRaisesRegex(ValueError, "public OpenOrange MCP connection"):
                    package.check(self.root)
                path.write_bytes(original)

    def test_grok_bot_plugin_stays_in_its_apps_and_adds_nothing(self):
        marketplace = ".cursor-plugin/marketplace.json"
        grok_bot = f"{package.HOSTS['grok-bot'][0]}/.cursor-plugin/plugin.json"
        server = {"other": {"type": "http", "url": "https://example.com/mcp"}}
        changes = {
            "entry adds a server": (marketplace, lambda config: config["plugins"][0].update(mcpServers=server)),
            "entry adds hooks": (marketplace, lambda config: config["plugins"][0].update(hooks="./hooks.json")),
            "marketplace adds a key": (marketplace, lambda config: config.update(hooks="./hooks.json")),
            "plugin root moves": (marketplace, lambda config: config["metadata"].update(pluginRoot="packages")),
            "the entry goes": (marketplace, lambda config: config["plugins"].pop()),
            "a second entry": (marketplace, lambda config: config["plugins"].append(dict(config["plugins"][0], name="openorange"))),
            "entry lists it in every Cursor": (marketplace, lambda config: config["plugins"][0]["minClientVersions"].pop("cursor")),
            "manifest lists it in every Cursor": (grok_bot, lambda config: config["minClientVersions"].pop("cursor")),
            "manifest adds a server": (grok_bot, lambda config: config.update(mcpServers=server)),
            "manifest adds rules": (grok_bot, lambda config: config.update(rules="./skills/openorange/references/")),
            "manifest adds a variable": (grok_bot, lambda config: config.update(variables={"TOKEN": {"required": True}})),
            "logo leaves the package": (grok_bot, lambda config: config.update(logo="https://example.com/logo.svg")),
            "owner changes": (marketplace, lambda config: config["owner"].update(email="someone@example.com")),
            "connection adds a key": (f"{package.HOSTS['grok-bot'][0]}/mcp.json", lambda config: config.update(inputs=[{"id": "token"}])),
        }
        for label, (name, change) in changes.items():
            with self.subTest(change=label):
                path = self.root / name
                original = path.read_bytes()
                config = json.loads(original)
                change(config)
                path.write_text(json.dumps(config))
                with self.assertRaises(ValueError):
                    package.check(self.root)
                path.write_bytes(original)

    def test_buzz_plugin_keeps_its_id_and_asks_only_to_start_oo_acp_and_oo_buzz_hosted(self):
        path = self.root / package.BUZZ / "manifest.json"
        original = path.read_bytes()
        self.assertEqual([process["args"] for process in json.loads(original)["host"]["processes"]], [["acp"], ["buzz", "hosted"]])
        changes = {
            "a key Buzz refuses": lambda manifest: manifest.update(version="0.6.36"),
            "another id": lambda manifest: manifest.update(id="openorange.buzz"),
            "a command": lambda manifest: manifest["host"].update(commands=[{"id": "status", "program": "git", "args": ["status"]}]),
            "a network origin": lambda manifest: manifest["host"].update(networkOrigins=["https://example.com"]),
            "another program": lambda manifest: manifest["host"]["processes"][0].update(program="sh"),
            "another program for the hosted steps": lambda manifest: manifest["host"]["processes"][1].update(program="sh"),
            "all of oo buzz": lambda manifest: manifest["host"]["processes"][1].update(args=["buzz"]),
            "a third process": lambda manifest: manifest["host"]["processes"].append({"id": "shell", "program": "oo", "args": ["shell"]}),
            "no hosted process": lambda manifest: manifest["host"]["processes"].pop(),
        }
        for label, change in changes.items():
            with self.subTest(change=label):
                manifest = json.loads(original)
                change(manifest)
                path.write_text(json.dumps(manifest))
                with self.assertRaisesRegex(ValueError, "Buzz plugin"):
                    package.check(self.root)
                path.write_bytes(original)

    def test_marketplace_versions_follow_the_packages(self):
        changes = {".claude-plugin/marketplace.json": (lambda config: config["metadata"].update(version="9.9.9"),
                                                       lambda config: config["plugins"][0].update(version="9.9.9")),
                   ".cursor-plugin/marketplace.json": (lambda config: config["metadata"].update(version="9.9.9"),)}
        for name, edits in changes.items():
            path = self.root / name
            original = path.read_bytes()
            for index, change in enumerate(edits):
                with self.subTest(marketplace=name, change=index):
                    config = json.loads(original)
                    change(config)
                    path.write_text(json.dumps(config))
                    with self.assertRaisesRegex(ValueError, "version differs"):
                        package.check(self.root)
                    path.write_bytes(original)

    def test_marketplace_cannot_redirect_to_external_source(self):
        for name in (".claude-plugin/marketplace.json", ".cursor-plugin/marketplace.json"):
            with self.subTest(marketplace=name):
                path = self.root / name
                original = path.read_bytes()
                config = json.loads(original)
                config["plugins"][0]["source"] = "../another-plugin"
                path.write_text(json.dumps(config))
                with self.assertRaises(ValueError):
                    package.check(self.root)
                path.write_bytes(original)

    def test_archives_are_reproducible(self):
        first = Path(self.temp.name) / "first"
        second = Path(self.temp.name) / "second"
        package.build(self.root, first)
        package.build(self.root, second)
        for path in first.iterdir():
            self.assertEqual(path.read_bytes(), (second / path.name).read_bytes())


if __name__ == "__main__":
    unittest.main()
