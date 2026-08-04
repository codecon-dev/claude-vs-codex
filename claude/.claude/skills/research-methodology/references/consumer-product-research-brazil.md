# Consumer Product Research — Brazilian Market Pattern

Pattern for researching consumer products (smartphones, electronics, appliances) with
Brazilian pricing and availability. Extends Protocol 3 (Hybrid Search) and Protocol 5
(Evidence Buffer) from research-methodology.

## When to Use

- User asks "what's the best X to buy in Brazil" or "compare X models in R$ Y-Z range"
- Product comparison across brands with BR pricing
- Imported vs official Brazil availability assessment

## Phase 1: Market Scan (Parallel Web Search)

Execute 3-4 searches in parallel with query diversification:

1. **General BR market**: "melhor X topo de linha 2026 preço Brasil R$ MIN MAX"
2. **Brand-specific pricing**: "BrandA ModelX BrandB ModelY preço Brasil 2026"
3. **Specs/technical**: "ModelX ModelY specifications comparison 2026"
4. **Availability check**: "ModelX comprar Brasil loja oficial 2026"

Query language: mix of pt-BR (for pricing/availability) and en (for specs/reviews).

## Phase 2: Deep Extraction (web_extract)

Extract from 4+ sources in parallel:

| Source type | Examples | What to extract |
|---|---|---|
| **Official BR product page** | oppo.com.br, mi.com/br, samsung.com/br | Confirmed specs, official MSRP, warranty info |
| **GSMArena** | gsmarena.com | Standardized specs, global pricing reference |
| **BR retailers** | mercadolivre.com.br, amazon.com.br, magazineluiza.com.br | Actual street prices, installment options |
| **Tech news BR** | techtudo.com.br, tudocelular.com, oficinadanet.com.br | BR-specific context, recent price drops, Anatel cert |

## Phase 3: Price Cross-Referencing

For each model, compile prices from 3+ sources:

```
Model: Brand X Model Y
├── Official BR MSRP: R$ X (source: brand.com.br)
├── Mercado Livre: R$ Y (source: mercadolivre.com.br)
├── Amazon BR: R$ Z (source: amazon.com.br)
├── Magazine Luiza: R$ W (source: magazineluiza.com.br)
└── Market type: [OFICIAL BRASIL | IMPORTADO | MERCADO CINZA]
```

**CRITICAL**: Distinguish between:
- **OFICIAL BRASIL**: Sold by brand's BR subsidiary, Anatel certified, full warranty
- **IMPORTADO**: Third-party import, no official warranty, verify 5G bands
- **MERCADO CINZA**: Unofficial channels, lower price, no warranty guarantee

## Phase 4: Comparative Output Structure

Use this structure for final presentation:

### Summary Table (ranked)

| # | Model | Price | Highlight |
|---|---|---|---|
| 1 | Best pick | R$ X | Why it's #1 |

### Detailed Analysis Per Model

For each model, use this template:

```
### N. BRAND MODEL — One-Line Summary

**Price: R$ X-Y (variant) — MARKET TYPE**

| Spec | Detail |
|---|---|
| Processor | ... |
| ... | ... |

[Source markers]

**Prós:** ...
**Contras:** ...
**Para quem:** One-line audience description.
```

### Comparison Matrix

| Criterion | Winner | Why |
|---|---|---|
| Best camera | Model X | ... |
| Best performance | Model Y | ... |
| ... | ... | ... |

### Final Recommendation (Top 3)

| Position | Model | Price | For who |
|---|---|---|---|
| 1st | ... | R$ X | One-line use case |

## Pitfalls

1. **MSRP ≠ street price**: Official Brazilian MSRP is often 30-50% above actual street price after launch. Always check Mercado Livre/Amazon for real prices.
2. **Mercado cinza vs oficial**: Phones sold below official MSRP on Mercado Livre may be imports without warranty. Always flag this.
3. **Chinese brands BR availability**: Xiaomi, Oppo, Realme have official BR subsidiaries. OnePlus, Vivo, Honor generally do NOT — their availability is import-only.
4. **Model year confusion**: In mid-2026, 2025 flagships (S25 Ultra, iPhone 16 Pro Max) are heavily discounted. Always mention the model year and whether it's current-gen or previous-gen.
5. **5G band compatibility**: Imported phones may lack BR 5G bands. Flag this for imported models.
6. **Currency conversion trap**: Never convert USD/EUR prices to BRL directly — Brazilian pricing includes taxes (ICMS, II, PIS/COFINS) that can add 60-100%.

## Source Quality Hierarchy (BR Market)

| Tier | Sources | Authority |
|---|---|---|
| 1 — Official | Brand BR sites (samsung.com/br, apple.com/br, motorola.com.br), Anatel | Maximum |
| 2 — Major Retailers | Mercado Livre (official stores), Amazon BR, Magazine Luiza | High |
| 3 — Tech Journalism BR | TechTudo, TudoCelular, Oficina da Net, Canaltech | High |
| 4 — Global Specs | GSMArena, PhoneArena, Notebookcheck | Verified |
| 5 — Social/Video | YouTube reviews, Instagram seller posts | Corroborative only |

## Session Reference

First validated in session 2026-06-05: smartphone flagship comparison across
Samsung, Apple, Xiaomi, RedMagic, Motorola in R$5,000-6,500 range.
~20 web_search calls, ~12 web_extract calls across 3 research rounds.
Output: 8 models ranked with detailed specs, prices from 3+ sources each,
comparative matrix, and final top-3 recommendation.
