# VSCode Extension Supply Chain Attack Landscape (2025-2026)

Pesquisa compilada em Mai 2026 apos o GitHub breach (3,800 repos
internos exfiltrated). Fontes: Phoenix Security, Aikido, Wiz,
The Hacker News, Infosecurity Magazine, ReversingLabs, Unit42,
CSA Research Note, OpenCVE, Reddit, Hacker News.

---

## Timeline de Incidentes

### 2025
- **Fev**: 19 extensoes maliciosas usam dependencia npm trojanizada
  (`path-is-absolute`, 9bi downloads legitimos). Malware escondido
  em node_modules. [ReversingLabs]
- **Jan-Set**: Campanha "TigerJack": 11+ extensoes com keylogger
  (500ms delay), minerador CoinIMP, backdoor com eval() a cada 20min.
  17k+ downloads. [Koi Security]
- **Jul**: PR malicioso contamina extensao legitima via dep harmful.
  [ReversingLabs]
- **Out**: Wiz Research: 100+ extensoes vazaram PATs. 550+ secrets
  em 500+ extensoes. Inclui tokens OpenAI, AWS, GitHub, GCP.
  85k-100k+ installs expostos. [Wiz]
- **Nov**: "SHA1-Hulud": segunda onda Shai-Hulud com wiper +
  harvesting aprimorado. [Tenable, Unit42]
- **Dez**: Extensoes maliciosas disfarcadas de tema dark e
  assistente AI; roubam screenshots. [The Hacker News]

### 2026
- **Mar**: Axios (npm) comprometido. [Unit42]
- **29 Abr**: "Mini Shai-Hulud" 3a onda. PRIMEIRA VEZ npm + PyPI
  simultaneos. 172 pacotes, 404 versoes maliciosas. Atinge SAP,
  TanStack, Mistral AI, UiPath, Guardrails AI. Persistencia via
  .claude/settings.json e .vscode/tasks.json. [CSA, Wiz, Snyk]
- **11 Mai**: TanStack: 373 versoes maliciosas, 169 pacotes.
  PRIMEIRO worm npm com SLSA Build Level 3 valido. [StepSecurity]
- **12-13 Mai**: TeamPCP publica codigo fonte do Mini Shai-Hulud
  no GitHub. $1k XMR bounty. Copycats em 17 Mai. [FalconFeeds]
- **18 Mai**: nrwl.angular-console (Nx Console) v18.95.0 backdoored.
  2.2M installs, verified publisher. 2,777 bytes JS injetados.
  11 MINUTOS no ar. [Phoenix Security, Aikido, Wiz]
- **19 Mai**: GitHub detecta acesso nao autorizado.
- **20 Mai**: GitHub confirma: ~3,800 repos internos exfiltrated.
  TeamPCP oferece dados a partir de $50k. [Phoenix Security]

---

## Vetores de Ataque

1. **Conta publisher comprometida** (PAT roubado) → push malicioso
2. **Dependencia npm maliciosa** empacotada na extensao
3. **npm lifecycle scripts** (postinstall, preinstall) → execucao
4. **tasks.json com runOn: "folderOpen"** → execucao ao abrir projeto
5. **PR malicioso** em projeto legitimo
6. **GitHub Actions workflow compromise** (cache poisoning + OIDC)
7. **Worm auto-propagante**: rouba tokens → infecta e republica

---

## Por Que VSCode e Tao Vulneravel

1. **Sem sandbox**: Extensoes rodam com privilegios totais do usuario
2. **Auto-update silencioso**: Publisher comprometido = push para
   toda base instalada sem acao do usuario
3. **Verified Publisher = falso positivo**: So verifica dominio,
   nunca audita codigo
4. **EDR nao enxerga**: EDR escaneia binarios; extensoes sao texto
5. **Janela de ataque em minutos**: Deteccao ~18 min, ataque so
   precisa de minutos

---

## Escala

- Deteccoes ReversingLabs: 27 (2024) → 105 (10 meses de 2025)
  = crescimento de ~289%
- Mini Shai-Hulud: 170+ pacotes, 518M+ downloads cumulativos
- Nx Console/GitHub: 3,800 repos, $50k+ ransom
- JFrog 2026 Report: 451% aumento em pacotes npm maliciosos

---

## Alternativas (GUI, Maio 2026)

Consenso das comunidades (Reddit r/github, r/programming, r/ZedEditor,
HN 1054 pts):

1. **Zed** (gratuito) — Mais recomendado como substituto. Rust + GPU,
   sandboxed extensions, disable_ai toggle. Zero CVEs aplicaveis com
   hardening (sem extensoes + sem AI).
2. **JetBrains** (pago/community) — Segundo mais mencionado. Enterprise
   security (SOC 2, Trust Center). Zero incidentes de supply chain
   documentados no marketplace.
3. **Sublime Text** ($99) — Para maximalistas de isolamento. Binario
   nativo offline. Package Control descentralizado.

Lapce, ecode, CudaText, Kate — mencionados em blog posts mas quase
invisiveis nas comunidades organicas.

---

## Mitigacoes (VSCode)

- `extensions.autoUpdate: false`
- `task.allowAutomaticTasks: "off"`
- Reduzir extensoes ao minimo absoluto
- Allowlist enterprise (`extensions.allowed`, VS Code 1.96+)
- Minimum age blocking (48h)
- Private extension marketplace
