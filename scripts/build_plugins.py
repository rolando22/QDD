#!/usr/bin/env python3
"""Flatten the QDD Sky source tree into an installable, multi-runtime plugin.

The source is grouped by use case (`workflows/`, `capabilities/<group>/`,
`optional/<group>/`). Every runtime that consumes these skills wants a flat
skills directory, exactly as `INSTALL.md` describes for a manual install. This
script performs that same flattening deterministically so CI can publish the
result instead of asking an agent to copy files by hand.

The output root *is* the core plugin. Codex resolves its catalog from a cloned
repository root and OpenCode loads a package entry point from one, so every
runtime manifest sits side by side over one shared `skills/` directory. Optional
packages are self-contained plugins under `optional/`, reachable through the
catalogs by path.

    build/
    ├── .claude-plugin/{plugin.json,marketplace.json}
    ├── .agents/plugins/marketplace.json # Codex catalog for `marketplace add`
    ├── .codex-plugin/plugin.json
    ├── .opencode/plugins/<name>.js
    ├── package.json                     # OpenCode git install entry point
    ├── skills/
    │   ├── <skill-name>/                # flat, container directories dropped
    │   └── _qdd-docs/                   # sibling of the skill packages, so
    │                                    # `../_qdd-docs/...` resolves
    ├── agents/<agent-name>.md
    ├── hooks/, config/
    └── optional/<plugin>/               # same shape, one skill each

Usage:
    scripts/build_plugins.py [--version X.Y.Z] [--out build] [--no-marketplace]
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = Path(__file__).resolve().parent / "plugin-catalog.json"

# `- Argument hint: `<exact hint>`` is the portable declaration defined by
# INSTALL.md. The value inside the backticks is copied literally; it is never
# inferred from prose, examples, or filenames.
ARGUMENT_HINT_RE = re.compile(r"^- Argument hint: `(.+)`\s*$", re.MULTILINE)

# Relative reference from `<skill>/agent/<name>/AGENT.md` back into the owner
# skill's `references/`. Flattening moves the agent to `<plugin>/agents/<name>.md`,
# so these must be rewritten or they resolve to nothing at runtime.
AGENT_REF_RE = re.compile(r"`\.\./\.\./references/([^`]+)`")

# A skill reaching a sibling package or the shared documentation tree. Both only
# resolve when the whole closure ships inside the same flat skills directory.
CROSS_PACKAGE_RE = re.compile(r"`\.\./(sky-[a-z0-9-]+)/([^`\s]+)(?:\s[^`]*)?`")
QDD_DOCS_RE = re.compile(r"`\.\./_qdd-docs/([^`\s]+)(?:\s[^`]*)?`")

# The packaged auditors declare `mode: read-only`. Claude plugin agents have no
# `mode` field, so read-only is expressed as an explicit tool allow-list.
# `permissionMode`, `hooks`, and `mcpServers` are rejected for plugin agents.
AGENT_TOOLS = "Read, Grep, Glob"
AGENT_DISALLOWED_TOOLS = "Write, Edit, Bash"

SKIP_NAMES = {"__pycache__", ".DS_Store", ".pytest_cache"}

# All three point at the same flattened `skills/` directory. Adding a runtime is
# a manifest, not a second build — but only add one whose schema has been read
# from that tool's own documentation or exercised against its CLI.
RUNTIMES = ("claude", "codex", "opencode")


class BuildError(Exception):
    """A packaging invariant was violated; the build must not publish."""


@dataclass
class PluginSpec:
    name: str
    description: str
    display_name: str
    include: list[str]
    keywords: list[str] = field(default_factory=list)
    agents: bool = False
    hooks: bool = False
    docs: bool = False

    @property
    def is_core(self) -> bool:
        return self.docs


@dataclass
class Report:
    skills: list[str] = field(default_factory=list)
    agents: list[str] = field(default_factory=list)
    argument_hints: dict[str, str] = field(default_factory=dict)
    codex_metadata: dict[str, bool] = field(default_factory=dict)
    docs_files: int = 0


# --------------------------------------------------------------------------
# frontmatter helpers
# --------------------------------------------------------------------------


def split_frontmatter(text: str) -> tuple[list[str], str]:
    """Return (frontmatter lines, body) without reserializing the YAML.

    Rewriting frontmatter through a YAML round-trip would reorder keys and
    requote values. Every declared skill frontmatter field is a public contract,
    so lines are preserved verbatim and only new ones are inserted.
    """
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        raise BuildError("missing frontmatter opening delimiter")
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            return lines[1:index], "\n".join(lines[index + 1 :])
    raise BuildError("unterminated frontmatter")


def yaml_double_quote(value: str) -> str:
    """Quote a scalar so YAML parses it back to exactly `value`.

    Declared hints include values that are themselves quoted, such as
    `'<log/error/servicio/trace_id>'`. Emitted as a plain scalar, YAML would
    strip those quotes and the installed hint would no longer be the declared
    one.
    """
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def parse_yaml_double_quoted(raw: str) -> str:
    """Inverse of `yaml_double_quote`, used for read-back verification."""
    if not (raw.startswith('"') and raw.endswith('"') and len(raw) >= 2):
        raise BuildError(f"expected a double-quoted scalar, got: {raw}")
    return raw[1:-1].replace('\\"', '"').replace("\\\\", "\\")


def declared_argument_hint(body: str) -> str | None:
    """Return the single declared invocation hint, or None when absent."""
    matches = ARGUMENT_HINT_RE.findall(body)
    if not matches:
        return None
    if len(set(matches)) > 1:
        raise BuildError(f"conflicting Argument hint declarations: {matches}")
    return matches[0]


# --------------------------------------------------------------------------
# skills
# --------------------------------------------------------------------------


def copy_tree(src: Path, dest: Path) -> None:
    """Copy a directory, preserving permissions and skipping build residue."""
    shutil.copytree(
        src,
        dest,
        symlinks=True,
        ignore=shutil.ignore_patterns(*SKIP_NAMES),
        dirs_exist_ok=True,
    )


def install_skill(src: Path, skills_dir: Path, report: Report) -> None:
    """Copy one complete skill package into the flat skills directory."""
    name = src.name
    dest = skills_dir / name
    if dest.exists():
        raise BuildError(f"flat skill name collision: {name}")
    copy_tree(src, dest)

    # `agent/` (singular) holds the portable AGENT.md contract, materialized
    # separately as a native agent. It is not a skill asset.
    shutil.rmtree(dest / "agent", ignore_errors=True)

    # `agents/openai.yaml` is Codex runtime metadata. Since every runtime reads
    # the same tree here, it travels with the package; INSTALL.md states the
    # other runtimes ignore it.
    openai_yaml = dest / "agents" / "openai.yaml"
    if openai_yaml.exists():
        report.codex_metadata[name] = _allows_implicit_invocation(openai_yaml)

    materialize_argument_hint(dest / "SKILL.md", name, report)
    report.skills.append(name)


def _allows_implicit_invocation(openai_yaml: Path) -> bool:
    """Read back the Codex implicit-invocation policy without a YAML dependency."""
    for line in openai_yaml.read_text(encoding="utf-8").split("\n"):
        if line.strip().startswith("allow_implicit_invocation:"):
            return line.split(":", 1)[1].strip().lower() == "true"
    raise BuildError(f"{openai_yaml} declares no allow_implicit_invocation policy")


def materialize_argument_hint(skill_md: Path, name: str, report: Report) -> None:
    """Copy a declared invocation hint into frontmatter, literally.

    The published root is shared by every runtime, so the hint is materialized
    once. Runtimes that do not read `argument-hint` ignore the field; the
    portable declaration also stays in the skill body for them.
    """
    frontmatter, body = split_frontmatter(skill_md.read_text(encoding="utf-8"))
    hint = declared_argument_hint(body)
    if hint is None:
        return
    if any(line.startswith("argument-hint:") for line in frontmatter):
        raise BuildError(f"{name}: source already declares argument-hint in frontmatter")

    frontmatter.append(f"argument-hint: {yaml_double_quote(hint)}")
    skill_md.write_text(
        "---\n" + "\n".join(frontmatter) + "\n---\n" + body, encoding="utf-8"
    )

    read_back = verify_argument_hint(skill_md)
    if read_back != hint:
        raise BuildError(f"{name}: argument-hint round-trip changed {hint!r} -> {read_back!r}")
    report.argument_hints[name] = read_back


def verify_argument_hint(skill_md: Path) -> str:
    """Read the materialized hint back off disk, as INSTALL.md requires."""
    frontmatter, _ = split_frontmatter(skill_md.read_text(encoding="utf-8"))
    for line in frontmatter:
        if line.startswith("argument-hint:"):
            return parse_yaml_double_quoted(line.split(":", 1)[1].strip())
    raise BuildError(f"{skill_md}: argument-hint was not written back")


def verify_closure(skills_dir: Path, plugin_name: str) -> None:
    """Fail when a packaged skill points outside its own plugin.

    Flattening only works because every relative reference resolves against a
    sibling in the same directory. A plugin that ships part of a closure would
    install cleanly and then break at the moment the reference is followed.
    """
    for skill_md in sorted(skills_dir.glob("*/SKILL.md")):
        text = skill_md.read_text(encoding="utf-8")
        for dependency, resource in CROSS_PACKAGE_RE.findall(text):
            if not (skills_dir / dependency / resource).exists():
                raise BuildError(
                    f"{plugin_name}/{skill_md.parent.name}: reference to "
                    f"{dependency}/{resource} is outside the plugin closure"
                )
        for resource in QDD_DOCS_RE.findall(text):
            if not (skills_dir / "_qdd-docs" / resource).exists():
                raise BuildError(
                    f"{plugin_name}/{skill_md.parent.name}: reference to "
                    f"_qdd-docs/{resource} is not packaged"
                )


# --------------------------------------------------------------------------
# agents and hooks
# --------------------------------------------------------------------------


def install_agent(agent_md: Path, agents_dir: Path, report: Report) -> None:
    """Convert one `agent/<name>/AGENT.md` contract into a native agent file."""
    owner_skill = agent_md.parents[2].name
    frontmatter, body = split_frontmatter(agent_md.read_text(encoding="utf-8"))

    fields: dict[str, str] = {}
    for line in frontmatter:
        if ":" in line and not line.startswith(" "):
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip()

    if fields.get("mode") != "read-only":
        raise BuildError(f"{agent_md}: expected `mode: read-only`, got {fields.get('mode')!r}")
    if "name" not in fields or "description" not in fields:
        raise BuildError(f"{agent_md}: missing name or description")

    # Contract names use snake_case; agent files and @-mentions use kebab-case.
    name = fields["name"].replace("_", "-")

    # The contract's `../../references/x.md` is relative to its source location.
    # After flattening it must point at the owner skill inside the plugin.
    rewritten = AGENT_REF_RE.sub(
        rf"`${{CLAUDE_PLUGIN_ROOT}}/skills/{owner_skill}/references/\1`", body
    )
    if "../../references/" in rewritten:
        raise BuildError(f"{agent_md}: unrewritten relative reference remains")

    agents_dir.mkdir(parents=True, exist_ok=True)
    (agents_dir / f"{name}.md").write_text(
        "---\n"
        f"name: {name}\n"
        f"description: {fields['description']}\n"
        f"tools: {AGENT_TOOLS}\n"
        f"disallowedTools: {AGENT_DISALLOWED_TOOLS}\n"
        "---\n"
        f"{rewritten}",
        encoding="utf-8",
    )
    report.agents.append(name)


def write_hooks(plugin_dir: Path) -> None:
    """Bootstrap `.sky-ai/` on session start.

    There is no post-install hook, so first-run state is done from
    `SessionStart`. User-owned configuration and memory are preserved; only the
    QDD-managed memory source and index are refreshed when packaged content
    changes. Retrieval performs the same refresh on runtimes without this hook.
    """
    hooks_dir = plugin_dir / "hooks"
    hooks_dir.mkdir(parents=True, exist_ok=True)
    (hooks_dir / "hooks.json").write_text(
        json.dumps(
            {
                "hooks": {
                    "SessionStart": [
                        {
                            "hooks": [
                                {
                                    "type": "command",
                                    "command": '"${CLAUDE_PLUGIN_ROOT}"/hooks/bootstrap-sky-ai.sh',
                                }
                            ]
                        }
                    ]
                }
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    script = hooks_dir / "bootstrap-sky-ai.sh"
    script.write_text(
        """#!/usr/bin/env bash
