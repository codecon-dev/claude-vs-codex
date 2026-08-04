# PDF Download Workflow — Multi-Source Fallback Pattern

Padrão testado e validado durante pesquisa para projeto acadêmico (Jun 2026). 
Ordem de preferência para download de papers acadêmicos.

## Ordem de Tentativa

### 1. arXiv MCP Server (tentar primeiro)
```
mcp_arxiv_download_paper(paper_id="XXXX.XXXXX")
```
- Prós: download + extração markdown, cache local em `~/.arxiv-mcp-server/papers/`
- Contras: falha com "HTML version not available" se o paper não tem versão HTML; 
  requer `pip install arxiv-mcp-server[pdf]` para fallback PDF
- Cache: papers baixados em sessões anteriores são acessíveis offline via `mcp_arxiv_read_paper`

### 2. curl direto do arXiv PDF (fallback imediato)
```bash
curl -sL -o OUTPUT.pdf "https://arxiv.org/pdf/XXXX.XXXXX"
```
- Confiável para qualquer paper no arXiv
- Timeout recomendado: 120s para papers grandes (>10MB)
- Verificar resultado com `file OUTPUT.pdf` — deve retornar "PDF document"
- Se retornar "HTML document": paper não está no arXiv ou URL errada

### 3. arXiv HTML endpoint (se PDF falhar)
```bash
curl -sL -o OUTPUT.pdf "https://www.arxiv.org/pdf/XXXX.XXXXXv1"
```
- Notar `www.arxiv.org` (não `arxiv.org`) e sufixo `v1`
- Funciona quando o redirect do domínio principal falha

### 4. Página pessoal do autor (para papers atrás de paywall)
- Buscar por `authors.pdf` no Google Scholar ou página pessoal
- Ex: `lucaneg.github.io/papers/IEEEA24.pdf`
- Verificar com `file` — páginas de erro retornam HTML

### 5. Site da conferência (para papers open-access)
- NDSS: `https://www.ndss-symposium.org/wp-content/uploads/YYYY-paperID-paper.pdf`
- Nature: `https://www.nature.com/articles/DOI.pdf`
- USENIX: geralmente disponível na página do paper

### 5b. Site da revista (para papers com paywall duplo — Springer/IEEE → site próprio gratuito)

Algumas revistas chinesas e de outras regiões disponibilizam PDFs gratuitos no site da própria
revista, mesmo quando o mesmo paper tem paywall no SpringerLink/IEEE Xplore.

**Science China Information Sciences (Springer paywall → SCIS gratuito):**
```
http://scis.scichina.com/en/YEAR/ARTICLE_ID.pdf
```
Ex: `http://scis.scichina.com/en/2025/160101.pdf` → Agent4Vul (Jie et al., 2025)
- O SpringerLink cobra acesso, mas o SCIS serve o PDF gratuitamente
- Verificar primeiro se o paper está listado em `scis.scichina.com/en/YYYY/ID.pdf`

### 5c. Apenas repositório GitHub (paper sem PDF público)

Alguns papers (especialmente de conferências menores ou submissões recentes) existem apenas
como repositório GitHub, sem PDF disponível publicamente.
- Ex: Park & Yang (2026) — AANN 2026, apenas `github.com/sungmoon2/HLF_Chaincode_VulnDetect_LocalLM`
- NÃO tentar gerar PDF a partir do código fonte — documentar como referência sem PDF
- Incluir no mapeamento com nota: "PDF não disponível publicamente — repositório GitHub apenas"

### 6. Paywall — documentar, não insistir
Se os passos 1-5 falharem, o paper está atrás de paywall (ACM, IEEE, Elsevier).
- NÃO tentar bypass — é perda de tempo
- Documentar no arquivo de artigos não baixados
- Opções legítimas: VPN institucional, ResearchGate (solicitar ao autor), IRIS (repositórios universitários)

## Verificação de Integridade

SEMPRE verificar após download:
```bash
file paper.pdf
# Deve retornar: "PDF document, version X.Y"
# Se retornar: "HTML document" → download falhou (página de erro/redirecionamento)
```

PDFs muito pequenos (< 20KB) são suspeitos — verificar com `file`.

## Anti-Padrões

- NÃO usar `mcp_arxiv_download_paper` repetidamente após erro 429 (rate limit) — esperar 60s
- NÃO tentar download de papers com paywall via curl — retorna HTML de login
- NÃO confiar em PDFs com tamanho < 5KB — são páginas de erro
- NÃO usar `web_extract` para baixar PDFs — extrai texto, não o binário
- NÃO encadear múltiplos `curl` com `&&` — se o usuário bloquear UM comando, TODOS falham.
  Prefira comandos separados ou use `for id in ...; do curl ...; done` (shell loop não é chain)
- NÃO tentar `curl` para o mesmo arquivo duas vezes na mesma cadeia — o segundo sobrescreve o primeiro

## Exemplo de Fluxo Completo

```bash
# Paper: arXiv:2506.09501 (Nondeterminism in LLM Inference)
# Passo 1: tentar MCP
mcp_arxiv_download_paper("2506.09501")  # → erro: HTML not available

# Passo 2: curl direto
cd /path/to/pdfs/arxiv
curl -sL -o 2506.09501.pdf "https://arxiv.org/pdf/2506.09501"
file 2506.09501.pdf  # → "PDF document, version 1.5" ✓

# Paper: Detection of Phantom Reads (Unipr, atrás de paywall)
# Passos 1-3 falharam → Passo 4: página do autor
curl -sL -o Phantom_Reads.pdf "https://lucaneg.github.io/papers/IEEEA24.pdf"
file Phantom_Reads.pdf  # → "PDF document, version 1.4" ✓
```

## Pastas de Destino

Organizar PDFs por origem em subpastas:
- `arxiv/` — papers com ID arXiv
- `icse/`, `ndss/`, `usenix/` — conferências específicas
- `ieee-sp/`, `ieee/` — IEEE
- `acm/` — ACM
- `nature-sr/`, `elsevier/` — editoras
- Nome de arquivo: `ID.pdf` para arXiv, `AutorAno_Venue_Descricao.pdf` para outros
