# Paper Synthesis — Sintese de Literatura para Artigos SBC

Skill para sintetizar multiplos papers em uma secao coesa de trabalhos
relacionados. Pressupoe que os papers ja foram descobertos (use
`literature-discovery`) e lidos (use `systematic-reading-pipeline`).

## Quando usar

- Apos discovery: "Tenho 20 papers, como organiza-los na secao 2?"
- Ao escrever trabalhos relacionados: "Como estruturar a narrativa?"
- Ao receber feedback: "O professor pediu para reagrupar os trabalhos"

## Passo 1: Clusterizacao Tematica

Agrupe os papers em 3-5 clusters tematicos. Cada cluster = 1 subsecao.

### Estrategias de agrupamento

| Estrategia | Quando usar | Exemplo |
|-----------|-------------|---------|
| **Por metodo** | Papers usam abordagens distintas | "Heuristicas Classicias", "ML Supervisionado", "LLMs" |
| **Por problema** | Papers atacam subproblemas diferentes | "CVRP", "VRPTW", "Roteirizacao Dinamica" |
| **Por paradigma** | Papers tem filosofias diferentes | "Otimizacao Exata", "Heuristicas", "Meta-heuristicas" |
| **Por cronologia** | Area tem evolucao clara | "Fundacoes (pre-2020)", "Deep Learning (2020-2023)", "LLMs (2024+)" |

### Validacao dos clusters

- [ ] Cada paper pertence a exatamente 1 cluster
- [ ] Cada cluster tem 3-8 papers (se tiver <3, fundir com outro; se >8, dividir)
- [ ] Clusters sao mutuamente exclusivos (um paper nao deveria estar em dois)
- [ ] Ordem dos clusters faz sentido narrativo (fundacoes → state of art)

## Passo 2: Extracao de Claims por Cluster

Para cada cluster, extraia os claims que serao usados na narrativa.

### Template por cluster

```
CLUSTER: [nome]
PAPERS: [chave1, chave2, ...] (N papers)

CLAIM CENTRAL DO CLUSTER:
  Qual a mensagem unificadora? (1 frase)

PAPERS EM ORDEM NARRATIVA:
  1. [chave] → [P] problema, [S] solucao, [R] resultado principal
  2. [chave] → [P] problema, [S] solucao, [R] resultado principal
  ...

LACUNAS DO CLUSTER:
  - O que este cluster NAO resolve?
  - Quais limitacoes sao recorrentes?

CONTRADICOES INTER-CLUSTER:
  - Ha papers no cluster que se contradizem?
  - Ha resultados conflitantes?
```

## Passo 3: Identificacao de Lacunas Transversais

Cruze os clusters para identificar lacunas que nenhum cluster resolve:

### Template de lacunas

```
LACUNA 1: [descricao]
  - Clusters afetados: [A, B]
  - Evidencia: [paper X nao cobre Y; paper Z reporta limitacao W]
  - Oportunidade: [como nosso trabalho preenche esta lacuna]

LACUNA 2: ...
```

### Tipos de lacunas

- **Metodologica:** Nenhum paper tentou abordagem X
- **Benchmark:** Dataset/benchmark Y nunca foi usado
- **Comparativa:** Metodos A e B nunca foram comparados diretamente
- **Escala:** Nenhum paper testou em instancias grandes (>X)
- **Generalizacao:** Metodo funciona so em condicoes restritas

## Passo 4: Estrutura Narrativa

Monte a estrutura da secao de trabalhos relacionados:

```
\section{Trabalhos Relacionados}

\subsection{[Cluster 1: Nome]}
  Paragrafo 1: Contexto e importância do tema
  Paragrafo 2: Papers fundacionais (P/S/R)
  Paragrafo 3: Papers recentes (P/S/R)

\subsection{[Cluster 2: Nome]}
  ...

\subsection{[Cluster N: Nome]}
  ...

\subsection{Lacunas e Posicionamento}
  Paragrafo: Sintese das lacunas identificadas
  Paragrafo-Ponte: Como a Secao 3 (Metodologia) aborda estas lacunas
```

### Regras narrativas

- **Primeiro paragrafo de cada subsecao:** Contextualiza o cluster (1-2 frases)
- **Papers em ordem:** Fundacionais → recentes, OU simples → complexos
- **Transicoes:** Ultimo paragrafo de cada subsecao antecipa a proxima
- **Densidade:** 1-2 frases por paper (P/S/R condensado)
- **Citacao:** `\cite{chave}` imediatamente apos cada claim

## Passo 5: Tabela Comparativa

Gere a tabela LaTeX que consolida TODOS os papers.

### Template (page-wide para tabelas longas)

```latex
\begin{table*}[ht]
\centering
\caption{Trabalhos relacionados: sintese comparativa.}
\label{tab:relacionados}
\footnotesize
\begin{tabular}{p{2.2cm} p{1.8cm} p{3.5cm} p{2.5cm} p{2.5cm}}
\toprule
\textbf{Abordagem} & \textbf{Ano} & \textbf{Metodo} &
\textbf{Resultado Principal} & \textbf{Limitacao} \\
\midrule
% Cluster 1
\cite{key1} & 2026 & Descricao... & Metrica... & Limitacao... \\
\cite{key2} & 2025 & Descricao... & Metrica... & Limitacao... \\
\midrule
% Cluster 2
\cite{key3} & 2024 & Descricao... & Metrica... & Limitacao... \\
\bottomrule
\end{tabular}
\end{table*}
```

### Regras para a tabela

- Coluna "Resultado Principal": SEMPRE quantitativo com contexto
- Coluna "Limitacao": a principal fraqueza ou restricao do trabalho
- Use `\midrule` entre clusters para separacao visual
- ORDEM: mesma ordem dos clusters na narrativa
- Inclua surveys, benchmarks e taxonomias (nao so frameworks)

## Passo 6: Paragrafo de Lacunas

Escreva o paragrafo final da secao:

### Template

```latex
A despeito dos avancos, a literatura revisada aponta lacunas
recorrentes: (i)~\cite{fonte1,fonte2} [lacuna 1];
(ii)~\cite{fonte3} [lacuna 2]; e (iii)~\cite{fonte4,fonte5}
[lacuna 3]. Essas lacunas motivam a proposta metodologica
da Secao~\ref{sec:metodologia}, que [breve descricao de como
a proposta aborda as lacunas].
```

### Checklist do paragrafo

- [ ] Cada lacuna tem suporte em citacao (nao e opiniao)
- [ ] Conecta explicitamente com a Secao de Metodologia
- [ ] Nao introduce novos papers nao discutidos antes
- [ ] Usa hedging apropriado ("sugere", "indica", "aponta")

## Integracao com Outras Skills

```
literature-discovery  →  paper-synthesis  →  sbc-pre-submission-review
(acha papers)             (organiza e escreve)  (revisa e valida)
        │                        │
        └── bib-validator ───────┘
           (valida .bib)
```

## Pitfalls

- **NAO agrupe por similaridade superficial:** "Usam redes neurais" nao e
  um cluster util. Agrupe pelo PROBLEMA que resolvem.
- **NAO esqueca papers "inconvenientes":** Papers que contradizem sua
  hipotese sao os mais importantes para a credibilidade da revisao.
- **NAO reuse a mesma frase para papers diferentes:** Cada paper merece
  uma descricao unica que capture sua contribuicao especifica.
- **NAO deixe a tabela para depois:** A tabela forcA voce a ser preciso
  sobre o que cada paper realmente contribuiu. Faca-a ANTES de escrever
  os paragrafos.
