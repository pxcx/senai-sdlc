# Objetivo

Vamos criar um harness para desenvolvimento de software, ele é baseado em um PRD.md que descreve todo o comportamento da aplicação, ele deve ter:

- Objetivo e Problema a ser Resolvido, metas de negócios e alinhamento estratégico.
- Público e histórias de usuário e seus critérios de aceite, quais necessidades ou fluxos ele precisa atender.
- Requisitos funcionais: o que o sistema deve fazer e quais comportamentos ou funcionalidades são esperados.
- Premissas, restrições e dependências: condições assumidas, limites técnicos e integrações necessárias.
- Fora de escopo: o que não será feito nesta entrega para evitar desvios.

A parte mais importante são as histórias de usuário e seus critérios de aceite, pois o harness irá criar um suite de BDD para testar o comportamento da aplicação como forma de validar que os requisitos do PRD estão sendo atendidos, uma sugestão de template de User storie seria:

```
# [US-XXX] Título da User Story

**Narrativa:**
- **Como** [perfil do usuário ou ator do sistema],
- **Quero** [funcionalidade, ação ou capacidade desejada],
- **Para** [objetivo, benefício ou valor de negócio esperado].

**Critérios de Aceitação:**
- **[CA-01] Título do critério:** [Descrição da condição, comportamento esperado do sistema e resultado observável].
- **[CA-02] Título do critério:** [Descrição da condição, comportamento esperado do sistema e resultado observável].
- **[CA-03] Título do critério:** [Descrição da condição, comportamento esperado do sistema e resultado observável].
```

A suite BDD que criar os cenários em gherkin deve linkar qual US e CA aquele teste cobre.

# Estrutura

O harness criará arquivos na pasta docs/ na raiz do projeto, os arquivos a serem criados serão:

docs/
    plans/
        done/
        0001-first-plan.md
        0002-other-plan.md
        0003-another-plan.md
        ...
    PRD.md <- PRD com os requisitos da aplicacao
    ARCHITECTURE.md <- Arquitetura da aplicacao e todas as ADRs mais relevantes
    CHANGELOG.md <- Histórico de mudancas da aplicação
AGENTS.md


# Fluxo

o fluxo será executado em 3 etapas, sendo cada etapa uma skill:

Projetar -> Implementar -> Validar

## Projetar

Essa é a etapa de design, a primeira coisa a se fazer no fluxo é verificar se já existe um PRD.md, ARCHITECTURE.md, CHANGELOG.md e AGENTS.md, se não existirem o objetivo dessa etapa será criá-los, se já existirem o objetivo será atualizá-los.

Como a etapa de projetar pode ser extensa e sobrecarregar a janela de contexto, faremos ela por partes e utilizando subagents.

### Design:

Inicialmente precisamos levantar requisitos, fazer um brainstorm e alinhar a ideia entre humano e agente para isso o humano deverá fornecer como entrada dessa skill uma ideia, uma proposta, ou requisitos e o agente irá desenhar a solução criando uma arvore de decisoes, e perguntando sobre como expandir cada ramo de decisoes, fornecendo sempre opcoes uma recomendada, com pros e contras, agrupando temas relacionados para que o usuário possa decidi-los em conjunto.

Esse desenho deve ser feito em um subagente usando Opus Medium, crie a definicao desse subagent como um `researcher` especializado em fazer esse tipo de pesquisa, brainstorm e design. Ao final da pesquisa espera-se que esse agente crie ou atualize o PRD.md e o ARCHITECTURE.md (as decisoes que definem e impactam a arquitetura devem ser registradas como ADRs no ARCHITECTURE.md).

Se não existir o AGENTS.md a primeira versão dele é criada aqui usando progressive disclousure para linkar com a solucão (PRD.md), arquitetura (ARCHITECTURE.md) e historico (CHANGELOG.md)

Essa etapa também produz um resumo das mudanças, quais USs e CAs impactados, esse resumo será uitlizado pelo subagente de planejamento a seguir.

### Planejamento:

Esse subagent chamado `planner` tambem em Opus Medium, irá criar os planos de implementação das mudancas que ficaram na pasta plans/ numerados em sequencia para manter a ordem de implementacao, o plano deve cobrir a implementacao da feature e dos cenarios de teste da suite BDD. O plano deve ser simples, objetivo, facil de revisar e otimizado para ser implementado por um agente Sonnet Medium. Evite por mais de uma feature por plano.

Se necessário tomar decisões de implementação entreviste o humano para manter as expectativas alinhadas, ao final do planejamento escrevaa o plano na pasta docs/

Isso finaliza a etapa de projetar.

## Implementar

Nesta estapa queremos implementar os planos que estão disponíveis na pasta plans/ será um loop onde para cada plano (começando pelo de menor número), o agente irá lançar um orquestrador Opus Low, que irá disparar 3 subagentes sequenciamente (test_implementer, code_implementer, feature_validator), quando o orquestrador sinaliza que o plano já foi implementado o agente principal salva o plano na pasta done/ para indicar que aquele ja foi implementado, atualiza o CHANGELOG.md com o link para o plano em done e o resumo das mudancas.

### Orquestrador

Sera um subagent Opus low, que deverá coordenar a implementação de um plano em 3 etapas, implementar teste, implementar codigo, e validar, cada um desses será um subagent lançado pelo subagent orquestrador, no inicio antes de lançar qualquer subagente, o orquestrador cria uma nova branch para o plano, e ao final quando o validador confirma que a implementação está pronta, o orquestrador faz o commit e push na branch e cria o PR para a master, pedindo para o humano aprovar.

### Implementação do teste de comportamento BDD

Será um subagente Sonnet Medium, que irá focar em implementar o gherkin e o codigo glue para a suite BDD, a tecnologia deverá ser escolhida de acordo com a stack definida no architecture, por exemplo se for Java, usar cucumber, Python behave e etc. Cada teste da suite deve linkar qual US e CA do PRD.md ele cobre.

### Implementação da feature

Será um subagente Sonnet Medium, que irá focar em implementar a parte do codigo da feature, como o teste já terá sido implementado, o implementador poderá executar os testes de comportamento para validar se o código gerado atende os requisitos do PRD.md.

### Validador de feature

Um último subagente Opus Medium, irá analisar teste e implementação para julgar se tanto os testes quanto a implementação estão condinzentes com o PRD.md se estão cobrindo todas as USs e CAs impactadas pelo plano. Valida se nenhuma implementação viola a arquitetura e as ADRs, verifica se não há problemas de segurança ou vazamento de recursos.
Ao final emite um parecer positivo ou recomendaçoes de correções.

Caso haja recomendaçoes de correções, o Orquestrador invoca um novo ciclo (test_implementer, code_implementer, feature_validator) mas com as mudanças recomendadas, ate o feature_validator retornar positivo.

Importante: a cada novo ciclo o validador irá validar toda a feature novamente, não apenas as correções.

## Validar

Essa última etapa não é referente a mudança implementada, ela irá validar o novo estado da aplicação após todas as mudanças realizadas, ela valida todos os USs e CAs do PRD continuam cobertos e coerentes pela suite BDD, executa um teste completo na suite para garantir que tudo continua passando e faz as mesmas validaçoes se nenhuma implementação viola a arquitetura e as ADRs, verifica se não há problemas de segurança ou vazamento de recursos. Nesse caso com um subagnete para cada: prd_validator, regression, arch_validator, security_validator e leaks_validator, todos Opus Medium.

/grill-me para criamos esse harness.

