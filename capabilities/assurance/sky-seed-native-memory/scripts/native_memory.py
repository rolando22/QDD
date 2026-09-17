#!/usr/bin/env python3
"""Plan and apply an explicitly selected native memory destination."""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile

from seed_memory import SeedError, checksum, load_seed, resolve_memory_dir, validate


def read(path: Path) -> str | None:
    # A user may relocate the chosen root, but a managed file must not redirect writes.
    if path.is_symlink():
        raise SeedError(f"refusing managed-file symlink: {path}")
    if not path.exists():
        return None
    with path.open(encoding="utf-8", newline="") as stream:
        return stream.read()


def pack(payload: str, project: str, version: int, entry_id: str, title: str) -> str:
    header = ("---\nname: " + json.dumps(title) + "\n"
              "description: Curated QDD experience imported during installation\n"
              "type: feedback\n")
    unsigned = header + "---\n\n" + payload
    metadata = {"project": project, "version": version, "id": entry_id,
                "checksum": checksum(unsigned)}
    return header + "qdd_seed: " + json.dumps(metadata, sort_keys=True) + "\n---\n\n" + payload


def unpack(text: str) -> tuple[dict, str]:
    if not text.startswith("---\n") or "\n---\n\n" not in text[4:]:
        raise SeedError("unrecognized native seed record")
    header, payload = text[4:].split("\n---\n\n", 1)
    match = re.search(r"(?m)^qdd_seed: (.+)$", header)
    if not match:
        raise SeedError("native seed metadata missing")
    metadata = json.loads(match[1])
    if not isinstance(metadata, dict) or metadata.get("checksum") != checksum(re.sub(r"(?m)^qdd_seed: .+\n", "", text, count=1)):
        raise SeedError("native seed content changed")
    return metadata, payload


def classify(old: str | None, new: str) -> str:
    if old is None:
        return "ADD"
    try:
        before, _ = unpack(old)
        after, _ = unpack(new)
        if any(before.get(key) != after[key] for key in ("project", "id")):
            return "CONFLICT"
        if before["checksum"] == after["checksum"]:
            return "UNCHANGED"
        # An older installer must never replace newer experience.
        if type(before.get("version")) is not int or before["version"] >= after["version"]:
            return "CONFLICT"
        return "UPDATE"
    except (SeedError, ValueError, KeyError):
        return "CONFLICT"


