# senai-sdlc

Plugin do Claude Code com um harness de desenvolvimento guiado por PRD. O fluxo tem três etapas e a validação é feita por uma suite BDD rastreável a USs e CAs.

<p align="center"><img src="docs/fluxo.svg" alt="Fluxo: /projetar → /implementar → /validar" width="900"></p>

## Instalação

Via marketplace do GitHub (recomendado):

```bash
/plugin marketplace add pxcx/senai-sdlc
/plugin install senai-sdlc@senai-sdlc
```

Para atualizar depois: `/plugin marketplace update senai-sdlc`.

Somente em um projeto (o time inteiro recebe o plugin pelo git):

```bash
# na raiz do projeto
claude plugin marketplace add pxcx/senai-sdlc --scope project
claude plugin install senai-sdlc@senai-sdlc --scope project
git add .claude/settings.json && git commit -m "chore: habilita plugin senai-sdlc"
```

Com `--scope project`, o marketplace e o plugin ficam declarados em `.claude/settings.json` e não aparecem nos seus outros projetos. Para habilitar só para você neste projeto, sem commitar nada, use `--scope local`.

Desenvolvimento local, a partir de um clone:

```bash
git clone git@github.com:pxcx/senai-sdlc.git ~/Work/harness

# carrega o plugin direto do diretório
claude --plugin-dir ~/Work/harness

# ou registra o clone como marketplace
/plugin marketplace add ~/Work/harness
/plugin install senai-sdlc@senai-sdlc
```

## Exemplos de uso

### Projeto novo, do zero

```bash
mkdir todo && cd todo && git init
claude
```

```
/projetar Crie um app de todo em Python
```

O researcher entrevista você em rodadas (opções, prós e contras e uma recomendação) e gera `docs/PRD.md`, `docs/ARCHITECTURE.md` com as ADRs e o `AGENTS.md`. Depois o planner propõe os planos para você aprovar. Tudo fica na branch `design/<slug>`, pronto para PR.

No exemplo do todo, isso gerou 8 USs (criar, listar, concluir, editar, excluir, filtrar, contador e limpar concluídas), 6 ADRs (Python 3.12 + uv, Flask sem JavaScript, SQLite, behave, pytest + ruff, CSRF) e 8 planos, do `0001-bootstrap` ao `0008-limpar-concluidas`.

### Implementar os planos

```
/implementar
```

Pega o plano pendente de menor número, cria a branch `plan/<NNNN-slug>`, escreve os cenários BDD, implementa o código, valida e abre o PR. Revise e faça o merge, depois rode `/implementar` de novo para o próximo plano. Cada merge move o plano para `docs/plans/done/` e adiciona uma entrada no `CHANGELOG.md`.

### Validar a aplicação inteira

```
/validar
```

Roda os cinco validadores em paralelo e grava `docs/validation/AAAA-MM-DD.md`. Se houver achados, pergunta se deve gerar planos de correção, que entram na fila do `/implementar`.

### Nova feature em um projeto existente

```
/projetar Permitir definir prioridade (alta, média, baixa) nas tarefas e ordenar por ela
```

Com os documentos já existentes, o `/projetar` atualiza o PRD com novas USs e CAs, sem renumerar as antigas, registra as ADRs novas e cria os planos seguintes da numeração. O ciclo continua com `/implementar` e `/validar`.

### Projeto existente sem PRD

```
/projetar Documentar a aplicação atual e adicionar exportação das tarefas em CSV
```

Sem `docs/PRD.md`, o researcher parte do código existente. USs e ADRs deduzidas do código ficam marcadas como `[inferida]`, e a primeira rodada de perguntas pede que você as confirme ou corrija.

## O que é gerado no projeto-alvo

```
AGENTS.md                 # entrada para agentes (progressive disclosure)
CLAUDE.md                 # contém apenas @AGENTS.md
docs/
  PRD.md                  # USs, CAs, RFs, RNFs, premissas, fora de escopo
  ARCHITECTURE.md         # visão, stack, componentes, Comandos, ADRs
  CHANGELOG.md
  plans/NNNN-slug.md      # planos pendentes
  plans/done/             # planos implementados
  validation/AAAA-MM-DD.md
```

## Agentes

| Agente | Modelo / esforço | Etapa |
|---|---|---|
| researcher | Opus / medium | /projetar |
| planner | Opus / medium | /projetar, /validar |
| orchestrator | Opus / low | /implementar |
| test-implementer | Sonnet / medium | /implementar |
| code-implementer | Sonnet / medium | /implementar |
| feature-validator | Opus / medium | /implementar |
| prd-validator, regression, arch-validator, security-validator, leaks-validator | Opus / medium | /validar |

## Convenções

- Docs em pt-BR. Gherkin com palavras-chave em inglês e passos em pt-BR.
- Tags: `@US-001` na Feature e `@US-001.CA-02` no Scenario. Cenários técnicos tagueados `@smoke` não precisam cobrir CA.
- IDs são imutáveis. Itens removidos ficam marcados como `(deprecated)`.
- `scripts/trace.py` cruza o PRD com os `.feature` e devolve JSON.
- O researcher e o planner entrevistam o humano por relay: a thread principal repassa as perguntas e devolve as respostas com `SendMessage`.
- Ciclo de correção: no máximo 3 ciclos. Depois disso o caso é escalado ao humano.
