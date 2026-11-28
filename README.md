# senai-sdlc

Plugin do Claude Code com um harness de desenvolvimento guiado por PRD. O fluxo tem três etapas e a validação é feita por uma suite BDD rastreável a USs e CAs.

```mermaid
flowchart LR
    P["<b>/projetar</b><br/><br/>Brainstorm com o usuário<br/>Cria ou atualiza o PRD<br/>Cria um ou mais planos"]
    I["<b>/implementar</b><br/><br/>Implementa um plano<br/>Implementa o behavior test"]
    V["<b>/validar</b><br/><br/>Valida se as US e CA do PRD<br/>estão cobertas"]
    P --> I --> V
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