# Seed the workspace QDD Sky configuration and managed memory. Existing config,
# preferences, and user memory are preserved. Only the two named QDD files are
# managed.
set -euo pipefail

workspace="${CLAUDE_PROJECT_DIR:-$PWD}"
plugin_root="${CLAUDE_PLUGIN_ROOT:?CLAUDE_PLUGIN_ROOT is not set}"

mkdir -p "$workspace/.sky-ai/memory"
[ -f "$workspace/.sky-ai/qdd.env" ] \\
  || cp "$plugin_root/config/qdd.env.defaults" "$workspace/.sky-ai/qdd.env"
[ -f "$workspace/.sky-ai/preferences.md" ] \\
  || cp "$plugin_root/config/preferences.md" "$workspace/.sky-ai/preferences.md"

for memory_name in qdd-sky.md qdd-sky.index.json; do
  memory_source="$plugin_root/skills/_qdd-docs/memory/$memory_name"
  memory_target="$workspace/.sky-ai/memory/$memory_name"
  if ! cmp -s "$memory_source" "$memory_target"; then
    cp "$memory_source" "$memory_target"
  fi
done
""",
        encoding="utf-8",
    )
    script.chmod(0o755)


# --------------------------------------------------------------------------
# runtime manifests
# --------------------------------------------------------------------------


def base_manifest(spec: PluginSpec, version: str, catalog: dict) -> dict:
    return {
        "name": spec.name,
        "description": spec.description,
        "version": version,
        "author": catalog["author"],
        "homepage": catalog["homepage"],
        "repository": catalog["repository"],
        "keywords": spec.keywords,
    }


def interface_block(spec: PluginSpec, catalog: dict) -> dict:
    return {
        "displayName": spec.display_name,
        "shortDescription": spec.description,
        "developerName": catalog["author"]["name"],
        "category": "Developer Tools",
        "capabilities": ["Interactive", "Read", "Write"],
        "websiteURL": catalog["homepage"],
    }


def write_runtime_manifests(plugin_dir: Path, spec: PluginSpec, version: str,
                            catalog: dict) -> None:
    """Emit one thin manifest per runtime over the shared `skills/` directory."""

    def dump(path: Path, payload: dict) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )

    # Claude discovers `skills/`, `agents/`, and `hooks/` by convention.
    dump(plugin_dir / ".claude-plugin" / "plugin.json", base_manifest(spec, version, catalog))

    # Codex resolves skills through an explicit manifest field rather than by
    # scanning a conventional directory.
    codex = base_manifest(spec, version, catalog)
    codex["skills"] = "./skills/"
    codex["interface"] = interface_block(spec, catalog)
    dump(plugin_dir / ".codex-plugin" / "plugin.json", codex)

    write_opencode(plugin_dir, spec, version, catalog)


def write_opencode(plugin_dir: Path, spec: PluginSpec, version: str,
                   catalog: dict) -> None:
    """Emit the OpenCode entry point.

    OpenCode installs a git-backed package and loads `main`, so the plugin
    registers the bundled skills directory through OpenCode's `config` hook
    rather than expecting the user to edit `skills.paths` by hand.
    """
    (plugin_dir / "package.json").write_text(
        json.dumps(
            {
                "name": spec.name,
                "version": version,
                "description": spec.description,
                "type": "module",
                "main": f".opencode/plugins/{spec.name}.js",
                "license": "UNLICENSED",
                "private": True,
                "repository": catalog["repository"],
                "keywords": spec.keywords,
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )

    plugin_js = plugin_dir / ".opencode" / "plugins" / f"{spec.name}.js"
    plugin_js.parent.mkdir(parents=True, exist_ok=True)
    identifier = "".join(part.capitalize() for part in spec.name.split("-")) + "Plugin"
    plugin_js.write_text(
        f"""/**
 * {spec.display_name} plugin for OpenCode.
 *
 * Registers the bundled flat skills directory in the live config so OpenCode
 * discovers the skills without symlinks or a manual `skills.paths` edit.
 *
 * Generated by scripts/build_plugins.py. Do not edit by hand.
 */

