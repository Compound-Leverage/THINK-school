#!/usr/bin/env python3
"""Static release checks for THINK School marketplaces and local documentation."""
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote

import yaml

ROOT = Path(__file__).resolve().parents[1]
errors = []
package_versions = {}
def require(condition, message):
    if not condition:
        errors.append(message)

# Marketplace-listing name -> plugin.json identity, for cases where the two are
# intentionally different. proposal-team's plugin.json identity was renamed to
# avoid an Anthropic directory name-collision ("too close to" an existing
# connector/publisher); the marketplace listing name and Plugins/ folder stay
# "proposal-team" so install commands, docs, and paths are unaffected.
PACKAGE_NAME_OVERRIDES = {
    "proposal-team": "proposal-team",
    "capture-team": "capture-team",
}

# Capture keeps its originally submitted name (capture-team) on both platforms;
# only proposal-team differs, on Claude only (name collision); OpenAI keeps proposal-team.
CLAUDE_IDENTITY_OVERRIDES = {"proposal-team": "compound-leverage-proposal-team"}

for manifest, platform, metadata in [
    (".claude-plugin/marketplace.json", "claude", ".claude-plugin/plugin.json"),
    (".agents/plugins/marketplace.json", "openai", ".codex-plugin/plugin.json"),
]:
    file = ROOT / manifest
    try:
        data = json.loads(file.read_text(encoding="utf-8"))
        plugins = data["plugins"]
    except (OSError, ValueError, KeyError) as exc:
        errors.append(f"{manifest}: cannot read marketplace: {exc}")
        continue
    # The Claude listing keeps the short folder names; the OpenAI/Codex listing must use the
    # package identity from plugin.json or a clean Codex install cannot resolve the package.
    FOLDER_OF = {v: k for k, v in PACKAGE_NAME_OVERRIDES.items()}
    expected_names = sorted(PACKAGE_NAME_OVERRIDES.values() if platform == "openai" else PACKAGE_NAME_OVERRIDES.keys())
    names = [p.get("name") for p in plugins]
    require(sorted(names) == expected_names, f"{manifest}: expected Capture and Proposal only, listed as {expected_names}")
    for plugin in plugins:
        listed = plugin.get("name", "")
        name = FOLDER_OF.get(listed, listed) if platform == "openai" else listed
        source = plugin.get("source", "")
        if isinstance(source, dict):
            source = source.get("path", "")
        require(isinstance(source, str) and source.startswith("./"), f"{manifest}: invalid source for {name}")
        if not isinstance(source, str) or not source.startswith("./"):
            continue
        expected = f"./Plugins/{name}/{platform}"
        require(source.rstrip("/") == expected, f"{manifest}: {name} points to {source}, expected {expected}")
        package = ROOT / source
        require(package.is_dir(), f"{manifest}: missing package {source}")
        meta = package / metadata
        try:
            details = json.loads(meta.read_text(encoding="utf-8"))
            expected_identity = PACKAGE_NAME_OVERRIDES.get(name, name)
            if platform == "claude" and name in CLAUDE_IDENTITY_OVERRIDES:
                expected_identity = CLAUDE_IDENTITY_OVERRIDES[name]
            require(details.get("name") == expected_identity, f"{meta}: name mismatch")
            if platform == "openai":
                require(listed == details.get("name"), f"{manifest}: listing name {listed} != package identity {details.get('name')}")
            version = details.get("version")
            require(isinstance(version, str) and bool(version), f"{meta}: missing version")
            package_versions[(name, platform)] = version
            if platform == "claude":
                # Claude Code's plugin.json schema does not recognize these directory-only
                # fields; the native validator reports each as an unknown field. They are
                # kept out of the shipped manifest so `claude plugin validate` is warning-free.
                for unsupported in ("icon", "privacyPolicyUrl", "termsOfServiceUrl",
                                    "supportUrl", "documentationUrl"):
                    require(unsupported not in details,
                            f"{meta}: unsupported directory-only field {unsupported!r} must not ship in the Claude manifest")
                # The icon asset still ships inside the plugin root for the directory to read.
                icon_file = (package / ".claude-plugin" / "icon.png").resolve()
                require(icon_file.is_relative_to(package.resolve()) and icon_file.is_file(),
                        f"{meta}: missing in-root icon: .claude-plugin/icon.png")
                require(not (package / "assets/think-school.png").exists(), f"{meta}: obsolete Claude icon")
            else:
                policy = plugin.get("policy", {})
                require(bool(policy.get("authentication")),
                        f"{manifest}: {name} missing policy.authentication")
                for field in ("skills",):
                    value = details.get(field, "")
                    require(isinstance(value, str) and value.startswith("./") and ".." not in Path(value).parts,
                            f"{meta}: unsafe {field} path: {value}")
                    if isinstance(value, str) and value.startswith("./"):
                        target = (package / value).resolve()
                        require(target.is_relative_to(package.resolve()) and target.is_dir(),
                                f"{meta}: missing in-root {field}: {value}")
                interface = details.get("interface", {})
                require(isinstance(interface, dict), f"{meta}: missing interface object")
                if isinstance(interface, dict):
                    for field, limit in (
                        ("displayName", 30),
                        ("shortDescription", 30),
                        ("longDescription", 4000),
                        ("developerName", 80),
                    ):
                        value = interface.get(field, "")
                        require(isinstance(value, str) and bool(value.strip()),
                                f"{meta}: missing interface.{field}")
                        if isinstance(value, str):
                            require(len(value) <= limit,
                                    f"{meta}: interface.{field} exceeds {limit} characters")
                    short_description = interface.get("shortDescription", "")
                    if isinstance(short_description, str):
                        require("\n" not in short_description and "\r" not in short_description,
                                f"{meta}: interface.shortDescription must fit on one line")
                for field in ("composerIcon", "logo"):
                    value = interface.get(field, "") if isinstance(interface, dict) else ""
                    require(isinstance(value, str) and value.startswith("./") and ".." not in Path(value).parts,
                            f"{meta}: unsafe {field} path: {value}")
                    if isinstance(value, str) and value.startswith("./"):
                        target = (package / value).resolve()
                        require(target.is_relative_to(package.resolve()) and target.is_file(),
                                f"{meta}: missing in-root {field}: {value}")
        except (OSError, ValueError) as exc:
            errors.append(f"{meta}: invalid plugin metadata: {exc}")
        require(any(package.rglob("SKILL.md")), f"{package}: no SKILL.md")
        for skill in package.rglob("SKILL.md"):
            skill_content = skill.read_text(encoding="utf-8")
            require("Shipley" not in skill_content,
                    f"{skill}: contains unnecessary third-party branding: Shipley")
        forbidden_runtime_content = {
            "https://www.compoundleverage.com/content.md": "dynamic external instruction index",
            "https://www.compoundleverage.com/managed-teams-plans/": "undisclosed promotional offer",
            "https://www.skool.com/": "undisclosed third-party promotion",
            "https://www.shipleywins.com/": "external third-party reference",
        }
        for skill in package.rglob("SKILL.md"):
            skill_content = skill.read_text(encoding="utf-8")
            for forbidden, reason in forbidden_runtime_content.items():
                require(forbidden not in skill_content,
                        f"{skill}: contains {reason}: {forbidden}")

