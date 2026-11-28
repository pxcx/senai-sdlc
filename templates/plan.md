---
id: "NNNN"
title: "<Título curto da feature>"
depends_on: []            # ex.: ["0001"]
covers: []                # ex.: [US-001.CA-01, US-001.CA-02]
---

# [NNNN] <Título curto da feature>

## Contexto

<2–3 linhas: por que este plano existe e qual comportamento entrega.>

## Cenários BDD

> O `test-implementer` transcreve estes cenários para `.feature`. Texto dos passos em pt-BR, palavras-chave em inglês.

```gherkin
@US-001
Feature: <título da US>

  @US-001.CA-01
  Scenario: <título do CA-01>
    Given <contexto>
    When <ação>
    Then <resultado observável>
```

## Arquivos a criar ou alterar

| Arquivo | Ação | Motivo |
|---|---|---|
| `<caminho>` | criar / alterar | <motivo> |

## Passos de implementação

1. <passo concreto e verificável>
2. <passo>

## ADRs aplicáveis

- ADR-XXXX — <regra que o código deve respeitar>

## Definição de pronto

- [ ] Cenários acima implementados, tagueados e passando (`<comando BDD por tag>`)
- [ ] Suite BDD completa passando
- [ ] Nenhuma violação das ADRs listadas
- [ ] <critério específico do plano>
