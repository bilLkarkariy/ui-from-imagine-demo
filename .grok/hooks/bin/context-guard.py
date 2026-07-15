#!/usr/bin/env python3
"""PreToolUse context-guard — block high-bloat tool calls.

Fail-open on parse errors. Explicit deny only when confidence is high.

Blocks (shell):
  - recursive grep / rgrep (OOM risk)
  - find without -maxdepth (or with huge depth) over broad roots
  - tree / ls -R over large trees
  - cat/less/head/tail of clearly huge or vendor paths
  - git log/diff without pathspec dumping entire history on monorepos (soft)

Blocks (file tools):
  - read of known vendor/binary bulk paths when path looks unbounded
  - list_dir / glob patterns that are pathless **/* on monorepo roots

Protocol: JSON envelope on stdin; deny with decision JSON + exit 2.
Run: context-guard.py --self-test
"""

from __future__ import annotations

import json
import re
import sys
from typing import Any

# --- shell heuristics -------------------------------------------------------

SHELL_TOOLS = {
    "Bash",
    "bash",
    "Shell",
    "shell",
    "run_terminal_command",
    "run_terminal_cmd",
    "terminal_command",
}

READ_TOOLS = {
    "Read",
    "read",
    "read_file",
    "ReadFile",
}

LIST_TOOLS = {
    "ListDir",
    "list_dir",
    "Glob",
    "glob",
    "list_files",
}

GREP_TOOLS = {
    "Grep",
    "grep",
    "search_tool",  # only if abused without path — handled lightly
}

# Path segments that almost never belong in agent context dumps.
# Require a path-ish boundary so we don't trip on `cargo build`.
VENDOR_PATH_RE = re.compile(
    r"(?:^|[\s'\"=`])("
    r"node_modules|"
    r"target/(?:debug|release)|"
    r"\.git/objects|"
    r"\.next|"
    r"Pods|"
    r"\.cache|"
    r"vendor/|"
    r"dist/"
    r")",
    re.I,
)

HUGE_EXT = re.compile(
    r"\.(min\.js|map|wasm|pack|idx|bin|so|dylib|dll|a|o|zip|tar|gz|7z|iso|dmg|mp4|mov|pdf)$",
    re.I,
)

# recursive grep short flags
SHORT_RECURSIVE = re.compile(r"-[A-Za-z]*[rR]")
FIND_MAXDEPTH = re.compile(r"-maxdepth\b")
FIND_DEPTH_NUM = re.compile(r"-maxdepth\s+(\d+)")

DENY_PREFIX = "context-guard: "


def deny(reason: str) -> None:
    msg = DENY_PREFIX + reason
    print(
        json.dumps(
            {
                "decision": "deny",
                "reason": msg,
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": msg,
                },
            }
        )
    )
    print(msg, file=sys.stderr)
    sys.exit(2)


def allow() -> None:
    sys.exit(0)


def tool_name(envelope: dict[str, Any]) -> str:
    for k in ("tool_name", "toolName", "tool", "name"):
        v = envelope.get(k)
        if isinstance(v, str) and v:
            return v
    # nested
    ti = envelope.get("toolInput") or envelope.get("tool_input") or {}
    if isinstance(ti, dict):
        for k in ("tool_name", "name"):
            v = ti.get(k)
            if isinstance(v, str) and v:
                return v
    return ""


def tool_input(envelope: dict[str, Any]) -> dict[str, Any]:
    ti = envelope.get("toolInput") or envelope.get("tool_input") or {}
    return ti if isinstance(ti, dict) else {}


def basename(cmd: str) -> str:
    return cmd.rsplit("/", 1)[-1]


def shell_command(ti: dict[str, Any]) -> str | None:
    for k in ("command", "cmd", "script"):
        v = ti.get(k)
        if isinstance(v, str) and v.strip():
            return v
    return None