# Each team release is one cross-platform capability release. Provider review timing
# may differ, but package versions and declared capabilities may not drift.
for team in ("capture-team", "proposal-team"):
    claude_version = package_versions.get((team, "claude"))
    openai_version = package_versions.get((team, "openai"))
    require(claude_version == openai_version,
            f"{team}: Claude version {claude_version!r} != OpenAI version {openai_version!r}")

    contract_path = ROOT / "Plugins" / team / "_source" / "capabilities.yaml"
    try:
        contract = yaml.safe_load(contract_path.read_text(encoding="utf-8"))
        capabilities = contract["capabilities"]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        errors.append(f"{contract_path}: invalid capability contract: {exc}")
        continue
    ids = [item.get("id") for item in capabilities if isinstance(item, dict)]
    require(len(ids) == len(set(ids)) and all(ids), f"{contract_path}: capability ids must be unique")
    for capability in capabilities:
        capability_id = capability.get("id", "<missing>")
        for platform in ("claude", "openai"):
            evidence = capability.get(platform, {})
            rel = evidence.get("path", "") if isinstance(evidence, dict) else ""
            marker = evidence.get("marker", "") if isinstance(evidence, dict) else ""
            target = ROOT / "Plugins" / team / platform / rel
            require(bool(rel) and bool(marker),
                    f"{contract_path}: {capability_id} missing {platform} evidence")
            if target.is_file() and marker:
                require(marker in target.read_text(encoding="utf-8"),
                        f"{target}: missing {capability_id} marker {marker!r}")
            else:
                require(False, f"{target}: missing capability evidence file")

try:
    claude_marketplace_version = json.loads(
        (ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8")
    )["metadata"]["version"]
    released_versions = {v for v in package_versions.values() if v}
    require(released_versions == {claude_marketplace_version},
            f"marketplace/package versions differ: {sorted(released_versions)} vs {claude_marketplace_version}")
except (OSError, ValueError, KeyError, TypeError) as exc:
    errors.append(f".claude-plugin/marketplace.json: invalid metadata.version: {exc}")

require(not (ROOT / "Archive").exists(), "Archive/ must remain on legacy-archive branch")

# Validate links in the actively maintained navigation and quickstart docs.
docs = [
    "README.md", "Marketplaces/README.md", "Plugins/README.md",
    "Docs/repo-map.md", "Docs/quickstart-capture.md",
    "Docs/quickstart-proposal.md", "Docs/plugin-validation.md",
    "Docs/distribution-and-release.md",
    "Docs/samples/capture-brief.md", "Docs/samples/proposal-discovery-brief.md",
]
pattern = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)")
for name in docs:
    file = ROOT / name
    if not file.is_file():
        errors.append(f"missing documentation: {name}")
        continue
    content = file.read_text(encoding="utf-8")
    for raw in pattern.findall(content):
        target = raw.split("#", 1)[0].strip().split(" ", 1)[0]
        if not target or target.startswith(("https://", "http://", "mailto:", "/")):
            continue
        dest = (file.parent / unquote(target)).resolve()
        require(dest.is_relative_to(ROOT) and dest.exists(), f"{name}: broken link {raw}")

if errors:
    print("FAIL: " + str(len(errors)) + " release checks")
    for error in errors:
        print(" - " + error)
    sys.exit(1)
print("PASS: marketplace manifests, package metadata, skill files, and key documentation links")
