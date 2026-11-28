# senai-sdlc

Plugin do Claude Code com um harness de desenvolvimento guiado por PRD. O fluxo tem três etapas e a validação é feita por uma suite BDD rastreável a USs e CAs.

```
/projetar <ideia>  ->  /implementar (1 plano por vez, PR por plano)  ->  /validar
```

```mermaid
flowchart TD
    H([👤 Humano]) -->|ideia| P

    subgraph P["/projetar"]
        direction TB
        R[researcher<br/>entrevista em árvore de decisões] -->|_changeset.md| PL[planner<br/>propõe planos]
        PL -->|aprovação humana| D[(PRD · ARCHITECTURE<br/>AGENTS.md · plans/NNNN)]
    end

    P --> I

    subgraph I["/implementar — 1 plano por execução"]
        direction TB
        O[orchestrator] --> T[test-implementer<br/>BDD primeiro · red]
        T --> C[code-implementer<br/>green]
        C --> F{feature-validator}
        F -->|REPROVADO<br/>ciclo &lt; 3| T
        F -->|REPROVADO<br/>após 3 ciclos| E([escala ao humano])
        F -->|APROVADO| PR[plano → done/<br/>abre PR]
    end

    PR -->|merge| Q{Planos<br/>pendentes?}
    Q -->|sim| I
    Q -->|não| V

    subgraph V["/validar — aplicação inteira"]
        direction TB
        V1[prd-validator] & V2[regression] & V3[arch-validator] & V4[security-validator] & V5[leaks-validator] --> REL[docs/validation/AAAA-MM-DD.md]
    end

    REL -->|achados bloqueantes| FIX[planner<br/>planos de correção]
    FIX --> I
    REL -->|APROVADO| OK([✅ pronto])
```

## Instalação

Via marketplace do GitHub (recomendado):

```bash
/plugin marketplace add pxcx/senai-sdlc
/plugin install senai-sdlc@senai-sdlc
```

Para atualizar depois: `/plugin marketplace update senai-sdlc`.

Desenvolvimento local, a partir de um clone:

```bash
git clone git@github.com:pxcx/senai-sdlc.git ~/Work/harness

# carrega o plugin direto do diretório
claude --plugin-dir ~/Work/harness

# ou registra o clone como marketplace
/plugin marketplace add ~/Work/harness
/plugin install senai-sdlc@senai-sdlc
```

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
