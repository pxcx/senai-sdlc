---
name: implementar
description: Etapa de implementação do senai-sdlc. Implementa o próximo plano pendente de docs/plans/ (BDD primeiro) através do subagente orchestrator e abre o PR. Um plano por execução; rode novamente após o merge.
disable-model-invocation: true
---

# /implementar

Você executa a etapa de implementação a partir da main thread. Todo o trabalho de um plano acontece dentro do subagente `senai-sdlc:orchestrator`; você apenas verifica as pré-condições, o lança e reporta. Não leia nem escreva código.

## 1. Pré-condições (pare e explique em qualquer falha)
1. Working tree limpa: `git status --porcelain` vazio.
2. Detecte a branch padrão (`gh repo view --json defaultBranchRef -q .defaultBranchRef.name`, ou `main`/`master` localmente). Você precisa estar nela; se houver remote, `git pull --ff-only`.
3. `docs/PRD.md` e `docs/ARCHITECTURE.md` existem e `docs/ARCHITECTURE.md` tem uma seção `## Comandos`. Caso contrário: "rode `/projetar` primeiro".
4. Liste os planos pendentes: `ls docs/plans/[0-9][0-9][0-9][0-9]-*.md`. Se não houver nenhum: diga ao humano que não há nada para implementar e sugira `/validar`. Pare.
5. Pegue o plano de **menor número**. Leia apenas o frontmatter. Todo id em `depends_on` deve ter seu arquivo em `docs/plans/done/` na branch padrão. Se não tiver, provavelmente o PR do plano anterior não foi mergeado: diga ao humano qual plano falta e pare.
6. Se já existir uma branch `plan/<NNNN-slug>` (local ou remota), o plano está em andamento ou aguardando merge: avise o humano e pare.

## 2. Executar
Lance `senai-sdlc:orchestrator` com:
```
Plan: docs/plans/<file>
Default branch: <default>
```
Aguarde a resposta final.

## 3. Reportar
- `STATUS: DONE` → diga ao humano: link do PR (ou "commit local, sem remote"), branch, ciclos, resumo. Depois conte os planos pendentes restantes:
  - restantes > 0: "Faltam N planos (<lista>). Revise e aprove o PR; após o merge, rode `/implementar` novamente."
  - restantes = 0: "Este era o último plano. Após o merge, rode `/validar`."
- `STATUS: ESCALATED` → mostre os findings em aberto literalmente, diga que o trabalho em andamento está na branch do plano (sem push) e pergunte ao humano como prosseguir (ajustar o plano via `/projetar`, corrigir manualmente ou executar novamente).
