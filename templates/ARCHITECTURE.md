# Arquitetura — <Nome do Produto>

> Fonte da verdade sobre **como** a aplicação é construída. Mantido pelo `/projetar`.
> ADRs nunca são apagadas: quando mudam, a antiga recebe `Status: Substituída por ADR-XXXX`.

## Visão geral

<2–5 parágrafos: estilo arquitetural, principais fluxos, diagrama opcional em Mermaid>

## Stack

| Camada | Tecnologia | ADR |
|---|---|---|
| Linguagem | <ex.: Python 3.12> | ADR-0001 |
| Testes BDD | <ex.: behave> | ADR-0002 |

## Componentes

| Componente | Responsabilidade | Local no código |
|---|---|---|
| <nome> | <o que faz> | `<caminho/>` |

## Comandos

> Únicos comandos que os agentes usam. Devem funcionar a partir da raiz do repositório.

| Ação | Comando |
|---|---|
| Instalar dependências | `<comando>` |
| Build | `<comando ou n/a>` |
| Testes unitários | `<comando ou n/a>` |
| Suite BDD completa | `<comando>` |
| Suite BDD por tag | `<comando com placeholder {tag}, ex.: behave --tags={tag}>` |
| Lint / análise estática | `<comando ou n/a>` |

Arquivos `.feature` ficam em: `<diretório>` · Steps (glue) ficam em: `<diretório>`

## ADRs

### ADR-0001: <Título da decisão>

- **Status:** Aceita <!-- Proposta | Aceita | Substituída por ADR-XXXX -->
- **Data:** AAAA-MM-DD
- **Contexto:** <forças em jogo, problema>
- **Decisão:** <o que foi decidido>
- **Consequências:** <positivas e negativas; regras que o código deve obedecer>
