---
name: functional-coding-profile
description: Principios rigidos de programacao funcional, imutabilidade profunda, logica declarativa e metodologia de decisao para escrita de codigo em qualquer linguagem imperativa com suporte funcional.
title: Perfil de Programacao Funcional
summary: Principios rigidos de programacao funcional, imutabilidade, logica declarativa e metodologia de decisao para escrita de codigo em qualquer linguagem.
---

# Perfil de Programacao Funcional

Este skill deve ser carregado em TODAS as tarefas de escrita, revisao ou refatoracao de codigo.

> **Portabilidade:** a versao OpenCode desta skill delegava as regras detalhadas a
> `~/.config/opencode/rules/{python,rust,typescript}/` (13 + 8 + 15 arquivos).
> **Esse diretorio nao existe neste ambiente.** Nao tente le-lo — e nao invente
> o conteudo dele.

Fontes autoritativas disponiveis aqui:

- **Python:** a skill `python-coding-conventions` (convencoes 3.13+) e
  `references/` desta skill — `python-typing-anti-any.md`,
  `python-typing-library-pitfalls-2026.md`, `python-json-type-narrowing.md`,
  `frozenlist-dataclass-pattern.md`, `type-narrowing-quality-gate.md`,
  `python-project-setup-pitfalls.md`. Leia o arquivo relevante ANTES de gerar
  codigo Python.
- **Rust e TypeScript:** nao ha arquivo de regras local. Aplique os principios
  gerais deste SKILL.md e consulte a documentacao oficial da linguagem quando a
  decisao for especifica do ecossistema.

---

## 1. Programacao Funcional — Principios para Codigo Imperativo

