#!/usr/bin/env python3
"""One-off v5 mechanical fixes over original/*.md (idempotent)."""
import re
from pathlib import Path

ORIGINAL = Path(__file__).resolve().parents[1] / "original"
SCRATCH = "the repo's `docs/` or the session scratchpad"
REPLACEMENTS = [
    (re.compile(r'C:/Users/[^/"`]+/\.gemini/config/skills/'), "../"),
    (re.compile(r"\$(?:\\r|\x0d)ightarrow\$"), "->"),
    (re.compile(r"Lint, typecheck, and test suite pass\."), "Lint, typecheck, and targeted tests for the changed code pass."),
    (re.compile(r"\*\*Tests\*\*: unit \+ integration tests"), "**Tests**: targeted tests for the changed code"),
    (re.compile(r"the `performance-optimizer` subagent"), "a write subagent"),
    (re.compile(r"`<Artifact Directory Path>/security-audit/<repo-name>/run-<N>` or `~/security-audit-skill/<repo-name>/run-<N>`"),
     SCRATCH + " (`security-audit/<repo-name>/run-<N>`)"),
    (re.compile(r"`<Artifact Directory Path>`"), SCRATCH),
    (re.compile(r" Codex reminder/chat automation uses its automation tools rather than application cron code\."), ""),
]

def main():
    for path in sorted(ORIGINAL.rglob("*.md")):
        text = path.read_bytes().decode("utf-8")
        new = text
        for pattern, repl in REPLACEMENTS:
            new = pattern.sub(repl, new)
        if new != text:
            path.write_bytes(new.encode("utf-8"))
            print("fixed", path.relative_to(ORIGINAL))

if __name__ == "__main__":
    main()
