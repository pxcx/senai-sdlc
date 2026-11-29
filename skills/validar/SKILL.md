---
name: validar
description: Etapa de validação do senai-sdlc. Valida o estado completo da aplicação (cobertura do PRD pela suite BDD, regressão, arquitetura/ADRs, segurança e vazamento de recursos) com 5 subagentes em paralelo, gera docs/validation/AAAA-MM-DD.md e, com aprovação, planos de correção.
disable-model-invocation: true
---

# /validar

Você executa a etapa de validação a partir da main thread. Ela valida o **estado completo da aplicação**, não uma mudança isolada.

Carregue o schema da tool `SendMessage` com ToolSearch (`select:SendMessage`) antes de fazer relay para o planner.

## 1. Pré-condições (pare e explique em qualquer falha)
1. Working tree limpa; na branch padrão (detecte como em `/implementar`); `git pull --ff-only` se houver remote.
2. `docs/PRD.md` e `docs/ARCHITECTURE.md` existem.
3. Se existirem planos pendentes em `docs/plans/`, avise o humano que a aplicação ainda não está completa e pergunte se deve validar mesmo assim.
4. Crie a branch `validation/<AAAA-MM-DD>` (acrescente `-2`, `-3` se já existir).

## 2. Executar os validators em paralelo
Em uma **única mensagem**, lance os cinco agentes, cada um com o prompt "Valide a aplicação inteira no repositório atual.":
`senai-sdlc:prd-validator`, `senai-sdlc:regression`, `senai-sdlc:arch-validator`, `senai-sdlc:security-validator`, `senai-sdlc:leaks-validator`.

## 3. Relatório
Escreva `docs/validation/<AAAA-MM-DD>.md` a partir de `${CLAUDE_PLUGIN_ROOT}/templates/validation.md`:
- Último plano implementado (maior número em `docs/plans/done/`) e `git rev-parse --short HEAD`.
- Uma linha de resumo por validator; todos os findings bloqueantes e recomendações, copiados dos validators (remova duplicatas idênticas, mantenha cada finding distinto).
- O resumo do trace do prd-validator.
- Veredito geral: REPROVADO se algum validator for REPROVADO.

Mostre ao humano a tabela de resumo e os findings bloqueantes.

## 4. Planos de correção (somente se houver findings)
Pergunte ao humano se deve gerar planos de correção (e quais findings incluir; padrão: todos os bloqueantes). Se sim:
1. Lance `senai-sdlc:planner` com "Input: docs/validation/<AAAA-MM-DD>.md — crie planos de correção para estes findings: <lista ou 'todos os bloqueantes'>".
2. Faça o relay de `STATUS: QUESTIONS` / `STATUS: PROPOSAL` ao humano literalmente e repasse as respostas via `SendMessage` até `STATUS: DONE`.
3. Preencha a seção "Planos de correção gerados" do relatório.

## 5. Commit e PR
1. Adicione no topo de `docs/CHANGELOG.md`:
   ```
   ## [Docs] Validação AAAA-MM-DD — AAAA-MM-DD

   - **Tipo:** validação
   - **Resumo:** <veredito, nº de bloqueantes, planos de correção gerados>
   ```
2. Commit `docs(validation): <AAAA-MM-DD>` (trailer Co-Authored-By), push e `gh pr create --base <default>` com corpo em pt-BR terminando com `🤖 Generated with [Claude Code](https://claude.com/claude-code)`. Sem remote, mantenha o commit local e avise.
3. Diga ao humano o veredito, o link do PR e — se planos de correção foram criados — "após o merge, rode `/implementar`".