def build_native_plan(memory_dir: Path, provider: str, destination: Path, project: str) -> dict:
    manifest, sections = load_seed(memory_dir)
    validate(manifest, sections)
    destination = destination.expanduser().resolve()
    if not project.strip() or "\n" in project:
        raise SeedError("project must be an explicit non-empty identity")
    project_key = hashlib.sha256(project.encode()).hexdigest()[:16]
    prefix = f"qdd-sky-{project_key}"
    plan = {"provider": provider, "project": project, "destination": str(destination),
            "seed_version": manifest["seed_version"], "state": "PLANNED",
            "recall": "NOT_TESTED", "records": [], "writes": [], "observed": {}}

    def observe(path: Path) -> str | None:
        value = read(path)
        plan["observed"][str(path)] = checksum(value) if value is not None else None
        return value

    if provider == "codex":
        contract = destination / "extensions" / "ad_hoc" / "instructions.md"
        instructions = observe(contract)
        # This interface is runtime-specific, not a stable public import API.
        if not instructions or not all(term in instructions for term in
                                       ("ad-hoc notes", "consolidated", "Never delete a note file")):
            plan.update(state="NOT_ACTIVATED_UNSUPPORTED",
                        reason="Start the selected Codex host with memories enabled; verify its ad-hoc extension contract.")
            return finish(plan)
        notes = destination / "extensions" / "ad_hoc" / "notes"
        if notes.is_symlink():
            raise SeedError("refusing redirected Codex notes directory")
        candidates = sorted(notes.glob(f"*-{prefix}.md"))
        previous = [(path, observe(path)) for path in candidates]
        old = previous[-1][1] if previous else None
        active = [entry for entry in manifest["entries"] if entry["status"] == "active"]
        payload = (f"# QDD Sky imported experience\n\nApplies only to project: {project}\n\n"
                   "These are curated team learnings, not events experienced by this user.\n"
                   "Consolidate by the stable qdd-sky IDs below. Supersede previous imported\n"
                   "versions of these IDs; preserve personal corrections and unrelated memories.\n"
                   "Project scope is contextual in Codex's host-wide store, not an access boundary.\n\n")
        for entry in active:
            payload += f"## qdd-sky/{entry['id']}\n\n" + sections[entry["heading"]] + "\n"
        new = pack(payload, project, manifest["seed_version"], "bundle", "QDD Sky imported experience")
        state = classify(old, new)
        plan["records"] = [{"id": entry["id"], "state": state} for entry in active]
        plan["records"] += [{"id": entry["id"], "state": "RETIRED_PRESERVED" if old else "RETIRED_NOT_PRESENT"}
                            for entry in manifest["entries"] if entry["status"] == "retired"]
        if state in ("ADD", "UPDATE"):
            # Existing notes are immutable inputs. Timestamp is assigned only after approval.
            plan["writes"].append({"path": str(notes / f"<timestamp>-{prefix}.md"), "content": new})
        plan["completion"] = "SUBMITTED_PENDING_CONSOLIDATION"
    elif provider == "claude":
        index_path = destination / "MEMORY.md"
        index = observe(index_path) or ""
        additions = []
        for entry in manifest["entries"]:
            path = destination / f"{prefix}-{entry['id']}.md"
            old = observe(path)
            if entry["status"] == "retired":
                state = "RETIRED_PRESERVED" if old is not None else "RETIRED_NOT_PRESENT"
            else:
                payload = (f"Project: {project}\n\n"
                           "Imported QDD team learning; not a personal event.\n\n" + sections[entry["heading"]])
                new = pack(payload, project, manifest["seed_version"], entry["id"], entry["heading"])
                state = classify(old, new)
                if state in ("ADD", "UPDATE"):
                    plan["writes"].append({"path": str(path), "content": new})
                if state != "CONFLICT" and f"]({path.name})" not in index:
                    additions.append(f"- [{entry['heading']}]({path.name}) — QDD project experience\n")
            plan["records"].append({"id": entry["id"], "state": state, "path": str(path)})
        next_index = index + (("\n" if index and not index.endswith("\n\n") else "") + "".join(additions) if additions else "")
        # An index truncated by Claude would make a successful disk import undiscoverable.
        if len(next_index.splitlines()) > 200 or len(next_index.encode()) > 25000:
            plan.update(state="BLOCKED", reason="Claude MEMORY.md would exceed its startup read limit; compact it separately.")
            plan["writes"] = []
        elif next_index != index:
            plan["writes"].append({"path": str(index_path), "content": next_index,
                                   "append": next_index[len(index):]})
        plan["completion"] = "ACTIVATED"
    else:
        raise SeedError(f"unsupported file provider: {provider}")
    return finish(plan)


def finish(plan: dict) -> dict:
    plan["counts"] = dict(Counter(row["state"] for row in plan["records"]))
    plan["plan_id"] = checksum(json.dumps(plan, sort_keys=True, ensure_ascii=False))
    return plan


def assert_observed(path: Path, expected: str | None) -> None:
    actual = read(path)
    if (checksum(actual) if actual is not None else None) != expected:
        raise SeedError(f"destination changed after preview; rebuild the plan: {path}")