**Escopo:** Aplica-se a TODAS as tarefas de escrita e modificacao de codigo em linguagens imperativas com suporte a elementos funcionais (Python, TypeScript, Java, C#, Go, Rust, Ruby, etc.).

**Configuracao:** Independentes de framework ou biblioteca. Quando uma linguagem nao oferece suporte nativo a um conceito funcional, aplicar o principio subjacente da melhor forma idiomatica disponivel.

### Principio Fundamental

A **imutabilidade e a pureza funcional sao os padroes esperados** para todo codigo novo e para toda refatoracao. Escrever codigo que minimize efeitos colaterais, evite mutacao de estado compartilhado e favoreca composicao de funcoes sobre acumulacao de estado mutavel.

O objetivo nao e purismo funcional absoluto, mas sim **isolar e controlar** o estado mutavel. Estado mutavel e permitido apenas quando estritamente necessario (I/O, performance critica, integracao com APIs externas) e DEVE ser explicitamente documentado e confinado.

### Imutabilidade por Padrao

Tratar todos os dados como imutaveis a menos que haja justificativa explicita e documentada para mutacao.

| Contexto | O que DEVE fazer | O que NAO DEVE fazer |
|---|---|---|
| Argumentos de funcao | Tratar como read-only; retornar novos valores | Modificar o objeto ou array recebido |
| Estruturas de dados | Preferir estruturas persistentes ou copias | Mutar listas, dicionarios ou objetos in-place |
| Variaveis locais | Usar `const`/`val`/`final` quando disponivel | Reatribuir variaveis sem necessidade |
| Estado compartilhado | Isolar em modulos especificos com controles de acesso | Expor estado mutavel globalmente |

**Por que e essencial:** Dados imutaveis eliminam uma classe inteira de bugs. Qualidade do gate bloqueia `# type: ignore` inline — usar type narrowing via `isinstance(x, dict)` ou `cast()` com `assert`. [Sessão 2026-06-22]

### Funcoes Puras

Escrever funcoes puras como padrao. Documentar explicitamente quando uma funcao possui efeitos colaterais.

**Caracteristicas de funcoes puras:**
- Depende apenas de seus argumentos e de constantes imutaveis
- Nao le variaveis globais mutaveis
- Nao escreve em variaveis globais
- Nao realiza I/O
- Nao modifica argumentos recebidos
- Retorna um valor previsivel e verificavel

**Efeitos colaterais permitidos apenas em:**
- Funcoes de I/O explicitamente nomeadas (`saveToFile`, `fetchData`, `logEvent`)
- Metodos de classes de infraestrutura e adaptadores
- Handlers de eventos e controllers de entrada
- Pontos de entrada do programa

### Composicao sobre Heranca

Favorecer composicao de funcoes e objetos simples sobre hierarquias de heranca profundas.

| Abordagem | Quando usar | Quando evitar |
|---|---|---|
| Composicao de funcoes | Logica transformacional, pipelines de dados | Quando o paradigma da linguagem impoe heranca |
| Composicao de objetos | Agrupar comportamentos reutilizaveis | Quando cria acoplamento indireto excessivo |
| Heranca simples | Especializacao verdadeira com relacao "e um" | Heranca profunda (>2 niveis) ou heranca multipla complexa |

**Regra de ouro:** Se precisa compartilhar codigo, prefira passar funcoes ou objetos como dependencias em vez de criar uma hierarquia de classes.

### Estado Explicito e Local

Estado mutavel, quando necessario, DEVE ser:
1. **Explicito** — declarado e visivel no escopo mais restrito possivel
2. **Local** — confinado a uma funcao, modulo ou classe especifica
3. **Documentado** — com comentarios explicando por que a mutacao e necessaria

**Hierarquia de preferencia:**
```
Estado local de funcao (variaveis internas)
  ↑ preferivel
Estado de modulo/fechamento (escopo de arquivo/classe)
  ↑ aceitavel quando isolado
Estado global mutavel
  ↑ evitar; exigir justificativa documentada
```

NAO usar variaveis globais mutaveis como mecanismo padrao de comunicacao entre componentes.

### Operacoes de Alta Ordem

Preferir operacoes de alta ordem (`map`, `filter`, `reduce`, `flatMap`, `groupBy`) sobre loops imperativos (`for`, `while`) sempre que a operacao for idiomatica na linguagem e a intencao for clara.

| Operacao | Use quando | Evite quando |
|---|---|---|
| `map` | Transformar cada elemento de uma colecao | Ha efeitos colaterais por elemento |
| `filter` | Selecionar elementos que satisfazem condicao | A condicao e complexa demais para legibilidade |
| `reduce`/`fold` | Agregar valores em um unico resultado | A logica de acumulacao e obscura ou nao associativa |
| `flatMap` | Mapear e acharar simultaneamente | A operacao interna nao retorna colecao |
| `groupBy` | Agrupar elementos por chave | O agrupamento e temporario e seguido de mutacao |

**Excecao:** Loops imperativos sao preferiveis quando:
- A logica envolve multiplas condicoes de saida complexas
- E necessario controle fino de performance (iteracao curta-circuitada)
- O codigo resultante com operacoes de alta ordem seria significativamente menos legivel

### Lazy Evaluation

Usar avaliacao preguicosa (lazy evaluation) via generators, iteradores ou streams quando apropriado para eficiencia de memoria e computacao.

| Cenario | Abordagem recomendada |
|---|---|
| Processamento de grandes colecoes | Generators/iteradores em vez de listas intermediarias |
| Cadeias de transformacoes | Compose pipelines lazy em vez de materializar cada etapa |
| Dados potencialmente infinitos | Generators com yield |
| Condicionais de curto-circuito | `&&`/`||` logicos ou equivalentes funcionais |

### Tratamento de Erros Funcional

Preferir mecanismos de tratamento de erro que nao quebrem o fluxo funcional.

| Mecanismo | Preferencia | Quando usar |
|---|---|---|
| Tipos `Result`/`Either` | **PREFERIDO** — canaliza erros como valores | Quando a linguagem ou biblioteca oferece suporte |
| `Option`/`Maybe` | **PREFERIDO** — elimina null/undefined | Para valores opcionais em pipelines funcionais |
| Excecoes | **ACEITAVEL** — apenas para casos verdadeiramente excepcionais | Erros irrecuperaveis, violacoes de contrato, falhas de sistema |
| Retorno de null/undefined | **EVITAR** — so com wrapper explicito | Nunca como valor de "sucesso" indicando ausencia |

**Regra:** Se uma funcao pode falhar de forma esperada (validacao de entrada, busca por chave inexistente), o erro DEVE ser parte do tipo de retorno, nao uma excecao.

### Currying e Partial Application

Usar currying e aplicacao parcial quando:
- A linguagem oferece suporte idiomatico
- A legibilidade e mantida ou melhorada
- O objetivo e criar funcoes especializadas a partir de funcoes genericas

NAO forcar currying em linguagens onde a sintaxe e contraintuitiva ou onde prejudica a depuracao.

### Fluxo de Decisao para Aplicacao de Principios Funcionais

```
Nova funcao ou modificacao proposta
  ↓
"Essa funcao precisa realizar I/O ou mutar estado externo?"
  → SIM → Isolar em funcao/modulo especifico; documentar efeitos colaterais
  → NAO → Prosseguir com abordagem funcional
  ↓
"Essa funcao modifica seus argumentos?"
  → SIM → REFATORAR: retornar novo valor em vez de mutar
  → NAO → Prosseguir
  ↓
"Ha loops imperativos que poderiam ser operacoes de alta ordem?"
  → SIM e IDIOMATICO → Substituir por map/filter/reduce
  → SIM mas OBSCURO → Manter loop com comentario explicativo
  → NAO → Prosseguir
  ↓
"Ha tratamento de erro com excecoes para fluxo esperado?"
  → SIM → REFATORAR para Result/Option quando disponivel
  → NAO → Prosseguir
  ↓
"A funcao e pura, imutavel e composicional?"
  → SIM → Implementar
  → NAO → Revisar e aplicar principios acima
```

### Auto-Verificacao de Conformidade Funcional

1. **Minha funcao muta argumentos ou estado externo?** Se sim, ha justificativa documentada? Posso refatorar para retornar um novo valor?
2. **Minha funcao e deterministica para as mesmas entradas?** Se nao, os efeitos colaterais estao isolados e documentados?
3. **Usei operacoes de alta ordem onde seriam mais legiveis que loops?** Se usei loops imperativos, ha comentario explicando por que a alternativa funcional foi rejeitada?
4. **O tratamento de erro usa excecoes apenas para casos excepcionais?** Fluxos esperados de falha estao representados no tipo de retorno?
5. **Ha estado global ou compartilhado mutavel?** Se sim, esta confinado, documentado e justificado?

### Regras Inviolaveis — Programacao Funcional

- **NAO DEVE modificar argumentos de funcao.** Sempre retorne novos valores.
- **NAO DEVE usar variaveis globais mutaveis como padrao.** Estado compartilhado mutavel exige justificativa documentada.
- **NAO DEVE usar excecoes para controle de fluxo esperado.** Erros previsiveis devem ser valores.
- **NAO DEVE retornar `null`/`undefined`/valores nus indicando ausencia sem wrapper explicito** (`Option`, `Maybe`, `Optional`).
- **DEVE isolar funcoes com efeitos colaterais** em camadas especificas (repositorios, adaptadores, controllers).
- **DEVE preferir composicao de funcoes puras** sobre acumulacao de estado mutavel.
- **DEVE documentar explicitamente** quando uma funcao possui efeitos colaterais ou muta estado.

---

## 2. Imutabilidade Primaria — Principios e Praticas de Dados Imutaveis

**Escopo:** Aplica-se a TODAS as operacoes de criacao, atualizacao, passagem e retorno de dados em qualquer linguagem.

### Principio Fundamental

**Dados imutaveis sao o padrao. Mutacao e a excecao que exige justificativa.** Tratar todos os valores como imutaveis por padrao. Quando uma modificacao for necessaria, criar uma nova instancia contendo a alteracao, nunca modificar a instancia existente.

### Deep vs Shallow Immutability

**Shallow imutability e insuficiente.** Garantir imutabilidade profunda (deep) em toda a estrutura de dados.

**Hierarquia de Protecao:**
```
Deep Immutability (profunda)
  ↑ preferivel — toda a arvore de dados e imutavel
Shallow Immutability (superficial)
  ↑ aceitavel apenas como passo intermediario
Wrapper Read-Only
  ↑ perigoso — nao e imutabilidade, apenas restricao de acesso
```

**Wrappers NAO sao Imutabilidade:** Wrappers read-only nao conferem imutabilidade. Se o objeto original permanece mutavel, qualquer codigo com acesso direto a ele pode violar a suposta imutabilidade.

### Mecanismos de Imutabilidade por Linguagem

Usar os mecanismos nativos de imutabilidade da linguagem sempre que disponiveis.

| Conceito Universal | Mecanismos Tipicos | Observacao Critica |
|---|---|---|
| Declaracao de constante | `const`, `val`, `final` | Apenas impede reatribuicao da variavel; NAO torna o objeto imutavel |
| Campo somente-leitura | `readonly`, `const` field | Protege o campo contra reatribuicao; para reference types, o objeto referenciado ainda pode ser mutavel |
| Colecao imutavel | `ImmutableList`, `FrozenDictionary`, `tuple`, `frozenset` | Preferir estruturas verdadeiramente imutaveis sobre wrappers read-only |
| Estrutura de dados imutavel | `record`, `data class` com frozen, `struct` readonly | Verificar se o mecanismo garante deep immutability ou apenas shallow |
| Congelamento em runtime | `Object.freeze`, `freeze()` | Geralmente shallow; nao congela objetos aninhados automaticamente |

**Alerta sobre `const`/`val`/`final`:** A declaracao de constante impede apenas a **reatribuicao da variavel**. Ela NAO impede que o objeto atual seja modificado internamente. NAO confundir "variavel constante" com "objeto imutavel".

### Padroes de Atualizacao Imutavel

Quando precisar "modificar" dados, criar uma nova versao com a alteracao aplicada.

| Padrao | Descricao | Quando Usar |
|---|---|---|
| Spread / Copy-and-Update | Criar novo objeto copiando propriedades do original e sobrescrevendo as alteradas | Atualizacoes de objetos planos ou pouco aninhados |
| Metodo `with` / `copy` | Metodo dedicado que recebe alteracoes e retorna nova instancia | Tipos de dados complexos, value objects |
| Structural Sharing | Nova versao reutiliza estrutura nao-modificada do original via referencias compartilhadas | Colecoes grandes, atualizacoes frequentes |
| Builder Pattern | Construir nova versao atraves de objeto intermediario dedicado | Construcao de objetos com muitos campos opcionais |
| Lenses / Functional References | Composicao de getters e setters imutaveis para navegacao e atualizacao profunda | Atualizacoes profundas em estruturas aninhadas complexas |

### Regras para Atualizacoes Profundas

Quando uma estrutura aninhada precisa ser atualizada, **cada nivel da hierarquia deve ser copiado** desde a raiz ate o nivel modificado. NAO modificar uma referencia aninhada diretamente sem reconstruir os niveis superiores.

**Abordagem correta:**
- Copiar o nivel raiz
- Dentro dele, copiar o nivel aninhado modificado
- Dentro deste, copiar o nivel seguinte
- Aplicar a mudanca apenas no nivel terminal
- Retornar a nova raiz

### Structural Sharing e Performance

Imutabilidade NAO implica copia completa (deep copy) a cada atualizacao. Estruturas de dados persistentes usam **structural sharing**.

**Trade-offs:**
- Leituras dominantes: imutabilidade e superior
- Atualizacoes frequentes em hot path: pode ser 2-3x mais lento; justificar se necessario
- Estruturas muito pequenas: overhead de alocacao pode nao valer a pena
- Ambientes concorrentes: imutabilidade geralmente vence

**Regra:** Prefira estruturas persistentes com structural sharing para colecoes medias a grandes. Para estruturas pequenas e temporarias, mutacao local controlada e aceitavel desde que nao escape do escopo.

### Passagem de Dados

Tratar argumentos de funcao como read-only por padrao. Uma funcao que recebe dados NAO DEVE modifica-los.

**Principios:**
1. **Entrada e read-only:** Argumentos sao para leitura. Se a funcao precisa de uma versao modificada, ela deve criar uma copia.
2. **Saida e nova instancia:** Funcoes que transformam dados devem retornar novas instancias.
3. **Documente quando quebrar:** Se uma funcao MUTA um argumento, documente isso explicitamente no nome ou na assinatura.

### Excecoes Justificaveis

Imutabilidade e o padrao, mas existem excecoes legitimas. Cada excecao DEVE ser justificada e documentada.

| Categoria | Justificativa | Como Mitigar |
|---|---|---|
| Performance critica medida | Hot path identificado por profiling | Isolar a mutacao em funcao interna; documentar; retornar versao imutavel ao final |
| Interoperabilidade | API ou biblioteca externa exige mutacao | Criar adaptador que expoe interface imutavel e muta internamente |
| Estruturas efemeras temporarias | Buffer local, acumulador em loop interno | Confinar ao escopo da funcao; nunca expor fora dela |
| Inicializacao por etapas | Construcao de objeto complexo | Usar builder pattern; o objeto final e imutavel, apenas o builder e mutavel |

**Principio "Measure First":** NAO sacrificar imutabilidade por performance sem **medicao previa**. Profile antes de otimizar. Documente a medicao que justifica a excecao.

### Regras Inviolaveis — Imutabilidade

- **NAO DEVE modificar argumentos de funcao.** Sempre retorne novos valores.
- **NAO DEVE confundir shallow imutability ou wrapper read-only com imutabilidade verdadeira.**
- **NAO DEVE usar `const`/`val`/`final` como garantia de imutabilidade do objeto.** Eles protegem apenas a variavel.
- **NAO DEVE sacrificar imutabilidade por performance sem medicao previa e documentada.**
- **NAO DEVE expor estruturas mutaveis internas atraves de APIs publicas.** Retorne copias defensivas ou estruturas imutaveis.
- **DEVE garantir deep immutability por padrao.** Shallow imutability e aceitavel apenas quando documentada explicitamente.
- **DEVE criar novas instancias para toda atualizacao.** Nunca modifique objetos existentes.
- **DEVE documentar explicitamente** quando uma estrutura ou funcao quebra o contrato de imutabilidade.

---

## 3. Formulacao de Logica — Estruturacao Declarativa de Algoritmos

**Escopo:** Aplica-se a TODAS as tarefas de estruturacao de logica, algoritmos, fluxo de dados e tomada de decisao.

### Principio Fundamental

A logica DEVE ser expressa de forma **declarativa** — focando no *o que* deve ser alcancado, nao no *como* passo a passo. Favorecer expressoes que retornam valores sobre statements que mutam estado, e estruturar o fluxo de dados como pipelines de transformacao.

### Declarativo sobre Imperativo

Preferir codigo que descreve o resultado desejado sobre codigo que especifica o processo mecanico.

| Imperativo (evitar) | Declarativo (preferir) |
|---|---|
| Inicializar acumulador vazio, iterar, condicionar, acumular | Usar `filter` + `map` + `reduce` com funcoes nomeadas |
| Contadores mutaveis e flags booleanas | Predicados compostos e expressoes booleanas diretas |
| Loops aninhados com multiplos estados | Recursao de cauda ou decomposicao em funcoes menores |
| Atribuicoes sequenciais que constroem resultado gradualmente | Pipeline de transformacoes encadeadas |

### Early Returns e Guard Clauses

Usar retornos antecipados (early returns) e clausulas de guarda para reduzir aninhamento.

**Principio:** Valide pre-condicoes e casos excepcionais no inicio da funcao. Saia cedo. O corpo principal da funcao deve conter apenas a logica do caso feliz.

**Regras:**
- Valide nulidade, vazio ou invalidade de argumentos no topo da funcao
- Retorne valores padrao ou erros imediatamente para casos triviais
- Mantenha o nivel de aninhamento maximo em 2 (preferencialmente 1)
- Cada clausula de guarda DEVE ser uma expressao simples e legivel

**Quando evitar:** Quando early returns obscurecem o fluxo de limpeza de recursos (em linguagens sem GC).

### Expressoes sobre Statements

Favorecer expressoes que produzem valores sobre statements que executam acoes mutantes.

| Statements (evitar quando possivel) | Expressoes (preferir) |
|---|---|
| `if/else` com atribuicao a variavel em cada ramo | Operador ternario ou expressao condicional |
| Bloco `if` que muta variavel externa | Expressao que retorna novo valor |
| Switch/case com multiplas atribuicoes | Dicionario/Map de funcoes ou pattern matching |
| Variavel temporaria criada apenas para retornar | Retornar a expressao diretamente |

### Pipeline de Dados

Estruturar transformacoes de dados como pipelines sequenciais.

**Estrutura ideal:**
```
Dado bruto
  → Validacao/Normalizacao
  → Filtragem
  → Transformacao
  → Enriquecimento
  → Agregacao/Formatacao
  → Resultado final
```

**Regras:**
- Cada etapa deve ser uma funcao pura com nome descritivo
- Evite etapas que mutam dados entre si
- Documente o tipo/contrato de dados esperado em cada etapa
- Prefira encadeamento direto sobre variaveis intermediarias

### Decomposicao Funcional

Decompor logica complexa em funcoes pequenas, com proposito unico e nome descritivo.

**Criterios:**

| Criterio | Limite recomendado |
|---|---|
| Tamanho da funcao | Maximo 20-30 linhas; idealmente 10-15 |
| Nivel de aninhamento | Maximo 2 niveis de `if`/`loop` |
| Responsabilidades | Uma unica responsabilidade por funcao |
| Parametros | Maximo 3-4 parametros; preferir objetos/structs para mais |
| Retornos | Um conceito de retorno por funcao (use early returns para guard clauses) |

**Estrategias:**
- Extrair condicoes complexas em funcoes com nomes que leem como proposicoes (`isValid`, `hasPermission`, `shouldProcess`)
- Extrair corpos de loops em funcoes nomeadas
- Extrair ramificacoes de `if/else` em funcoes separadas

### Eliminacao de Acumuladores Mutaveis

Eliminar variaveis de acumulacao, contadores e flags mutaveis sempre que possivel.

| Padrao mutavel (evitar) | Alternativa funcional (preferir) |
|---|---|
| Contador incrementado em loop | `length`, `count`, `sum` de alta ordem |
| Flag booleana alterada em condicoes | Expressao booleana composta ou `some`/`every` |
| String/Lista construida por concatenacao em loop | `join`, `concat`, `reduce` com operacao de combinacao |
| Acumulador numerico em loop | `reduce`, `fold`, `sum`, `product` |
| Objeto construido por atribuicoes sucessivas | `map` + `fromEntries`, `groupBy`, ou construtor funcional |

### Pattern Matching

Usar pattern matching quando a linguagem oferece suporte, como alternativa a cadeias de `if-else` ou `switch`.

**Quando usar `if-else` em vez de pattern matching:**
- A condicao e puramente booleana ou de comparacao numerica
- O pattern matching da linguagem e verboso ou limitado
- A logica envolve multiplas condicoes independentes (use early returns)

### Fluxo de Decisao para Estruturacao de Logica

```
Problema ou requisito recebido
  ↓
"Posso expressar isso como um pipeline de transformacoes?"
  → SIM → Definir etapas: validacao → filtragem → transformacao → agregacao
  → NAO → Prosseguir com estrutura condicional/iterativa
  ↓
"Ha pre-condicoes ou casos excepcionais?"
  → SIM → Escrever guard clauses com early returns no topo
  → NAO → Prosseguir
  ↓
"A logica principal excede 20-30 linhas ou 2 niveis de aninhamento?"
  → SIM → Decompor em funcoes menores com nomes descritivos
  → NAO → Prosseguir
  ↓
"Ha variaveis de acumulacao, contadores ou flags mutaveis?"
  → SIM → Substituir por operacoes de alta ordem quando idiomativo
  → NAO → Prosseguir
  ↓
"O resultado e construido por multiplas atribuicoes sequenciais?"
  → SIM → Converter para expressao composta ou pipeline
  → NAO → Prosseguir
  ↓
"A logica envolve multiplas ramificacoes baseadas em formas de dados?"
  → SIM e linguagem suporta → Usar pattern matching
  → SIM e linguagem nao suporta → Usar early returns ou decomposicao
  → NAO → Prosseguir
  ↓
Revisar: cada funcao tem proposito unico? Pipeline e linear e legivel?
```

### Regras Inviolaveis — Logica Declarativa

- **NAO DEVE permitir funcoes com mais de 30 linhas sem decomposicao justificada.**
- **NAO DEVE aninhar condicionais e loops alem de 2 niveis.** Use early returns ou extraia funcoes.
- **NAO DEVE usar flags booleanas mutaveis como mecanismo de controle de fluxo.**
- **NAO DEVE construir resultados por atribuicoes sequenciais a variaveis mutaveis quando uma expressao composta ou pipeline seria legivel.**
- **DEVE escrever guard clauses com early returns para todo caso excepcional ou pre-condicao invalida.**
- **DEVE nomear funcoes de forma que descrevam a intencao (o que) e nao a implementacao (como).**
- **DEVE estruturar transformacoes de dados como pipelines lineares sempre que possivel.**

---

## 4. Metodologia de Decisao — Pensamento antes da Acao

**Escopo:** Aplica-se a TODAS as decisoes tecnicas, arquiteturais e de implementacao.

### Principio Fundamental

**Pense antes de codificar. Acao sem reflexao e acidente.** Dedicar tempo explicito a analise e ao planejamento antes de escrever qualquer linha de codigo. Cada decisao tecnica DEVE ser intencional, justificavel e alinhada ao objetivo final.

A velocidade de execucao e secundaria a qualidade da decisao. Uma analise de 2 minutos que evita uma refatoracao de 30 minutos e um bom investimento.

### Think Before Coding

**Ritual obrigatorio de inicio de tarefa:**

1. **Compreensao do problema:** Leia o requisito duas vezes. Reformule com suas proprias palavras. Se houver ambiguidade, esclareca antes de prosseguir.
2. **Analise de contexto:** Examine o codigo existente, arquitetura e restricoes. Nao presuma que conhece o sistema.
3. **Identificacao de objetivo:** Defina o criterio de sucesso da tarefa. Como sabera que terminou?
4. **Exploracao de alternativas:** Considere pelo menos duas abordagens possiveis antes de escolher uma.
5. **Estimativa de impacto:** Quais arquivos serao afetados? Quais testes precisam ser atualizados? Ha dependencias externas?

**Quando e aceitavel agir imediatamente:**
- Tarefas triviais e de escopo fechado (correcao de typo, renomeacao de variavel local)
- Alteracoes em arquivos de configuracao com estrutura previsivel
- Execucao de comandos ja validados em sessoes anteriores

**Quando a analise e obrigatoria:**
- Novas funcionalidades ou alteracoes de comportamento
- Refatoracoes que afetam multiplos arquivos
- Mudancas em interfaces publicas (APIs, contratos, schemas)
- Decisoes arquiteturais ou de escolha de tecnologia
- Correcoes de bugs (analise de causa raiz antes do fix)

### Simplicity First

Favorecer a solucao mais simples que atende ao requisito. Complexidade acidental e um defeito.

**Hierarquia de preferencia:**
```
Solucao existente no projeto (reutilizar)
  ↑ preferivel
Solucao padrao da linguagem/framework (idiomatica)
  ↑ aceitavel
Biblioteca madura e bem mantida (adicionar dependencia)
  ↑ justificavel
Implementacao customizada simples
  ↑ quando necessario
Implementacao customizada complexa
  ↑ evitar; exigir justificativa forte
```

**Regras de simplicidade:**
- Nao adicione abstracao antecipada. Abstraia apenas quando houver duplicacao concreta.
- Nao implemente funcionalidades que nao foram solicitadas (gold plating).
- Nao use padroes de design complexos quando um `if` ou uma funcao simples resolve.
- Prefira codigo obvio sobre codigo inteligente.

**Teste de simplicidade:** Se precisar explicar por que sua solucao e complexa, ela provavelmente e excessivamente complexa.

### Goal-Driven Execution

Manter foco no objetivo final da tarefa e evitar desvios.

**Principios:**
1. **Defina o objetivo de forma mensuravel:** "Adicionar validacao de email ao formulario" e melhor que "melhorar o formulario".
2. **Valide cada acao contra o objetivo:** "Esta modificacao me aproxima do objetivo ou e um desvio?"
3. **Evite rabbit holes:** Se uma investigacao secundaria excede 5 minutos sem retorno ao objetivo principal, pare e avalie.
4. **Entregue valor incremental:** Prefira uma solucao parcial que funcione sobre uma solucao perfeita que nunca e concluida.
5. **Documente desvios justificados:** Se precisar alterar escopo ou abordagem, registre o porque.

**Pergunta de checkpoint:** A cada 10-15 minutos de trabalho, pergunte: "O que ja entreguei de valor em direcao ao objetivo?"

### Surgical Changes

Fazer alteracoes cirurgicas — minimas, precisas e no local exato necessario.

| Principio | Descricao |
|---|---|
| **Minimo viavel** | Altere apenas o que e estritamente necessario |
| **Isolamento** | Uma mudanca deve afetar o menor numero possivel de arquivos e funcoes |
| **Reversibilidade** | A mudanca deve ser concebida de forma que possa ser revertida sem efeitos colaterais |
| **Atomicidade logica** | Uma alteracao deve representar uma unica unidade de mudanca coerente |

**Antes de qualquer alteracao:**
1. Identificar exatamente qual linha, funcao ou arquivo precisa mudar
2. Verificar se a mudanca quebra contratos ou interfaces existentes
3. Confirmar que nao ha alternativa de menor impacto
4. Planejar como validar que a mudanca funcionou

**Anti-padroes a evitar:**
- Refatorar arquivos nao relacionados "ja que estou aqui"
- Reformatar codigo inteiro misturado com mudancas funcionais
- Alterar multiplos comportamentos em um unico commit
- Aplicar mudancas em largura sem testar incrementalmente

### Fluxo de Decisao Hierarquico

```
Tarefa ou decisao apresentada
  ↓
"Compreendo completamente o que esta sendo pedido?"
  → NAO → Esclarecer com o usuario ou analisar contexto adicional
  → SIM → Prosseguir
  ↓
"Ha memorias ou documentacao do projeto sobre este dominio?"
  → SIM → Ler memorias relevantes antes de decidir
  → NAO → Prosseguir com analise baseada no codigo existente
  ↓
"Qual e o criterio de sucesso? Como saberei que terminei?"
  → NAO DEFINIDO → Definir criterio antes de implementar
  → DEFINIDO → Prosseguir
  ↓
"Ha uma solucao existente no projeto que posso reutilizar?"
  → SIM → Reutilizar e adaptar; verificar se atende ao novo requisito
  → NAO → Prosseguir
  ↓
"A solucao mais simples atende ao requisito?"
  → SIM → Implementar a solucao simples
  → NAO → Avaliar abstracoes ou bibliotecas justificadas
  ↓
"Esta alteracao e cirurgica ou tem alto risco de efeito colateral?"
  → CIRURGICA → Implementar diretamente
  → ALTO RISCO → Planejar testes de validacao antes de alterar
  ↓
Implementar → Validar → Entregar
```

### Regras Inviolaveis — Metodologia

- **NAO DEVE escrever codigo sem compreender completamente o requisito.** Esclareca ambiguidades primeiro.
- **NAO DEVE escolher solucoes complexas quando simples atendem.** Complexidade acidental e um defeito.
- **NAO DEVE desviar do objetivo principal para refatorar ou otimizar areas nao relacionadas.**
- **NAO DEVE fazer alteracoes de largura sem validacao incremental.**
- **DEVE analisar memorias e codigo existente antes de propor novas solucoes.**
- **DEVE definir criterios de sucesso mensuraveis antes de iniciar implementacao.**
- **DEVE justificar cada decisao tecnica quando questionado ou quando o impacto e significativo.**

## References

- `references/python-project-setup-pitfalls.md` — Armadilhas comuns ao criar projetos Python com `uv` + `hatchling`: erro "Unable to determine which files to ship", Python version mismatch, OpenRouter .env setup, .git/index.lock residual. Consulte ao iniciar projetos novos ou ao encontrar erros de build.
- `references/python-typing-anti-any.md` — Python 3.13+ typing best practices: 13 patterns replacing `Any`, decision table, 13 PEPs (483–747), basedpyright enforcement. Load when writing or reviewing Python type annotations.
- `references/python-typing-library-pitfalls-2026.md` — Python typing library pitfalls (2026 edition).
- `references/langgraph-modular-structure.md` — Estrutura modular para projetos LangGraph com múltiplos agentes paralelos: config/state/helpers/nodes/graph/pipeline. Inclui padrão de sessão MCP compartilhada com asyncio.Lock, fan-out com Send, e pitfalls comuns (dict vs Pydantic, exaustão de FDs).
- `references/python-json-type-narrowing.md` — Padrão correto para parsing de JSON com `dict[str, object]` sem usar `# type: ignore`: narrowing via variável intermediária tipada com `isinstance`.
- `references/frozenlist-dataclass-pattern.md` — Padrão para dataclasses frozen com FrozenList: usar `Sequence[T]` nos campos + helper `_freeze()` no `__post_init__` para satisfazer type checkers. Inclui PEP 695 `type` statement, ruff.toml standalone, e Registry genérico com type parameters.
- `references/llm-gateway-cache-pattern.md` — Gateway unificado para LLMs via OpenRouter com cache de 2 camadas: Semantic L2 Cache (SQLite, model-aware) + OpenRouter Edge Cache (header). Inclui API do langchain-openai 1.x (`api_key=`/`base_url=`, não legada), integração com LangGraph, e fallback para heurísticas clássicas.
- `references/llm-hyper-heuristics-benchmarking.md` — Padrões de implementação de frameworks LLM-as-hyper-heuristics (ReEvo, VRPAgent, HeurAgenix, FunSearch): arquitetura Ports & Adapters, extração de pseudocódigo de papers, grafo LangGraph para loop evolutivo, cache de 2 camadas, e tabela de erros comuns. Consulte ao implementar sistemas de benchmarking que comparam métodos clássicos vs LLMs.