import path from 'path';
import {{ fileURLToPath }} from 'url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const skillsDir = path.resolve(__dirname, '../../skills');

export const {identifier} = async () => ({{
  config: async (config) => {{
    config.skills = config.skills || {{}};
    config.skills.paths = config.skills.paths || [];
    if (!config.skills.paths.includes(skillsDir)) {{
      config.skills.paths.push(skillsDir);
    }}
  }},
}});

export default {identifier};
""",
        encoding="utf-8",
    )


# --------------------------------------------------------------------------
# plugin assembly
# --------------------------------------------------------------------------


def resolve_include(pattern: str) -> list[Path]:
    """Expand one catalog include pattern into skill package directories."""
    matches = sorted(p for p in ROOT.glob(pattern) if (p / "SKILL.md").is_file())
    if not matches:
        raise BuildError(f"include pattern matched no skill package: {pattern}")
    return matches


def build_plugin(spec: PluginSpec, version: str, catalog: dict, out: Path) -> Report:
    # The core plugin is the output root itself, because Codex resolves its
    # catalog from a cloned repository root and OpenCode loads `main` from one.
    plugin_dir = out if spec.is_core else out / "optional" / spec.name
    skills_dir = plugin_dir / "skills"
    skills_dir.mkdir(parents=True)

    report = Report()
    sources = [src for pattern in spec.include for src in resolve_include(pattern)]
    for src in sources:
        install_skill(src, skills_dir, report)

    if spec.agents:
        for src in sources:
            for agent_md in sorted((src / "agent").glob("*/AGENT.md")):
                install_agent(agent_md, plugin_dir / "agents", report)

    if spec.docs:
        # Skills resolve these through `../_qdd-docs/...`, so the tree must be a
        # sibling of the skill packages, i.e. inside `skills/`.
        docs_dir = skills_dir / "_qdd-docs"
        for name in ("knowledge-source", "standards", "memory"):
            copy_tree(ROOT / "docs" / name, docs_dir / name)
        report.docs_files = sum(1 for p in docs_dir.rglob("*") if p.is_file())
        stray = list(docs_dir.rglob("SKILL.md"))
        if stray:
            raise BuildError(f"documentation tree contains a SKILL.md: {stray}")

        config_dir = plugin_dir / "config"
        config_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / ".env.defaults", config_dir / "qdd.env.defaults")
        shutil.copy2(ROOT / "templates" / "preferences.md", config_dir / "preferences.md")

    if spec.hooks:
        write_hooks(plugin_dir)

    verify_closure(skills_dir, spec.name)
    write_runtime_manifests(plugin_dir, spec, version, catalog)
    return report


def write_marketplace(out: Path, specs: list[PluginSpec], version: str,
                      catalog: dict) -> None:
    """Emit one marketplace catalog per runtime that has the concept.

    Both make the published branch directly installable without registering
    anything upstream. The core plugin's source is the marketplace root;
    optional packages are subdirectories.
    """
    write_claude_marketplace(out, specs, version, catalog)
    write_codex_marketplace(out, specs)


def write_claude_marketplace(out: Path, specs: list[PluginSpec], version: str,
                             catalog: dict) -> None:
    marketplace = {
        "name": "qdd-sky",
        "owner": catalog["author"],
        "metadata": {"description": "QDD Sky delivery plugins.", "version": version},
        "plugins": [
            {
                "name": spec.name,
                "description": spec.description,
                "version": version,
                "source": "./" if spec.is_core else f"./optional/{spec.name}",
            }
            for spec in specs
        ],
    }
    target = out / ".claude-plugin"
    target.mkdir(parents=True, exist_ok=True)
    (target / "marketplace.json").write_text(
        json.dumps(marketplace, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


def write_codex_marketplace(out: Path, specs: list[PluginSpec]) -> None:
    """Emit the Codex catalog, so `codex plugin marketplace add` reaches the branch.

    `source: local` resolves a path relative to the marketplace root, which is
    what this is — the catalog ships inside the same tree as the plugins. The
    `url` source type would make Codex clone the root instead.

    `authentication` accepts only `ON_INSTALL` or `ON_USE`; the skills take
    credentials from the runtime or an MCP when they actually run, never at
    install time.
    """
    marketplace = {
        "name": "qdd-sky",
        "interface": {"displayName": "QDD Sky"},
        "plugins": [
            {
                "name": spec.name,
                "source": {
                    "source": "local",
                    "path": "./" if spec.is_core else f"./optional/{spec.name}",
                },
                "policy": {"installation": "AVAILABLE", "authentication": "ON_USE"},
                "category": "Developer Tools",
            }
            for spec in specs
        ],
    }
    target = out / ".agents" / "plugins"
    target.mkdir(parents=True, exist_ok=True)
    (target / "marketplace.json").write_text(
        json.dumps(marketplace, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


# --------------------------------------------------------------------------
# entry point
# --------------------------------------------------------------------------


def load_catalog() -> tuple[dict, list[PluginSpec]]:
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    specs = [PluginSpec(**entry) for entry in catalog["plugins"]]

    cores = [spec for spec in specs if spec.is_core]
    if len(cores) != 1:
        raise BuildError(f"expected exactly one core plugin, found {len(cores)}")

    # An optional group that no plugin claims would silently stop being
    # installable, so fail the build instead of publishing a partial catalog.
    claimed = {pattern for spec in specs for pattern in spec.include}
    for group in sorted(p for p in (ROOT / "optional").iterdir() if p.is_dir()):
        if f"optional/{group.name}/*" not in claimed:
            raise BuildError(f"optional/{group.name} is not claimed by any plugin")
    return catalog, specs


def detect_version() -> str:
    try:
        tag = subprocess.run(
            ["git", "-C", str(ROOT), "describe", "--tags", "--abbrev=0"],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "0.0.0-dev"
    return tag.lstrip("v") or "0.0.0-dev"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", default=None, help="semver stamped into every manifest")
    parser.add_argument("--out", default=str(ROOT / "build"), type=Path)
    parser.add_argument("--no-marketplace", action="store_true",
                        help="skip the Claude and Codex marketplace catalogs")
    args = parser.parse_args(argv)

    version = args.version or detect_version()
    out = Path(args.out).resolve()

    try:
        catalog, specs = load_catalog()
        if out.exists():
            shutil.rmtree(out)
        out.mkdir(parents=True)
        for spec in specs:
            summarize(spec, build_plugin(spec, version, catalog, out))
        if not args.no_marketplace:
            write_marketplace(out, specs, version, catalog)
    except BuildError as error:
        print(f"build failed: {error}", file=sys.stderr)
        return 1

    print(f"\nbuilt version {version} for {', '.join(RUNTIMES)} into {out}")
    return 0


def summarize(spec: PluginSpec, report: Report) -> None:
    location = "." if spec.is_core else f"optional/{spec.name}"
    print(f"{location}: {len(report.skills)} skills", end="")
    if report.agents:
        print(f", {len(report.agents)} agents ({', '.join(report.agents)})", end="")
    if report.argument_hints:
        print(f", {len(report.argument_hints)} argument hints", end="")
    if report.codex_metadata:
        implicit = sum(1 for allowed in report.codex_metadata.values() if allowed)
        print(f", {len(report.codex_metadata)} openai.yaml ({implicit} implicit)", end="")
    if report.docs_files:
        print(f", {report.docs_files} doc files", end="")
    print()


if __name__ == "__main__":
    raise SystemExit(main())
