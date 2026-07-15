---
name: worktree-multi-agent
description: >-
  Orchestrate three parallel subagents in isolated git worktrees (explore /
  implement / verify) without needing dashboard Phase 4. Use for
  /worktree-multi-agent, parallel agents, multi-agent worktree, split work
  across 3 agents.
when-to-use: >-
  /worktree-multi-agent, 3 agents, parallel worktrees, multi-agent ship,
  concurrent implement+test+docs
argument-hint: "[goal for the multi-agent run]"
compatibility: Requires git repo; subagents + worktree isolation enabled.
metadata:
  author: productivity-pack
  short-description: 3 parallel worktree agents
---

# Worktree multi-agent playbook

Run **up to 3 specialized subagents in parallel**, each in its own git worktree,
then merge results carefully. This approximates Codex/Claude multi-agent without
dashboard Phase 4 (no cross-pager session survival).

Full human playbook: `~/.grok/productivity-pack/playbooks/worktree-multi-agent.md`
(or project copy under `.grok/productivity-pack/`).

## When to use

- Feature that cleanly splits into **research / implement / verify**
- Parallel tracks that would thrash the same files if shared
- User asks for multi-agent or "3 agents"

**Do not use** for tiny one-file edits — overhead is not worth it.

## Roles (default triad)

| Role | `subagent_type` | `capability_mode` | `isolation` | Job |
|------|-----------------|-------------------|-------------|-----|
| **A Explorer** | `explore` or general-purpose | `read-only` or default explore | `worktree` or `none` | Map codebase, find hotspots, write plan notes |
| **B Implementer** | `general-purpose` | `all` | **`worktree`** | Implement the feature |
| **C Verifier** | `general-purpose` | `execute` or `all` | **`worktree`** | Tests, review, edge cases |

Adjust if the user only wants two tracks.

## Orchestration steps

### 1. Freeze the goal

Restate the goal in 3–6 bullets. Define **non-overlap**:

- Which paths Agent B may edit
- What Agent C must not change (or only tests)
- Success criteria

Write a short coordination file (optional but recommended):

```text
.grok/mission/<slug>.md
```

With: goal, paths, branch names, acceptance checks.

### 2. Spawn in parallel

Use `spawn_subagent` with `background: true` for B and C (and A if long).

**Agent A — Explorer**

```text
description: "Explore auth paths"
isolation: worktree   # or none if pure read
capability_mode: read-only
prompt: |
  Goal: <goal>
  Read-only map of the codebase for this change.
  Return: key files, risks, recommended approach, test entrypoints.
  Do not edit files.
```

**Agent B — Implementer**

```text
description: "Implement feature"
isolation: worktree
capability_mode: all
prompt: |
  Goal: <goal>
  Constraints: only touch <paths>
  Follow repo conventions.
  When done: list files changed, how to test, remaining risks.
  Do not open a PR; do not push unless asked.
```

**Agent C — Verifier** (start after A returns **or** in parallel if tests are independent)

```text
description: "Verify + tests"
isolation: worktree
capability_mode: all
prompt: |
  Goal: <goal>
  Focus: tests + review of approach.
  If implementation lands in another worktree, wait instructions for path.
  Run targeted tests; report failures with repro.
```

If the tool API uses `Task` / different names in this build, map to the equivalent
subagent spawn parameters available in the session.

### 3. Monitor

- Poll with `get_command_or_subagent_output` / task output tools.
- Do **not** busy-loop shell `sleep`; use the product's wait/task tools.
- If one agent blocks on permissions, resolve or re-prompt with narrower scope.

### 4. Integrate

1. Collect worktree paths from each result.
2. Review Agent B's diff first (implementation).
3. Port or merge:
   - Prefer **cherry-pick / apply patch** from B's worktree into the main session branch
   - Or ask user to `git merge` / open PR from B's branch if the harness created one
4. Run Agent C's tests against the integrated tree (spawn resume or new verify pass).
5. Do **not** blindly merge three divergent worktrees without a human-readable plan.

### 5. Final report

```markdown
## Multi-agent result
- Goal: …
- Agent A (explore): summary + paths
- Agent B (implement): files + worktree
- Agent C (verify): tests + gaps
- Integrated into: <branch>
- Next: /pr-ship or manual merge
```

## Conflict rules

| Situation | Action |
|-----------|--------|
| A and B edit same files | Stop; reassign ownership; re-run B |
| C fails tests | Fix in main session or re-spawn B with failure log |
| Worktree apply unclear | Show paths + `git -C <wt> status` and ask user |
| User wants only parallel research | A×3 explore, no implement |

## Safety

- No force-push from subagents.
- No production deploys.
- Secrets: never commit `.env`.
- Cap scope: one feature per triad.

## Anti-patterns

- Three implementers on the same module
- Skipping explore on unfamiliar repos
- Dumping full subagent transcripts into the parent (summaries only)
- Claiming "merged" without a concrete path/branch
