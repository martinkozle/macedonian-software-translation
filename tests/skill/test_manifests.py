"""The manifests of the plugin: .claude-plugin/ for Claude Code, plugin.json for the other agents."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).parents[2]
SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"

# The schema allows no others.
FIELDS = {
    "$schema",
    "name",
    "version",
    "description",
    "author",
    "homepage",
    "repository",
    "license",
    "keywords",
    "extensions",
}
AUTHOR_FIELDS = {"name", "email", "url"}


def _read(path: str) -> dict[str, object]:
    manifest: object = json.loads((ROOT / path).read_text(encoding="utf-8"))
    assert isinstance(manifest, dict)
    return {str(name): value for name, value in manifest.items()}


def test_open_manifest_has_only_known_fields() -> None:
    manifest = _read("plugin.json")
    assert manifest["$schema"] == SCHEMA
    assert manifest.keys() <= FIELDS
    author = manifest["author"]
    assert isinstance(author, dict)
    assert author.keys() <= AUTHOR_FIELDS


def test_manifests_agree() -> None:
    manifest = _read("plugin.json")
    del manifest["$schema"]
    assert manifest == _read(".claude-plugin/plugin.json")
