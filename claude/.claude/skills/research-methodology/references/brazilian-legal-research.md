# Domínio: Pesquisa Jurídica Brasileira (2026)

Quando a tarefa envolver verificação de referências legais brasileiras
(contratos, pareceres, artigos do CC, CPC, leis especiais), seguir
este protocolo adicional.

## Princípio: Toda referência legal deve ser verificada

NUNCA confiar em conhecimento interno sobre o texto de uma lei.
Leis brasileiras mudam com frequência (ex: CC art. 406 foi alterado
pela Lei 14.905/2024 em ago/2024). O que era verdade em 2023 pode
não ser em 2026.

## Fluxo de verificação

Para cada artigo citado em um documento jurídico:

1. **Buscar vigência:** `web_search("[lei] artigo [N] 2026 vigência")`
2. **Buscar alterações:** `web_search("[lei] artigo [N] alteração 2025 2026")`
3. **Buscar jurisprudência:** `web_search("artigo [N] [código] STJ 2026")`
4. **Confirmar redação atual:** `web_extract` do Planalto ou Jusbrasil
5. **Verificar súmulas:** STJ e STF podem ter súmulas que interpretam o artigo

## Referências notórias que mudaram (2024-2026)

| Norma | Mudança | Quando |
|-------|---------|--------|
| CC art. 406 | Lei 14.905/2024: juros não convencionados = Selic - IPCA | 30/08/2024 |
| Lei 14.133/2021 | Nova lei de licitações (substitui 8.666/93) | Transição até 2024 |

## Armadilhas comuns

- **CC art. 397 ≠ vencimento antecipado:** Art. 397 é sobre mora
  automática. Vencimento antecipado (aceleração de parcelas) é cláusula
  penal contratual (arts. 421-A, 408-416).
  
- **CDC em B2B:** Não é "não aplicável" automaticamente. A teoria
  finalista mitigada do STJ admite CDC se comprovada vulnerabilidade.
  Para software como insumo profissional, a exclusão é sólida, mas
  deve ser justificada ("insumo para atividade-fim, não destinatário final").

- **"Posse" para software:** Posse é para bens corpóreos (CC, direito
  das coisas). Software é propriedade intelectual (Lei 9.609/98).
  Usar "licença de uso", não "posse".

- **Súmula 300/STJ título executivo:** A confissão de dívida é título
  executivo AUTÔNOMO — mesmo que o contrato original fosse inválido,
  a confissão permanece executável. Mas PRECISA de 2 testemunhas
  (CPC art. 784, III). Sem testemunhas = sem executividade.

## Ferramentas

- `web_search` com query: `"[artigo]" "[código]" 2026`
- `web_extract` em páginas do Planalto (planalto.gov.br) para texto oficial
- `web_search` com `site:jusbrasil.com.br` para jurisprudência
- `web_search` com `site:stj.jus.br` para súmulas e temas repetitivos
