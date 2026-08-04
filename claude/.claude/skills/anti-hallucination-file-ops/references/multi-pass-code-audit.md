# Multi-Pass Code Audit Methodology

## Overview

Single-pass code review encontra ~30-40% dos bugs. Metodologia de 5 passes
iterativos, cada com foco distinto, alcança cobertura muito maior. Cada passe
tem um "modo de lente" — o que procurar e onde olhar.

Baseado em auditoria real de projeto Python+TS (turbovec OpenCode tools) que
encontrou 28 bugs em 5 passes sobre ~1500 LOC.

## Os 5 Passes

### Passe 1: Compatibilidade de Formato e Biblioteca
**Lente:** "As bibliotecas fazem o que assumi que fazem?"

Bugs típicos:
- `fnmatch` não suporta `**` (globstar) — Python <3.13 ou contextos específicos
- API de biblioteca mudou nome de método (ex: `get_sentence_embedding_dimension` → `get_embedding_dimension`)
- Formato de arquivo customizado tem quirks não documentados (ex: CDL `<page N>` vs `<page num="N">`)
- Tipos de retorno inesperados (ex: `Node.text` pode ser `None` para error nodes)

**Onde olhar:** chamadas de biblioteca, parsers de formato, serialização/deserialização.

### Passe 2: Condições de Borda e Validação de Input
**Lente:** "O que acontece com input inválido ou vazio?"

Bugs típicos:
- `k=-1` causa `OverflowError` no backend C
- `embed("")` produz NaN/Inf? (não no sentence-transformers, mas verificar)
- `chunk_id` colide? (SHA-256 truncado a 16 hex = 64 bits — verificar)
- JSONL corrompido (1 linha inválida) crasha load inteiro
- Campo obrigatório ausente em metadados (`entry.pop("id")` KeyError)
- `sys.argv` sem argumentos → IndexError

**Onde olhar:** funções que recebem input externo, CLI entry points, parsers de arquivo.

### Passe 3: Consistência Cross-Language e Interface
**Lente:** "TS e Python concordam sobre a interface?"

Bugs típicos:
- TS defaulta `level="chunk"` mas Python defaulta `level="file"` para modo file
- Descrição do tool lista padrões antigos (sem extensões novas)
- TS passa `file_filter="null"` mas Python espera string `"null"` — verificar
- Args order: TS `Bun.$\`python3.13 ${script} ${arg1} ${arg2}\`` vs Python `sys.argv[1]`, `sys.argv[2]`

**Onde olhar:** arquivos TS tool definitions vs scripts Python, descrições de tools vs defaults reais.

### Passe 4: Atomicidade e Resiliência a Crash
**Lente:** "O que acontece se o processo crashar no meio?"

Bugs típicos:
- `save()` não-atômico: crash durante write = arquivo parcial
- `rename()` atômico em POSIX mas não em Windows (verificar target OS)
- `chunks.jsonl` escrito com `open()+write()` vs `tmp+rename`
- Lock files ausentes para builds concorrentes (race condition benigna neste caso, mas não universalmente)

**Onde olhar:** funções `save()`/`write()`, operações de arquivo multi-step, qualquer coisa que modifica estado persistente.

### Passe 5: Lógica de Classificação e Categorização
**Lente:** "A lógica de classificação cobre todos os casos?"

Bugs típicos:
- `decorated_definition` → `"other"` (deveria ser `"function"`)
- `impl_item` → `"other"` (deveria ser `"class"`)
- `_classify_entity` tem ordem de if/elif que pode mascarar matches
- `entity_type == "class"` controla scope propagation — se errado, scope se perde

**Onde olhar:** funções de classificação, mapeamentos de tipo, switch/match statements.

## Padrões de Bug Encontrados (Taxonomia)

| Passe | Categoria | Contagem | Exemplo |
|-------|-----------|----------|---------|
| 1 | Formato/biblioteca | 6 | fnmatch sem **, API renomeada |
| 2 | Input/borda | 8 | k=-1 crash, JSONL corrompido |
| 3 | Cross-language | 4 | TS/Python default mismatch |
| 4 | Atomicidade | 5 | save não-atômico, meta perdida |
| 5 | Classificação | 5 | decorated → other, scope perdido |

## Sinais de que Passe Adicional é Necessário

- Bug encontrado no passe N → refazer passe N inteiro (não só o bug)
- Bug encontrado em componente compartilhado → auditar TODOS os consumidores
- Fix de bug introduz nova branch de código → testar a nova branch
- Cross-language fix → verificar ambos os lados da interface

## Checklist de Saída

- [ ] Passe 1: todas as chamadas de biblioteca verificadas contra docs/API atual
- [ ] Passe 2: todos os inputs testados com: vazio, negativo, muito grande, corrompido, ausente
- [ ] Passe 3: todas as interfaces TS↔Python verificadas (arg order, defaults, descriptions)
- [ ] Passe 4: todas as operações de arquivo verificadas por atomicidade
- [ ] Passe 5: todas as funções de classificação testadas com todos os tipos conhecidos
- [ ] Testes acumulados: ~50+ testes únicos, todos passando
- [ ] Cada fix validado com teste que falha ANTES do fix e passa DEPOIS