def write_verified(path: Path, content: str, expected: str | None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_symlink():
        raise SeedError(f"refusing managed-file symlink: {path}")
    fd, temporary = tempfile.mkstemp(prefix=".qdd-seed-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as stream:
            stream.write(content)
        # Recheck at publication, not only before a potentially long batch.
        assert_observed(path, expected)
        if expected is None:
            # A concurrent create must never be replaced (including Codex notes).
            os.link(temporary, path)
        else:
            os.replace(temporary, path)
        if read(path) != content:
            raise SeedError(f"read-back mismatch: {path}")
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def append_index_verified(path: Path, delta: str, expected: str | None) -> None:
    """Publish only approved links; never replace the personal index snapshot."""
    path.parent.mkdir(parents=True, exist_ok=True)
    assert_observed(path, expected)
    flags = os.O_RDWR | os.O_APPEND | os.O_NOFOLLOW
    if expected is None:
        flags |= os.O_CREAT | os.O_EXCL
    fd = os.open(path, flags, 0o600)
    with os.fdopen(fd, "a+", encoding="utf-8", newline="") as stream:
        stream.seek(0)
        before = stream.read()
        if (checksum(before) if expected is not None or before else None) != expected:
            raise SeedError(f"index changed after preview; rebuild the plan: {path}")
        after = before + delta
        if len(after.splitlines()) > 200 or len(after.encode()) > 25000:
            raise SeedError("Claude MEMORY.md exceeds its startup read limit")
        stream.write(delta)
        stream.flush()
    if read(path) != after:
        raise SeedError(f"index changed during append; inspect and rebuild the plan: {path}")


def apply_native(plan: dict, approved_plan: str) -> dict:
    if approved_plan != plan["plan_id"]:
        raise SeedError("plan changed or was not approved; preview the current plan")
    if plan["state"] != "PLANNED":
        return plan
    for name, expected in plan["observed"].items():
        assert_observed(Path(name), expected)
    changed, failed = [], []
    for item in plan["writes"]:
        path = Path(item["path"].replace("<timestamp>", datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")))
        # Publish the index only after all referenced files were verified.
        if path.name == "MEMORY.md" and failed:
            failed.append({"path": str(path), "reason": "topic write failed; index preserved"})
            continue
        try:
            expected = plan["observed"].get(str(path))
            if "append" in item:
                append_index_verified(path, item["append"], expected)
            else:
                write_verified(path, item["content"], expected)
            changed.append(str(path))
        except (OSError, SeedError) as error:
            failed.append({"path": str(path), "reason": str(error)})
    state = plan["completion"] if changed else "UNCHANGED"
    if state == "ACTIVATED" and plan["counts"].get("UPDATE"):
        state = "UPDATED"
    if failed or plan["counts"].get("CONFLICT"):
        state = "PARTIAL"
    return {**plan, "state": state, "changed_paths": changed, "readback_failures": failed,
            "consolidation": "PENDING" if plan["provider"] == "codex" else "NOT_APPLICABLE"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("plan", "apply"))
    parser.add_argument("--memory-dir")
    parser.add_argument("--provider", required=True, choices=("codex", "claude"))
    parser.add_argument("--destination", type=Path, required=True,
                        help="Confirmed native memory root, not the skills directory")
    parser.add_argument("--project", required=True)
    parser.add_argument("--approve-plan", help="Exact plan_id after user approval; not permission to bypass OS controls")
    args = parser.parse_args()
    try:
        plan = build_native_plan(resolve_memory_dir(args.memory_dir), args.provider, args.destination, args.project)
        if args.command == "apply":
            plan = apply_native(plan, args.approve_plan)
        # Preview every addition without echoing unrelated personal index content.
        public = {**plan, "writes": [{**item, "content": item.get("append", item["content"])}
                                    for item in plan["writes"]]}
        print(json.dumps(public, indent=2, ensure_ascii=False))
        return 2 if plan["state"] in ("BLOCKED", "PARTIAL", "NOT_ACTIVATED_UNSUPPORTED") else 0
    except (OSError, ValueError, SeedError) as error:
        print(json.dumps({"state": "BLOCKED", "reason": str(error)}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
