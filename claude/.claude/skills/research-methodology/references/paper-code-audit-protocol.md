# Protocolo 10: Paper-to-Implementation Audit (4-Source Validation)

**Quando aplicar:** Ao avaliar um paper para implementacao pratica (plugin,
ferramenta, integracao). Antes de escrever uma proposta de implementacao
baseada em um paper, validar claims do paper contra 3 fontes adicionais.

**Fontes obrigatorias (4-source validation):**

1. **Paper (fonte primaria):** ler secoes de metodologia, arquitetura e
   resultados. Extrair claims factuais, equacoes, numeros.
2. **Codigo liberado (GitHub):** verificar se a implementacao corresponde
   ao que o paper descreve. Checar `train_*.py`, `agent.py`, README.
3. **GitHub Issues:** buscar por issues que reportam gaps paper-codigo,
   bugs, limitacoes de escalabilidade. Issues #31 e #34 do Memento
   revelaram gap critico RL vs supervised classification.
4. **Literatura 2026 relacionada:** buscar papers que complementam,
   validam ou superam o paper original. Usar arXiv API com query por
   topicos relacionados + filtro de data recente.

**Procedimento:**

```
Para cada claim estrutural do paper (ex: "usa RL online"):
  1. Localizar a secao relevante no paper
  2. Localizar o arquivo correspondente no codigo
  3. Comparar: a implementacao corresponde a descricao?
  4. Se nao: documentar o gap na secao de limitacoes
  5. Buscar papers de 2026 que oferecam alternativas ou validacao
```

**PITFALL — Ignorar issues abertos:** Issues sem resposta dos autores
sobre gaps paper-codigo sao um sinal de alerta. Documentar que o gap
existe e nao foi esclarecido.

**PITFALL — Assumir que RL no paper = RL no codigo:** Varios papers usam
framework RL como organizacao conceitual, mas implementam classificacao
supervisionada ou heuristics. SEMPRE verificar o codigo de treino.

**PITFALL — Assumir que paper de 2025 e o estado da arte:** Papers de
2026 frequentemente complementam, refinam ou superam achados de 2025.
Sempre buscar literatura posterior com filtro de data recente.

**Output:** Documento markdown em `docs/pesquisas/` com:
- Metadados do paper (autores, DOI, citacoes, licenca)
- Claims do paper vs realidade do codigo
- Issues relevantes do GitHub
- Papers relacionados de 2026
- Proposta de implementacao ajustada pelos achados da auditoria
- Checklist de auditoria ([x] para cada claim verificada)

**Sessao de referencia:** 2026-06-13 — Auditoria Memento (Zhou et al.,
arXiv:2508.16153) revelou gap RL vs supervised, 3 issues criticos sem
resposta, e 6 papers de 2026 que complementam/superam aspectos do design.
Documento resultante: `memento-memory-based-agents-analysis-2026.md`
(28KB, 691 linhas, 12 checkpoints de auditoria).
