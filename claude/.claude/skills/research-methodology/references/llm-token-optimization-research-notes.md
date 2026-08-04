# LLM Token Optimization — Condensed Research Notes

> Extraído de pesquisa multi-round (7 ciclos CRITIC+Reflexion) em Jun 2026.
> Documento completo: `~/.config/opencode/docs/pesquisas/llm-token-optimization-sota-2026.md`
> PDF: `~/.config/opencode/docs/pesquisas/llm-token-optimization-sota-2026.pdf`

## Key Finding: Token Optimization Taxonomy

4 camadas, da mais superficial à mais profunda:

| Camada | Dependência | Savings Típicos |
|--------|------------|-----------------|
| Server-side | Provider | 50-90% input |
| Pré-LLM (compressão) | NENHUMA | 40-85% input |
| Arquitetura (routing, context eng) | Parcial | 40-80% custo |
| Inferência (host próprio) | SIM | 2-3.6× throughput |

## Técnicas com Zero Perda de Qualidade (plugin-ready)

1. **Verbatim Compaction** — 50-70% input savings, zero alucinação. Deleta linhas de baixo sinal, preserva o resto idêntico. Morph Compact: 3,300+ tok/s, 98% verbatim accuracy.
2. **Tool Schema Lazy-Load** — 85% overhead reduction. Stubs de 1-2 linhas em vez de schemas completos.
3. **Tool Result Offloading** — 50-70% contexto. Outputs >2K tokens → disco, substituídos por path + preview.
4. **Prompt Caching (Anthropic/OpenAI)** — 80-90% input. Prefix-based; ordem dos blocos é crítica.
5. **Semantic Caching** — 50-80% chamadas. GPTCache/Redis. Threshold inicial: 0.85-0.92 cosine.
6. **Tokenizer Choice** — 10-35% tokens. Opus 4.7 usa +35% tokens vs Opus 4.6.

## Research Patterns That Worked

- **Multi-pass CRITIC+Reflexion**: 7 rodadas em documento único. Cada rodada = re-read completo + busca direcionada para gaps + verificação de claims + correções. Eficaz para documentos de referência que serão usados como base de decisão.
- **Claim-by-claim verification**: Verificar cada número, cada nome de autor, cada arXiv ID contra fonte primária. NÃO confiar em citações de papers que citam outros papers.
- **Scope boundary declaration**: Declarar explicitamente o que está FORA do escopo (ex: compressão multimodal) evita que o documento tente cobrir tudo e perca profundidade.
- **Progressive source building**: Começar com busca paralela (5-6 queries), depois busca sequencial para gaps. Acumular fontes no buffer antes de escrever.

## Common Pitfalls in Token Optimization Research

- **LLMLingua em código** — corrupção de sintaxe. NUNCA usar token-level pruning em código.
- **Confundir compaction (deleção) com compression (encoding) com summarization (reescrita)** — apenas compaction garante fidelidade verbatim.
- **Timestamp no system prompt** — quebra prompt caching completamente.
- **Modelos grandes para compressão** — Size-Fidelity Paradox (arXiv:2602.09789): modelos MAIORES comprimem PIOR.
- **Esquecer que o tokenizer importa** — Opus 4.7 tokenizer usa +35% tokens. Migração entre versões requer recálculo de custos.

## Key Papers (18 papers, todos com autores verificados)

| Paper | Ano | ID |
|-------|-----|-----|
| LLMLingua (Jiang et al.) | 2023 | arXiv:2310.05736 |
| Selective Context (Li et al.) | 2023 | arXiv:2310.06201 |
| Lost in the Middle (Liu et al.) | 2023 | arXiv:2307.03172 |
| ICAE (Ge et al.) | 2024 | arXiv:2307.06945 |
| StreamingLLM (Xiao et al.) | 2024 | arXiv:2309.17453 |
| Cross-Layer KV Sharing (Brandon et al.) | 2024 | arXiv:2405.12981 |
| IACC (Hou et al.) | 2024 | arXiv:2408.15491 |
| Prompt Compression Survey (Li, Liu, Su, Collier) | 2025 | arXiv:2410.12388 |
| Cascade Routing (Dekoninck, Baader, Vechev) | 2025 | arXiv:2410.10347 |
| Token Reduction Survey (Kong et al.) | 2025 | arXiv:2505.18227 |
| Model Routing Survey (Moslem, Kelleher) | 2026 | arXiv:2603.04445 |
| Size-Fidelity Paradox (Guo et al.) | 2026 | arXiv:2602.09789 |
| Speculative Decoding Energy (Dutta et al.) | 2026 | arXiv:2602.09113 |
| Agent Skills (Xu et al.) | 2026 | arXiv:2602.12430v3 |
