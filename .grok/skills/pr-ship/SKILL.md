---
name: pr-ship
description: >-
  End-to-end ship workflow: review diff, run tests, write conventional commits,
  push branch, create GitHub PR with gh. Use for /pr-ship, open a PR, ship this,
  create pull request, ready for review.
when-to-use: >-
  /pr-ship, open PR, create pull request, ship it, ready for review, gh pr create
argument-hint: "[optional PR title or goal]"
compatibility: Requires git + GitHub CLI (gh) authenticated.
metadata:
  author: productivity-pack
  short-description: Review → tests → gh pr create
---

# PR Ship

Take current work from "done locally" to **open PR on GitHub**, with review + tests.

## Preconditions

Check before mutating remote state:

```bash
git rev-parse --is-inside-work-tree
git status -sb
git remote -v
command -v gh && gh auth status
```

If `gh` is missing or unauthenticated, stop with install/login instructions — do not invent a PR URL.

## Phase 1 — Scope the change

1. `git status` + `git diff` + `git diff --staged` + `git log --oneline -10`
2. Identify:
   - Goal (from user arg or commit messages / branch name)
   - Risk areas (auth, migrations, public API)
   - Out-of-scope dirty files (leave them unstaged or warn)
3. Prefer current branch if already feature-named; else create:

```bash
git checkout -b <type>/<short-slug>
```

Types: `fix`, `feat`, `chore`, `docs`, `refactor`, `test`.

**Never** force-push, amend published commits, or push to `main`/`master` unless the user explicitly demands it.

## Phase 2 — Self-review (mandatory)

Produce a short review before tests:

### Must check

- Correctness vs stated goal
- Edge cases / error paths
- Security (secrets, injection, path traversal)
- API / schema compatibility
- Tests added or updated for behavior change
- No debug leftovers, no unrelated refactors

### Output

```markdown
## Review
- Summary: …
- Risks: …
- Test plan: …
- Not in scope: …
```

If critical issues found, **fix them** (or ask) before shipping.

## Phase 3 — Tests / verification

Pick the lightest command that proves the change:

| Signal | Command examples |
|--------|------------------|
| JS/TS | `npm test`, `pnpm test`, `npx tsc --noEmit` |
| Rust | `cargo test -p <crate>`, `cargo check -p <crate>` |
| Go | `go test ./...` |
| Python | `pytest`, `ruff check` |
| Mixed | project scripts in package.json / Makefile / justfile |

Rules:

- Prefer package-scoped tests over full monorepo.
- If tests fail, fix or document blockers — **do not open a PR claiming green**.
- If no tests exist, run the best static check available and say so.

## Phase 4 — Commit

Only if there are uncommitted changes the user intends to ship:

1. Stage **relevant** files only (`git add <paths>` — not blind `git add .` if junk present).
2. Commit with HEREDOC message:

```bash
git commit -m "$(cat <<'EOF'
type(scope): short summary

Why / impact in 1–3 lines.
EOF
)"
```

3. Use conventional commits. Never invent co-authors or AI trailer spam unless repo requires it.

## Phase 5 — Push + PR

```bash
git push -u origin HEAD
```

Create PR:

```bash
gh pr create --title "<title>" --body "$(cat <<'EOF'
## Summary
- …

## Test plan
- [ ] …
- [ ] …

## Notes
…
EOF
)"
```

If a PR already exists for the branch: `gh pr view` / `gh pr comment` with update notes instead of duplicating.

Return the **PR URL** clearly.

## Phase 6 — Report

```markdown
## Shipped
- Branch: …
- Commits: …
- Tests: <command> → pass/fail
- PR: <url>

## Review highlights
…
```

## Safety rails

| Action | Policy |
|--------|--------|
| `git push --force` | Forbidden unless user explicit |
| Secrets in diff | Block ship; scrub first |
| Empty PR (no commits ahead) | Don't create; explain |
| User said "don't push" | Stop after local commit/review |
| Multi-package monorepo | Scope tests to touched packages |

## Anti-patterns

- Opening PR without reading the full diff
- "LGTM" with zero tests when tests exist
- Giant unrelated file dumps
- Titles like "updates" / "fix stuff"
