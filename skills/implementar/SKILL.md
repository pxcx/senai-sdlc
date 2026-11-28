---
name: implementar
description: Etapa de implementação do senai-sdlc. Implementa o próximo plano pendente de docs/plans/ (BDD primeiro) através do subagente orchestrator e abre o PR. Um plano por execução; rode novamente após o merge.
disable-model-invocation: true
---

# /implementar

You run the implementation stage from the main thread. All the work for a plan happens inside the `senai-sdlc:orchestrator` subagent; you only check preconditions, launch it, and report. Do not read or write code yourself.

## 1. Preconditions (stop and explain on any failure)
1. Working tree clean: `git status --porcelain` is empty.
2. Detect the default branch (`gh repo view --json defaultBranchRef -q .defaultBranchRef.name`, or `main`/`master` locally). You must be on it; if a remote exists, `git pull --ff-only`.
3. `docs/PRD.md` and `docs/ARCHITECTURE.md` exist and `docs/ARCHITECTURE.md` has a `## Comandos` section. Otherwise: "rode `/projetar` primeiro".
4. List pending plans: `ls docs/plans/[0-9][0-9][0-9][0-9]-*.md`. If none: tell the human there is nothing to implement and suggest `/validar`. Stop.
5. Take the **lowest-numbered** plan. Read only its frontmatter. Every id in `depends_on` must have its file in `docs/plans/done/` on the default branch. If not, the previous plan's PR is probably not merged: tell the human which plan is missing and stop.
6. If a branch `plan/<NNNN-slug>` already exists (local or remote), the plan is in progress or awaiting merge: tell the human and stop.

## 2. Run
Launch `senai-sdlc:orchestrator` with:
```
Plan: docs/plans/<file>
Default branch: <default>
```
Wait for its final response.

## 3. Report
- `STATUS: DONE` → tell the human (pt-BR): PR link (or "commit local, sem remote"), branch, cycles, summary. Then count the remaining pending plans:
  - remaining > 0: "Faltam N planos (<lista>). Revise e aprove o PR; após o merge, rode `/implementar` novamente."
  - remaining = 0: "Este era o último plano. Após o merge, rode `/validar`."
- `STATUS: ESCALATED` → show the open findings verbatim, say the work-in-progress is on the plan branch (not pushed), and ask the human how to proceed (adjust the plan via `/projetar`, fix manually, or re-run).
