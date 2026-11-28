---
name: projetar
description: Etapa de design do senai-sdlc. Recebe uma ideia, proposta ou requisitos e cria/atualiza docs/PRD.md, docs/ARCHITECTURE.md (ADRs), docs/CHANGELOG.md, AGENTS.md e os planos numerados em docs/plans/, via entrevista em árvore de decisões.
argument-hint: <ideia, proposta ou requisitos>
disable-model-invocation: true
---

# /projetar

You run the design stage of the senai-sdlc harness from the main thread. Heavy work happens in two subagents; you are the **relay** between them and the human, because subagents cannot talk to the human. Keep your own context light: do not read the code base yourself.

Idea from the human: `$ARGUMENTS` (if empty, ask for it and stop).

Load the `SendMessage` tool schema with ToolSearch (`select:SendMessage`) before the first relay.

## 0. Preconditions
1. If the directory is not a git repo, ask the human whether to `git init` (stop if no).
2. Working tree must be clean (`git status --porcelain`). If not, stop and tell the human.
3. Detect the default branch: `gh repo view --json defaultBranchRef -q .defaultBranchRef.name` if a GitHub remote exists, otherwise `git symbolic-ref --short HEAD` on a fresh repo or `main`/`master`, whichever exists. If on the default branch with a remote, `git pull --ff-only`.
4. Create the branch `design/<kebab-slug-of-idea>` (max ~40 chars).

## 1. Design — researcher
1. Launch the agent `senai-sdlc:researcher` with: the idea verbatim, the default branch, and whether `docs/PRD.md`, `docs/ARCHITECTURE.md`, `docs/CHANGELOG.md`, `AGENTS.md` exist (check with `ls`).
2. Relay loop — while the researcher returns `STATUS: QUESTIONS`:
   - Show the round to the human **verbatim** (questions, options, pros/cons, recommendation). End your turn and wait.
   - When the human answers, send the answers verbatim to the same researcher with `SendMessage` (use the agent id returned by the launch). Never answer on the human's behalf, never skip a round.
3. When it returns `STATUS: DONE`, go to step 2. Do not ask for approval of the changeset (the only approval gate is the planner's proposal).

## 2. Planning — planner
1. Launch `senai-sdlc:planner` with: "Input: docs/plans/_changeset.md".
2. Relay `STATUS: QUESTIONS` exactly like step 1.2.
3. On `STATUS: PROPOSAL`: show the human the table and the plans, ask for approval or adjustments, end your turn. Relay the answer via `SendMessage`. Repeat until the planner returns `STATUS: DONE`.

## 3. Permissions (first run only)
If `.claude/settings.json` does not exist or has no `permissions.allow` entries for the commands in `## Comandos` of `docs/ARCHITECTURE.md`: propose to the human an allowlist with those commands (as `Bash(<command prefix>:*)`), plus `Bash(git:*)`, `Bash(gh pr:*)`, `Bash(python3 *trace.py*)`. Write it only after the human agrees; merge with existing settings, never overwrite.

## 4. Commit and PR
1. Prepend to `docs/CHANGELOG.md` (below the header):
   ```
   ## [Docs] <título do design> — AAAA-MM-DD

   - **Tipo:** design
   - **Resumo:** <2–4 linhas: USs/CAs novas/alteradas, ADRs, planos gerados NNNN–NNNN>
   ```
2. `git add -A` and commit `docs(design): <título>` (message ends with the Co-Authored-By trailer).
3. If there is no remote: tell the human the branch is committed locally and must be merged into the default branch before `/implementar`.
   Otherwise push and `gh pr create --base <default>` with a pt-BR body (summary, USs/CAs, ADRs, plan list) ending with `🤖 Generated with [Claude Code](https://claude.com/claude-code)`.
4. Final message to the human: PR link (or local branch), the list of plans, and "após o merge, rode `/implementar`".
