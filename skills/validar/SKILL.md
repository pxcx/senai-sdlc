---
name: validar
description: Etapa de validação do senai-sdlc. Valida o estado completo da aplicação (cobertura do PRD pela suite BDD, regressão, arquitetura/ADRs, segurança e vazamento de recursos) com 5 subagentes em paralelo, gera docs/validation/AAAA-MM-DD.md e, com aprovação, planos de correção.
disable-model-invocation: true
---

# /validar

You run the validation stage from the main thread. It validates the **whole application state**, not a single change.

Load the `SendMessage` tool schema with ToolSearch (`select:SendMessage`) before relaying to the planner.

## 1. Preconditions (stop and explain on any failure)
1. Working tree clean; on the default branch (detect as in `/implementar`); `git pull --ff-only` if a remote exists.
2. `docs/PRD.md` and `docs/ARCHITECTURE.md` exist.
3. If pending plans exist in `docs/plans/`, warn the human that the application is not complete yet and ask whether to validate anyway.
4. Create branch `validation/<AAAA-MM-DD>` (append `-2`, `-3` if it exists).

## 2. Run validators in parallel
In a **single message**, launch the five agents, each with the prompt "Validate the whole application in the current repository.":
`senai-sdlc:prd-validator`, `senai-sdlc:regression`, `senai-sdlc:arch-validator`, `senai-sdlc:security-validator`, `senai-sdlc:leaks-validator`.

## 3. Report
Write `docs/validation/<AAAA-MM-DD>.md` from `${CLAUDE_PLUGIN_ROOT}/templates/validation.md`:
- Last implemented plan (highest number in `docs/plans/done/`) and `git rev-parse --short HEAD`.
- One summary row per validator; all blocking findings and recommendations, copied from the validators (dedupe identical findings, keep every distinct one).
- The trace summary from prd-validator.
- Overall verdict: REPROVADO if any validator is REPROVADO.

Show the human the summary table and the blocking findings.

## 4. Fix plans (only if there are findings)
Ask the human whether to generate fix plans (and which findings to include, default: all blocking). If yes:
1. Launch `senai-sdlc:planner` with "Input: docs/validation/<AAAA-MM-DD>.md — create fix plans for these findings: <list or 'all blocking'>".
2. Relay `STATUS: QUESTIONS` / `STATUS: PROPOSAL` to the human verbatim and relay answers back via `SendMessage` until `STATUS: DONE`.
3. Fill the "Planos de correção gerados" section of the report.

## 5. Commit and PR
1. Prepend to `docs/CHANGELOG.md`:
   ```
   ## [Docs] Validação AAAA-MM-DD — AAAA-MM-DD

   - **Tipo:** validação
   - **Resumo:** <veredito, nº de bloqueantes, planos de correção gerados>
   ```
2. Commit `docs(validation): <AAAA-MM-DD>` (Co-Authored-By trailer), push and `gh pr create --base <default>` with a pt-BR body ending with `🤖 Generated with [Claude Code](https://claude.com/claude-code)`. Without a remote, keep the local commit and say so.
3. Tell the human the verdict, the PR link, and — if fix plans were created — "após o merge, rode `/implementar`".
