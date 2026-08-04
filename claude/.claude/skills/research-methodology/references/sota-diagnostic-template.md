# SOTA Diagnostic Report Template

Template usado no Projeto Glauco (Jun 2026) para transformar pesquisa
bibliográfica em implementações concretas.

## Fluxo

1. **Pesquisa multi-fonte:** arxiv (cs.SE, cs.CR, cs.AI) + web search + papers citados
2. **Classificação:** papers por relevância (lidos na íntegra vs abstracts)
3. **Mapeamento SOTA vs projeto:** tabela comparativa (dimensão × estado atual × SOTA × gap)
4. **Recomendações priorizadas:** TIER 1 (alto impacto, baixo esforço) → TIER 3 (planejar V2)
5. **Implementação:** cada recomendação mapeada para arquivos específicos + fonte bibliográfica

## Estrutura do Relatório

```
I.   SOTA Landscape (papers com [V] verificado, [I] inferido, [?] incerto)
II.  Diagnóstico Projeto vs SOTA (tabela de gaps)
III. Recomendações Priorizadas (impacto × esforço)
IV.  Síntese (forças, alinhamento, gaps)
```

## Critérios de Priorização

- TIER 1: impacto documentado em paper (ex: adversarial critique → -73% FNs), < 50 linhas
- TIER 2: requer novo módulo ou > 100 linhas
- TIER 3: matemático/cosmético ou esforço > 2 dias

## Papers-Chave (Jun 2026)

| Paper | Arxiv | Técnica Central | Impacto |
|-------|-------|----------------|---------|
| Phoenix | 2604.19012 | Gherkin behavioral contracts | F1 0.825 → 0.563 |
| CodeX-Verify | 2511.16708 | Submodularity proof | +39.7pp multi-agent |
| SPECA | 2604.26495 | Pipeline-phase traceable | 15/15 vulns |
| AgentFixer | 2603.29848 | 15 failure-detection tools | near-frontier reliability |
| ICSE 2026 | Weissberg/Pirch | Code metrics as proxy | comparável a LLMs |