def check_shell(cmd: str) -> str | None:
    """Return deny reason or None."""
    c = cmd.strip()
    low = c.lower()

    # --- recursive grep -----------------------------------------------------
    # cheap path: rgrep or grep with -r/-R/--recursive not as operand
    if re.search(r"(^|[;&|]\s*)(rgrep)\b", c):
        return (
            "recursive grep (rgrep) bloated the context. "
            "Use the dedicated Grep/search tool (ripgrep) with a path scope."
        )
    # grep -r / --recursive (avoid matching grep -e -r pattern as false positive poorly)
    if re.search(r"\b(e?grep|fgrep)\b", c) and (
        re.search(r"\s--recursive\b", c)
        or re.search(r"\s--dereference-recursive\b", c)
        or re.search(r"\s-[A-Za-z]*[rR][A-Za-z]*\s", c + " ")
    ):
        # allow grep -e -r file  when -r is clearly the pattern after -e handled poorly;
        # still block common recursive forms
        if not re.search(r"\bgrep\s+-e\s+-r\b", c):
            return (
                "recursive grep can OOM agents on large repos. "
                "Use the dedicated search tool with a directory path."
            )

    # --- find without maxdepth ----------------------------------------------
    if re.search(r"(^|[;&|]\s*)find\b", c):
        # allow find with -maxdepth 0-4, or find of a single file-ish path with -name only narrow
        if not FIND_MAXDEPTH.search(c):
            # allow: find PATH -name '*.rs' -print | head  (still heavy) — require maxdepth
            return (
                "unbounded `find` bloated context. "
                "Add `-maxdepth 3` (or lower) and a narrow path, or use list_dir / glob tools."
            )
        m = FIND_DEPTH_NUM.search(c)
        if m and int(m.group(1)) > 6:
            return (
                f"`find -maxdepth {m.group(1)}` is too deep for agent context. "
                "Use maxdepth ≤ 4 and a narrower path."
            )

    # --- tree / ls -R -------------------------------------------------------
    if re.search(r"(^|[;&|]\s*)tree\b", c):
        if not re.search(r"(-L\s*[1-3]|--depth\s*[1-3])", c):
            return (
                "`tree` without -L 1..3 dumps huge listings. "
                "Use `tree -L 2 <subdir>` or list_dir."
            )
    if re.search(r"\bls\s+(-[a-zA-Z]*R|[a-zA-Z]*R)", c) or re.search(
        r"\bls\s+--recursive\b", c
    ):
        return (
            "`ls -R` walks the whole tree. Use list_dir or `ls` on a specific directory."
        )

    # --- cat vendor / huge files --------------------------------------------
    if re.search(r"(^|[;&|]\s*)(cat|less|more|tail|head|bat|hexdump|xxd)\b", c):
        if VENDOR_PATH_RE.search(c):
            return (
                "reading vendor/build/git-object paths via shell dumps noise. "
                "Use targeted read_file on source files only."
            )
        if HUGE_EXT.search(c):
            return (
                "reading binary/minified/archive files bloated the context. "
                "Prefer source files or specialized tools."
            )
        # cat without path limit of many files: cat src/**/*
        if "**" in c or re.search(r"\bcat\s+[^\n]*\*", c):
            if "node_modules" in low or "target/" in low:
                return "glob-cat over build/vendor trees is blocked."

    # --- git log explosion --------------------------------------------------
    if re.search(r"\bgit\s+log\b", c) and not re.search(
        r"(-n\s*\d+|--max-count=\d+|-n\d+)", c
    ):
        if not re.search(r"\b(-p|--stat|--oneline)\b", c):
            # bare git log can be huge
            return (
                "unbounded `git log` — add `-n 20` (and prefer `--oneline`). "
                "Scope with a path if possible."
            )
        if re.search(r"\bgit\s+log\b.*(-p|--patch)", c) and not re.search(
            r"(-n\s*\d+|--max-count=\d+)", c
        ):
            return "unbounded `git log -p` is blocked. Use `-n 15` and a pathspec."

    # --- rg without path on monorepo roots (soft) ---------------------------
    if re.search(r"(^|[;&|]\s*)(rg|ripgrep)\b", c):
        # block rg over / or $HOME
        if re.search(r"\s/\s*$|\s/\s", c) or re.search(r"\s~(/|\s|$)", c):
            return "ripgrep over `/` or `~` is blocked. Pass a project subdirectory."

    return None


def check_read(ti: dict[str, Any]) -> str | None:
    path = (
        ti.get("path")
        or ti.get("target_file")
        or ti.get("file_path")
        or ti.get("file")
        or ""
    )
    if not isinstance(path, str) or not path:
        return None
    if VENDOR_PATH_RE.search(path):
        return (
            f"reading `{path}` looks like vendor/build bulk. "
            "Read specific source files instead of build artifacts."
        )
    if HUGE_EXT.search(path):
        return (
            f"reading `{path}` (binary/minified) bloated context. "
            "Use source maps / source files."
        )
    # very large offset-less read of lockfiles is ok actually — lockfiles can be large
    # but package-lock full read is painful; warn only for yarn.lock/package-lock without limit
    base = path.rsplit("/", 1)[-1]
    if base in {
        "package-lock.json",
        "yarn.lock",
        "pnpm-lock.yaml",
        "Cargo.lock",
        "poetry.lock",
        "composer.lock",
    }:
        # allow if offset/limit present
        if not ti.get("offset") and not ti.get("limit"):
            return (
                f"full read of `{base}` is huge. "
                "Search for a package name with Grep, or read with offset/limit."
            )
    return None


