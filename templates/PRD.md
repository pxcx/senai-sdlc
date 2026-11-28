# PRD — <Nome do Produto>

> Fonte da verdade sobre **o que** a aplicação faz. Mantido pelo `/projetar`.
> Regras de IDs: `US-XXX`, `CA-XX` (por US), `RF-XXX` e `RNF-XXX` são **imutáveis** — nunca renumere nem reaproveite.
> Itens removidos permanecem no documento marcados com `(deprecated)` e o título riscado (`~~título~~`).
> USs inferidas a partir de código existente levam a marca `[inferida]` até serem confirmadas.

## 1. Objetivo e problema

- **Problema:** <qual dor existe hoje, para quem>
- **Objetivo:** <o que a aplicação resolve>
- **Metas de negócio:** <métricas/resultados esperados>
- **Alinhamento estratégico:** <como se conecta à estratégia da organização>

## 2. Público-alvo

| Perfil | Descrição | Necessidades principais |
|---|---|---|
| <perfil> | <quem é> | <o que precisa> |

## 3. Histórias de usuário

### [US-001] <Título da User Story>

**Narrativa:**
- **Como** <perfil do usuário ou ator do sistema>,
- **Quero** <funcionalidade, ação ou capacidade desejada>,
- **Para** <objetivo, benefício ou valor de negócio esperado>.

**Critérios de Aceitação:**
- **[CA-01] <Título do critério>:** <condição, comportamento esperado do sistema e resultado observável>.
- **[CA-02] <Título do critério>:** <condição, comportamento esperado do sistema e resultado observável>.

<!-- Exemplo de item removido:
### [US-002] ~~Título antigo~~ (deprecated)
- ~~**[CA-01] Título:** descrição~~ (deprecated)
-->

## 4. Requisitos funcionais

| ID | Descrição | USs relacionadas |
|---|---|---|
| RF-001 | <o sistema deve ...> | US-001 |

## 5. Requisitos não funcionais

> Critérios usados pelos validadores de segurança e de vazamento de recursos.

| ID | Categoria | Requisito | Como verificar |
|---|---|---|---|
| RNF-001 | Segurança | <ex.: entradas do usuário são validadas e nunca interpoladas em comandos/SQL> | <revisão / teste> |
| RNF-002 | Recursos | <ex.: arquivos e conexões são sempre fechados> | <revisão / teste> |
| RNF-003 | Performance | <ex.: operação X responde em < 200 ms> | <teste> |

## 6. Premissas, restrições e dependências

- **Premissas:** <condições assumidas como verdadeiras>
- **Restrições:** <limites técnicos, legais, de prazo>
- **Dependências:** <integrações e serviços externos necessários>

## 7. Fora de escopo

- <o que explicitamente não será feito nesta entrega>
