# Cross-Project Contribution Audit Protocol

Protocolo para planejar contribuições de código de um projeto A para um
projeto B quando ambos estão em domínios sobrepostos (ex: dois plugins
Rust para compressão de contexto). Validado em 4 passes de revisão
(18 rodadas totais) durante o planejamento de port `gustavo-style-core →
Headroom` (Jun/2026).

## Pré-requisitos

- Ambos os projetos usam a mesma linguagem core (Rust, Python, etc.)
- Bindings diferentes (napi-rs vs PyO3) são aceitáveis — a lógica core é portável
- Ambos os repositórios são open-source e clonáveis

## Fases

### Fase 0 — Mapeamento de domínios

1. **Listar módulos do projeto fonte** com contagem de linhas verificada
   (NUNCA estimar de memória — usar `find` + `wc -l` ou script Python)
2. **Classificar cada módulo** em 4 categorias:
   - **Portável direto**: mesmo domínio, preenche lacuna real
   - **Portável com adaptação**: mesmo domínio, mas projeto alvo tem solução parcial
   - **Domínio diferente**: fora do escopo do projeto alvo (ex: security vs compression)
   - **Infraestrutura**: não é feature final
3. **Identificar módulos "competidores"**: o projeto alvo já tem solução equivalente?

### Fase 1 — Auditoria do projeto alvo

1. **Clonar o repositório** (`git clone --depth 1`)
2. **Ler arquivos de arquitetura**: Cargo.toml/pyproject.toml, CHANGELOG, LIMITATIONS/ARCHITECTURE docs
3. **Verificar claims de documentação contra código fonte**:
   - Features "ativas" podem estar desabilitadas por padrão (ex: `enable_code_aware: bool = False`)
   - Componentes "existentes" podem estar aposentados (ex: LLMLingua-2 retired in v0.9.x)
   - Dependências podem estar em camada diferente da esperada (ex: tree-sitter no Python, não no Rust)
4. **Verificar processo de contribuição**: CONTRIBUTING.md, labels de issues, convenções de PR
5. **Verificar releases recentes**: frequência, direção, bugs conhecidos

### Fase 2 — Priorização

Para cada módulo portável, avaliar:

| Critério | Peso | Como medir |
|---|---|---|
| Chance de aceitação | 40% | Ataca problema documentado? É enhancement ou feature standalone? Compete com solução existente? |
| Impacto | 30% | Economia de tokens, qualidade de contexto, prevenção de falhas |
| Complexidade | 20% | Linhas novas, dependências novas, acoplamento com código existente |
| Diferenciação | 10% | É único ou "mais do mesmo"? Tem respaldo em literatura 2026? |

### Fase 3 — Verificação de literatura

Para cada claim no documento:
1. **Papers com arXiv ID**: verificar abstract no arXiv.org
2. **Papers sem arXiv ID**: buscar no Google Scholar por título + autores
3. **Números específicos** (91.8%, +8.8pp): verificar se o abstract contém os números ou se vêm de comentários de código fonte
4. **Claims de indústria** (65% context drift): verificar fonte primária (blog vs peer-reviewed)
5. **Adicionar ressalvas** para claims não-verificáveis ou de fonte única

### Fase 4 — Consistência interna

1. Verificar que TODOS os números de versão são consistentes entre seções
2. Verificar que claims sobre o mesmo tópico em seções diferentes não se contradizem
3. Verificar que claims na tabela-resumo batem com o corpo do texto
4. Script: `grep -n "v[0-9]" documento.md | sort` para encontrar version tags residuais

## Anti-padrões específicos

1. **Estimar linhas de código de memória**: Erro típico de 2-3×. SEMPRE verificar filesystem.
2. **Assumir que feature documentada = feature ativa**: Verificar flags de enable/disable no código.
3. **Assumir que dependência está na camada esperada**: Tree-sitter pode estar no Python, não no Rust.
4. **Confundir CHANGELOG [Unreleased] com versão released**: Verificar tags git ou releases page.
5. **Citar componente aposentado como ativo**: Verificar git log por "retired", "removed", "deprecated".
6. **Deixar version tags residuais**: Após renomear v3.0→v4.0, verificar TODAS as ocorrências.

## Referência da sessão

Sessão 2026-06-16 — Planejamento de port `gustavo-style-core → Headroom`.
18 rodadas em 4 passes. Documento final: v5.0, 20 páginas, 14 papers verificados.
Headroom v0.25.0 clonado e auditado. ~55.000 linhas Rust verificadas.

Achados críticos da auditoria:
- CodeCompressor do Headroom desabilitado por padrão desde v0.25.0 (40% sintaxe inválida)
- LLMLingua-2 aposentado na v0.9.x (substituído por Kompress-v2-base ModernBERT)
- Tree-sitter é Python-only no Headroom (ast-grep-cli), não está no Rust core
- Headroom não tem CONTRIBUTING.md nem labels de "good first issue"
- `--code-graph` do Headroom integra codebase-memory-mcp (competidor para call graph interno)
