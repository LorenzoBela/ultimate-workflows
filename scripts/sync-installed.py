#!/usr/bin/env python3
"""Guarded synchronization of reviewed workflow bundles to local installations.

Requires the private baseline manifest captured before editing. Dry run is default.
Only declared bundle files are written. Unrelated files and UI metadata are kept.
Markdown is rewritten per tool: subagent calls become that tool's own call, and
quoted `../<skill>/` script paths become absolute paths in that installation.
--prune deletes only skills listed in the manifest's `removed` list, and only
when every file there still matches the baseline.
"""
import argparse
import hashlib
import json
import os
import re
import stat
from pathlib import Path
import tempfile

ROOT = Path(__file__).resolve().parents[1]

# Source wording is Antigravity's; each entry maps it to the tool's own call.
SUBAGENT_REWRITES = {
    "claude": [
        ('`invoke_subagent(TypeName="research")`', '`Agent(subagent_type: "Explore")`'),
        ('`invoke_subagent(TypeName="verifier")`', '`Agent(subagent_type: "verifier")`'),
        ('`invoke_subagent(TypeName="self", Workspace="branch")`',
         '`Agent(subagent_type: "implementer", isolation: "worktree")`'),
        ("invoke_subagent", "Agent"),
    ],
    "gemini": [],
    "codex": [],
}
SCRIPT_PATH = re.compile(r'(?<=["`])\.\./(?=[a-z0-9][a-z0-9-]*/)')


def guard(path):
    current = Path(path).absolute()
    leaf = current
    while current.parent != current:
        if current.exists() or current.is_symlink():
            info = current.lstat()
            if current.is_symlink() or getattr(info, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0):
                raise ValueError("Symlink/reparse destination requires reconciliation")
            if current != leaf and not current.is_dir():
                raise ValueError("Destination parent is not a directory")
        current = current.parent


def digest(data):
    return hashlib.sha256(data).hexdigest()


def atomic_write(path, data):
    guard(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
        stream.write(data)
    try:
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def rewrite(label, directory, relative, data):
    if not relative.endswith(".md"):
        return data
    text = data.decode("utf-8")
    for old, new in SUBAGENT_REWRITES.get(label, []):
        text = text.replace(old, new)
    text = SCRIPT_PATH.sub(Path(directory).as_posix() + "/", text)
    return text.encode("utf-8")


def plan_sync(manifest, installations, prune=False):
    published = json.loads((ROOT / "workflow-manifest.json").read_text(encoding="utf-8"))
    changes = []
    for label, directory in installations.items():
        directory = Path(directory).resolve()
        expected = manifest["sources"][label]
        for name, bundle in published["workflows"].items():
            for relative, source_hash in bundle["files"].items():
                source = ROOT / "original" / (f"{name}.md" if relative == "SKILL.md" else relative)
                if ".." in Path(relative).parts or not source.resolve().is_relative_to((ROOT / "original").resolve()):
                    raise ValueError("Source manifest path escapes workflow sources")
                data = source.read_bytes()
                if digest(data) != source_hash:
                    raise ValueError(f"Build manifest is stale for {name}/{relative}; rebuild first")
                data = rewrite(label, directory, relative, data)
                destination = directory / name / relative
                guard(destination)
                if not destination.resolve().is_relative_to(directory):
                    raise ValueError("Destination escapes selected installation")
                key = f"{name}/{relative}"
                current = destination.read_bytes() if destination.exists() else None
                if current == data:
                    continue
                if current is not None and (key not in expected or digest(current) != expected[key]):
                    raise ValueError(f"Local customization detected: {label}/{key}; reconcile before syncing")
                # A baseline file removed during this task is also an intentional local change.
                if current is None and key in expected:
                    raise ValueError(f"Baseline file removed locally: {label}/{key}")
                changes.append((destination, data, current))
        if prune:
            changes.extend(plan_prune(label, directory, expected, published.get("removed", [])))
    return changes


def plan_prune(label, directory, expected, removed):
    changes = []
    for name in removed:
        folder = directory / name
        if name in ("", ".", "..") or "/" in name or "\\" in name or not folder.exists():
            continue
        guard(folder)
        for path in sorted(p for p in folder.rglob("*") if p.is_file()):
            guard(path)
            key = path.relative_to(directory).as_posix()
            current = path.read_bytes()
            if key not in expected or digest(current) != expected[key]:
                raise ValueError(f"Removed skill has local changes: {label}/{key}; reconcile before pruning")
            changes.append((path, None, current))
    return changes


def apply_sync(changes):
    written = []
    try:
        for path, data, old in changes:
            guard(path)
            # Recheck immediately before writing; never silently overwrite a new edit.
            current = path.read_bytes() if path.exists() else None
            if current != old:
                raise ValueError("Installation changed after preflight; rerun after reconciliation")
            if data is None:
                path.unlink()
            else:
                atomic_write(path, data)
            written.append((path, data, old))
    except Exception:
        for path, data, old in reversed(written):
            if data is None:
                if not path.exists():
                    atomic_write(path, old)
            elif path.exists() and path.read_bytes() == data:
                if old is None:
                    path.unlink()
                else:
                    atomic_write(path, old)
        raise
    for path, data, _ in written:
        if data is None:
            remove_empty_parents(path)


def remove_empty_parents(path):
    # The outermost ultimate-* ancestor is the pruned skill folder; never climb past it.
    skill = next((p for p in reversed(path.parents) if p.name.startswith("ultimate-")), None)
    parent = path.parent
    while skill is not None and parent.exists() and not any(parent.iterdir()):
        parent.rmdir()
        if parent == skill:
            break
        parent = parent.parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline-manifest", type=Path, required=True)
    parser.add_argument("--gemini-dir", type=Path)
    parser.add_argument("--claude-dir", type=Path)
    parser.add_argument("--codex-dir", type=Path)
    parser.add_argument("--prune", action="store_true", help="delete skills in the manifest's removed list")
    parser.add_argument("--list", action="store_true", help="print each planned file change")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    installations = {label: path for label, path in
                     (("gemini", args.gemini_dir), ("claude", args.claude_dir), ("codex", args.codex_dir)) if path}
    if not installations:
        parser.error("give at least one of --gemini-dir, --claude-dir, --codex-dir")
    manifest = json.loads(args.baseline_manifest.read_text(encoding="utf-8"))
    changes = plan_sync(manifest, installations, prune=args.prune)
    if args.list:
        for path, data, old in changes:
            print("delete" if data is None else "create" if old is None else "update", path)
    if args.apply:
        apply_sync(changes)
    deletions = sum(1 for _, data, _ in changes if data is None)
    print(f"{'Applied' if args.apply else 'Dry run:'} {len(changes) - deletions} owned bundle file updates, "
          f"{deletions} pruned files; unrelated files preserved.")


if __name__ == "__main__":
    main()
