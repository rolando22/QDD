#!/usr/bin/env python3
"""Retrieve a bounded set of indexed QDD memory entries."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
import tempfile
import unicodedata
from dataclasses import dataclass
from pathlib import Path


NO_MATCH = "NO_RELEVANT_QDD_MEMORY"
MANAGED_FILES = ("qdd-sky.md", "qdd-sky.index.json")
TOKEN_RE = re.compile(r"[a-z0-9]+")
STOPWORDS = {
    "a",
    "al",
    "and",
    "con",
    "de",
    "del",
    "el",
    "en",
    "for",
    "la",
    "las",
    "los",
    "of",
    "para",
    "por",
    "que",
    "the",
    "to",
    "un",
    "una",
    "y",
}
GENERIC_TOKENS = {
    "advanced",
    "avanzo",
    "blocked",
    "bloqueado",
    "error",
    "external",
    "fallas",
    "failures",
    "logs",
    "pendiente",
    "pending",
    "request",
    "resultado",
    "result",
}


@dataclass(frozen=True)
class Section:
    group: str
    heading: str
    text: str


def normalize(value: str) -> str:
    decomposed = unicodedata.normalize("NFKD", value.casefold())
    ascii_value = "".join(char for char in decomposed if not unicodedata.combining(char))
    return " ".join(TOKEN_RE.findall(ascii_value))


def tokens(value: str) -> set[str]:
    return {token for token in normalize(value).split() if token not in STOPWORDS}


def word_count(value: str) -> int:
    return len(re.findall(r"\S+", value))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def locate_memory_dir(explicit: str | None) -> Path:
    if explicit:
        candidate = Path(explicit).expanduser().resolve()
        if all((candidate / name).is_file() for name in MANAGED_FILES):
            return candidate
        raise FileNotFoundError(f"QDD memory files are incomplete under {candidate}")

    script = Path(__file__).resolve()
    candidates = [
        script.parents[2] / "_qdd-docs" / "memory",
        script.parents[4] / "docs" / "memory",
    ]
    for candidate in candidates:
        if all((candidate / name).is_file() for name in MANAGED_FILES):
            return candidate
    rendered = ", ".join(str(candidate) for candidate in candidates)
    raise FileNotFoundError(f"QDD memory not found; checked {rendered}")


def parse_sections(markdown: str) -> dict[str, Section]:
    sections: dict[str, Section] = {}
    current_group = ""
    current_heading: str | None = None
    current_lines: list[str] = []

    def flush() -> None:
        if current_heading is None:
            return
        text = "\n".join(current_lines).strip()
        if current_heading in sections:
            raise ValueError(f"duplicate memory heading: {current_heading}")
        sections[current_heading] = Section(current_group, current_heading, text)

    for line in markdown.splitlines():
        if line.startswith("## ") and not line.startswith("### "):
            flush()
            current_heading = None
            current_lines = []
            current_group = line[3:].strip()
            continue
        if line.startswith("### "):
            flush()
            current_heading = line[4:].strip()
            current_lines = [line]
            continue
        if current_heading is not None:
            current_lines.append(line)
    flush()
    return sections


def load_index(index_path: Path, sections: dict[str, Section]) -> list[dict]:
    payload = json.loads(index_path.read_text(encoding="utf-8"))
    if payload.get("version") != 1:
        raise ValueError("unsupported QDD memory index version")
    if payload.get("source") != "qdd-sky.md":
        raise ValueError("QDD memory index must target qdd-sky.md")
    entries = payload.get("entries")
    if not isinstance(entries, list) or not entries:
        raise ValueError("QDD memory index has no entries")

    headings = [entry.get("heading") for entry in entries]
    identifiers = [entry.get("id") for entry in entries]
    if any(not isinstance(value, str) or not value for value in headings + identifiers):
        raise ValueError("every QDD memory index entry needs a non-empty id and heading")
    if len(set(headings)) != len(headings):
        raise ValueError("QDD memory index contains duplicate headings")
    if len(set(identifiers)) != len(identifiers):
        raise ValueError("QDD memory index contains duplicate ids")
    missing = sorted(set(sections) - set(headings))
    orphaned = sorted(set(headings) - set(sections))
    if missing or orphaned:
        raise ValueError(f"QDD memory index mismatch; missing={missing}, orphaned={orphaned}")
    return entries


def score_entry(entry: dict, query: str, workflow: str | None) -> int:
    query_normalized = normalize(query)
    query_tokens = tokens(query)
    score = 0

    phrases = {
        normalize(str(phrase)): str(phrase)
        for phrase in list(entry.get("keywords_es", [])) + list(entry.get("keywords_en", []))
    }
    for phrase_normalized, phrase in phrases.items():
        phrase_tokens = tokens(phrase)
        if not phrase_tokens:
            continue
        if " " in phrase_normalized:
            if phrase_normalized in query_normalized:
                score += 12
            elif len(phrase_tokens) >= 2 and phrase_tokens <= query_tokens:
                score += 8
        elif phrase_normalized in query_tokens:
            score += 2 if phrase_normalized in GENERIC_TOKENS else 5

    for domain in entry.get("domains", []):
        domain_normalized = normalize(str(domain))
        domain_tokens = tokens(str(domain))
        if " " in domain_normalized:
            if domain_normalized in query_normalized:
                score += 7
            elif len(domain_tokens) >= 2 and domain_tokens <= query_tokens:
                score += 5
        elif domain_normalized in query_tokens:
            score += 3
    if score > 0 and workflow and workflow in entry.get("workflows", []):
        score += 2
    return score


def select_sections(
    entries: list[dict],
    sections: dict[str, Section],
    query: str,
    workflow: str | None,
    max_sections: int,
    max_words: int,
) -> tuple[list[tuple[dict, Section, int]], int]:
    ranked: list[tuple[dict, Section, int]] = []
    for entry in entries:
        score = score_entry(entry, query, workflow)
        if score >= 6:
            ranked.append((entry, sections[entry["heading"]], score))
    ranked.sort(key=lambda item: (-item[2], -int(item[0].get("priority", 0)), item[0]["id"]))

    selected: list[tuple[dict, Section, int]] = []
    used_words = 0
    for item in ranked:
        section_words = word_count(item[1].text)
        if len(selected) >= max_sections:
            break
        if selected and used_words + section_words > max_words:
            continue
        if not selected and section_words > max_words:
            raise ValueError(
                f"memory entry {item[0]['id']} exceeds the {max_words}-word retrieval budget"
            )
        selected.append(item)
        used_words += section_words
    return selected, used_words


def copy_if_changed(source: Path, target: Path) -> bool:
    if target.is_file() and sha256(source) == sha256(target):
        return False
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as handle:
        temporary = Path(handle.name)
    try:
        shutil.copy2(source, temporary)
        temporary.replace(target)
    finally:
        temporary.unlink(missing_ok=True)
    return True


def sync_workspace(memory_dir: Path, workspace: str | None) -> list[str]:
    if not workspace:
        return []
    workspace_path = Path(workspace).expanduser().resolve()
    if not workspace_path.is_dir():
        raise ValueError(f"workspace does not exist or is not a directory: {workspace_path}")
    if workspace_path == Path(workspace_path.anchor):
        raise ValueError("filesystem root cannot be used as the workspace")
    target_dir = workspace_path / ".sky-ai" / "memory"
    changed = []
    for name in MANAGED_FILES:
        if copy_if_changed(memory_dir / name, target_dir / name):
            changed.append(name)
    return changed


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--query", required=True, help="3-8 non-sensitive task keywords")
    parser.add_argument("--workflow", help="owning workflow name for tie-breaking")
    parser.add_argument("--workspace", help="workspace root whose managed mirror should be synced")
    parser.add_argument("--memory-dir", help="explicit packaged/source QDD memory directory")
    parser.add_argument("--max-sections", type=int, default=3)
    parser.add_argument("--max-words", type=int, default=300)
    parser.add_argument("--metrics", action="store_true", help="write retrieval metrics to stderr")
    args = parser.parse_args()
    if not 1 <= args.max_sections <= 3:
        parser.error("--max-sections must be between 1 and 3")
    if not 50 <= args.max_words <= 300:
        parser.error("--max-words must be between 50 and 300")
    query_words = normalize(args.query).split()
    if not 3 <= len(query_words) <= 8:
        parser.error("--query must contain between 3 and 8 normalized keywords")
    return args


def main() -> int:
    args = parse_args()
    try:
        memory_dir = locate_memory_dir(args.memory_dir)
        source_path = memory_dir / "qdd-sky.md"
        sections = parse_sections(source_path.read_text(encoding="utf-8"))
        entries = load_index(memory_dir / "qdd-sky.index.json", sections)
        synced = sync_workspace(memory_dir, args.workspace)
        selected, output_words = select_sections(
            entries,
            sections,
            args.query,
            args.workflow,
            args.max_sections,
            args.max_words,
        )
    except (FileNotFoundError, OSError, ValueError, json.JSONDecodeError) as error:
        print(f"QDD_MEMORY_ERROR: {error}", file=sys.stderr)
        return 2

    if selected:
        print("\n\n".join(section.text for _, section, _ in selected))
    else:
        print(NO_MATCH)

    if args.metrics:
        source_words = word_count(source_path.read_text(encoding="utf-8"))
        metrics = {
            "matches": [entry["id"] for entry, _, _ in selected],
            "scores": {entry["id"]: score for entry, _, score in selected},
            "output_words": output_words,
            "source_words": source_words,
            "context_reduction_percent": round(
                100 * (1 - output_words / source_words), 1
            ) if source_words else 0,
            "synced": synced,
        }
        print(json.dumps(metrics, sort_keys=True), file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
