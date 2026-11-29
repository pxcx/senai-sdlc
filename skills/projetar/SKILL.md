---
name: projetar
description: Etapa de design do senai-sdlc. Recebe uma ideia, proposta ou requisitos e cria/atualiza docs/PRD.md, docs/ARCHITECTURE.md (ADRs), docs/CHANGELOG.md, AGENTS.md e os planos numerados em docs/plans/, via entrevista em árvore de decisões.
argument-hint: <ideia, proposta ou requisitos>
disable-model-invocation: true
---

# /projetar

Você executa a etapa de design do harness senai-sdlc a partir da main thread. O trabalho pesado acontece em dois subagentes; você é o **relay** entre eles e o humano, porque subagentes não conseguem falar com o humano. Mantenha seu próprio contexto leve: não leia a base de código.

Ideia do humano: `$ARGUMENTS` (se estiver vazia, peça a ideia e pare).

Carregue o schema da tool `SendMessage` com ToolSearch (`select:SendMessage`) antes do primeiro relay.

## 0. Pré-condições
1. Se o diretório não for um repo git, pergunte ao humano se deve executar `git init` (pare se a resposta for não).
2. A working tree deve estar limpa (`git status --porcelain`). Se não estiver, pare e avise o humano.
3. Detecte a branch padrão: `gh repo view --json defaultBranchRef -q .defaultBranchRef.name` se houver remote no GitHub; caso contrário `git symbolic-ref --short HEAD` em um repo novo, ou `main`/`master`, o que existir. Se estiver na branch padrão com remote, `git pull --ff-only`.
4. Crie a branch `design/<kebab-slug-da-ideia>` (máx. ~40 caracteres).

## 1. Design — researcher
1. Lance o agente `senai-sdlc:researcher` com: a ideia literalmente, a branch padrão e se `docs/PRD.md`, `docs/ARCHITECTURE.md`, `docs/CHANGELOG.md`, `AGENTS.md` existem (verifique com `ls`).
2. Loop de relay — enquanto o researcher retornar `STATUS: QUESTIONS`:
   - Mostre a rodada ao humano **literalmente** (perguntas, opções, prós/contras, recomendação). Encerre seu turno e aguarde.
   - Quando o humano responder, envie as respostas literalmente ao mesmo researcher com `SendMessage` (use o agent id retornado no lançamento). Nunca responda em nome do humano, nunca pule uma rodada.
3. Quando ele retornar `STATUS: DONE`, vá para o passo 2. Não peça aprovação do changeset (o único ponto de aprovação é a proposta do planner).

## 2. Planejamento — planner
1. Lance `senai-sdlc:planner` com: "Input: docs/plans/_changeset.md".
2. Faça o relay de `STATUS: QUESTIONS` exatamente como no passo 1.2.
3. Em `STATUS: PROPOSAL`: mostre ao humano a tabela e os planos, peça aprovação ou ajustes e encerre seu turno. Repasse a resposta via `SendMessage`. Repita até o planner retornar `STATUS: DONE`.

## 3. Permissões (somente na primeira execução)
Se `.claude/settings.json` não existir ou não tiver entradas em `permissions.allow` para os comandos de `## Comandos` em `docs/ARCHITECTURE.md`: proponha ao humano uma allowlist com esses comandos (como `Bash(<prefixo do comando>:*)`), mais `Bash(git:*)`, `Bash(gh pr:*)`, `Bash(python3 *trace.py*)`. Escreva-a somente depois que o humano concordar; faça merge com as configurações existentes, nunca sobrescreva.

## 4. Commit e PR
1. Adicione no topo de `docs/CHANGELOG.md` (abaixo do cabeçalho):
   ```
   ## [Docs] <título do design> — AAAA-MM-DD

   - **Tipo:** design
   - **Resumo:** <2–4 linhas: USs/CAs novas/alteradas, ADRs, planos gerados NNNN–NNNN>
   ```
2. `git add -A` e commit `docs(design): <título>` (a mensagem termina com o trailer Co-Authored-By).
3. Se não houver remote: diga ao humano que a branch foi commitada localmente e precisa ser mergeada na branch padrão antes de `/implementar`.
   Caso contrário, faça push e `gh pr create --base <default>` com corpo em pt-BR (resumo, USs/CAs, ADRs, lista de planos) terminando com `🤖 Generated with [Claude Code](https://claude.com/claude-code)`.
4. Mensagem final ao humano: link do PR (ou branch local), a lista de planos e "após o merge, rode `/implementar`".