def check_list(ti: dict[str, Any]) -> str | None:
    path = ti.get("path") or ti.get("target_directory") or ti.get("directory") or ""
    glob_pat = ti.get("glob") or ti.get("pattern") or ti.get("glob_pattern") or ""
    if isinstance(glob_pat, str):
        if glob_pat in {"**/*", "**", "*", "**/**"} and (
            not path or path in {".", "./", ""}
        ):
            return (
                "unscoped recursive glob `**/*` at repo root bloated context. "
                "Use a subdirectory or a tighter pattern (e.g. `src/**/*.ts`)."
            )
    if isinstance(path, str) and VENDOR_PATH_RE.search(path):
        return f"listing `{path}` is blocked (vendor/build). Narrow to source dirs."
    return None


def check_grep_tool(ti: dict[str, Any]) -> str | None:
    """Block pathological greps if obvious."""
    path = ti.get("path") or ti.get("directory") or ""
    pattern = ti.get("pattern") or ti.get("regex") or ""
    if isinstance(path, str) and path in {"/", "~", "$HOME"}:
        return "Grep path `/` or home is blocked. Scope to the project."
    if isinstance(pattern, str) and pattern in {".*", ".+", "^", ""}:
        if not path or path in {".", "./"}:
            return (
                "over-broad Grep pattern without path scope. "
                "Use a specific pattern and a subdirectory."
            )
    return None


def evaluate(envelope: dict[str, Any]) -> str | None:
    name = tool_name(envelope)
    ti = tool_input(envelope)

    if name in SHELL_TOOLS or name.endswith("Bash"):
        cmd = shell_command(ti)
        if cmd:
            return check_shell(cmd)

    if name in READ_TOOLS or "read_file" in name.lower():
        return check_read(ti)

    if name in LIST_TOOLS or "list_dir" in name.lower() or name.lower() == "glob":
        return check_list(ti)

    if name in GREP_TOOLS or name.lower() in {"grep", "search"}:
        return check_grep_tool(ti)

    # Unknown tools: allow
    return None


# --- self-test --------------------------------------------------------------

SELF_TEST: list[tuple[dict[str, Any], bool]] = [
    (
        {
            "tool_name": "run_terminal_command",
            "tool_input": {"command": "grep -r TODO ."},
        },
        True,
    ),
    (
        {
            "tool_name": "Bash",
            "tool_input": {"command": "grep -n TODO src/main.rs"},
        },
        False,
    ),
    (
        {
            "tool_name": "run_terminal_command",
            "tool_input": {"command": "find . -name '*.rs'"},
        },
        True,
    ),
    (
        {
            "tool_name": "run_terminal_command",
            "tool_input": {"command": "find src -maxdepth 2 -name '*.rs'"},
        },
        False,
    ),
    (
        {
            "tool_name": "run_terminal_command",
            "tool_input": {"command": "ls -R"},
        },
        True,
    ),
    (
        {
            "tool_name": "run_terminal_command",
            "tool_input": {"command": "tree"},
        },
        True,
    ),
    (
        {
            "tool_name": "run_terminal_command",
            "tool_input": {"command": "tree -L 2 src"},
        },
        False,
    ),
    (
        {
            "tool_name": "run_terminal_command",
            "tool_input": {"command": "cat node_modules/react/index.js"},
        },
        True,
    ),
    (
        {
            "tool_name": "run_terminal_command",
            "tool_input": {"command": "git log"},
        },
        True,
    ),
    (
        {
            "tool_name": "run_terminal_command",
            "tool_input": {"command": "git log -n 10 --oneline"},
        },
        False,
    ),
    (
        {
            "tool_name": "read_file",
            "tool_input": {"target_file": "node_modules/foo/index.js"},
        },
        True,
    ),
    (
        {
            "tool_name": "read_file",
            "tool_input": {"target_file": "src/app.ts"},
        },
        False,
    ),
    (
        {
            "tool_name": "read_file",
            "tool_input": {"target_file": "package-lock.json"},
        },
        True,
    ),
    (
        {
            "tool_name": "Glob",
            "tool_input": {"glob": "**/*"},
        },
        True,
    ),
    (
        {
            "tool_name": "Glob",
            "tool_input": {"glob": "src/**/*.ts"},
        },
        False,
    ),
]


def self_test() -> int:
    fails = 0
    for env, want_deny in SELF_TEST:
        reason = evaluate(env)
        got = reason is not None
        if got != want_deny:
            fails += 1
            print(f"FAIL: {env!r}\n  got deny={got} reason={reason!r} want_deny={want_deny}")
    total = len(SELF_TEST)
    print(f"{total - fails}/{total} passed")
    return 1 if fails else 0


def main() -> None:
    if "--self-test" in sys.argv[1:]:
        sys.exit(self_test())
    try:
        envelope = json.load(sys.stdin)
    except (ValueError, OSError):
        allow()
    if not isinstance(envelope, dict):
        allow()
    reason = evaluate(envelope)
    if reason:
        deny(reason)
    allow()


if __name__ == "__main__":
    main()
