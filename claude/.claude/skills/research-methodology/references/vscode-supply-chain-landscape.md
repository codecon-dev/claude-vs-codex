# VSCode & IDE Extension Supply Chain Attack Landscape (2025-2026)

> Compiled: May 30, 2026. Sources validated against Phoenix Security,
> Aikido, The Hacker News, Infosecurity Magazine, Wiz Research,
> ReversingLabs, Palo Alto Unit42, CSA Research Notes, Snyk, StepSecurity.

## Key Incidents Timeline

### 2025
- **Feb**: 19 malicious VSCode extensions using trojanized npm dependency
  (`path-is-absolute`, 9B+ legitimate downloads). Malware hidden in
  `node_modules`. [ReversingLabs]
- **Jan-Sep**: TigerJack campaign: 11+ extensions with keystroke logger,
  CoinIMP cryptominer, backdoor (eval remote JS every 20 min).
  17,000+ downloads before takedown. [Koi Security]
- **Jul**: Malicious PR contaminates legitimate extension via harmful
  dependency. [ReversingLabs]
- **Oct**: Wiz Research: 100+ extensions leaked PATs (Marketplace +
  Open VSX). 550+ secrets across 500+ extensions. One PAT = push
  malware to entire install base (85k-100k+ installs). Tokens
  included OpenAI, AWS, GitHub, GCP. [Wiz]
- **Nov**: SHA1-Hulud: second wave of Shai-Hulud campaign with wiper
  and improved credential harvesting. [Tenable, Unit42]
- **Dec**: Malicious extensions masquerading as premium dark theme and
  AI coding assistant; steal screenshots and data. [The Hacker News]
- **2025 total**: ReversingLabs detected 105 malicious VSCode
  extensions in first 10 months (vs 27 in all of 2024). +289% YoY.

### 2026
- **Mar**: Axios (npm) compromised via stolen token. [Unit42]
- **Apr 29**: Mini Shai-Hulud third wave: FIRST TIME npm AND PyPI
  compromised simultaneously. 172 packages, 404 malicious versions.
  Hits SAP, TanStack, Mistral AI, UiPath, Guardrails AI. Persistence
  via AI agent config files (`.claude/settings.json`,
  `.vscode/tasks.json`). [CSA Research Note, FalconFeeds, Wiz, Snyk]
- **May 11**: Mini Shai-Hulud hits TanStack: 373 malicious versions,
  169 packages. FIRST npm worm with valid SLSA Build Level 3
  attestation. Self-spreading via stolen tokens. [StepSecurity, Snyk]
- **May 12-13**: TeamPCP publishes FULL Mini Shai-Hulud source code
  on GitHub with $1,000 XMR bounty. Copycats confirmed May 17.
  [FalconFeeds, OX Security]
- **May 18**: nrwl.angular-console (Nx Console) v18.95.0 backdoored.
  2.2M installs, verified publisher. 2,777 bytes of JS injected.
  Live window: 11 MINUTES. GitHub employee installs it.
  [Phoenix Security, Aikido, Wiz]
- **May 19**: GitHub detects unauthorized access.
- **May 20**: GitHub confirms: ~3,800 internal repositories
  exfiltrated. TeamPCP offers data starting at $50,000.
  [Phoenix Security, DevOps.com]

## Why VSCode Is the Prime Target

1. **No sandbox**: Extensions run with full user privileges (filesystem,
   terminal, env vars, clipboard, network access). Unlike browsers or
   mobile apps, no isolation exists. [Vicarius, Security Blue Team]

2. **Silent auto-update**: Publisher compromised = malware pushed to
   entire install base without user action. [Ken Muse, Wiz]

3. **Verified Publisher badge is cosmetic**: Only verifies domain
   ownership, never audits code. Nx Console had the badge and 2.2M
   installs. [Vicarius, Aikido, Phoenix Security]

4. **EDR blind spot**: EDR scans compiled binaries for signatures.
   VSCode extensions, npm packages, PyPI are plain-text interpreted
   code — invisible to traditional endpoint detection. [Aikido]

5. **Attack window in minutes**: Community catches in ~18 min, but
   attack only needs minutes. Nx Console v18.95.0 was live for 11
   minutes — enough. [Aikido, Phoenix Security]

6. **NEW: AI agent persistence**: Mini Shai-Hulud introduced
   persistence that survives credential rotation and package
   remediation: injects commands into `.claude/settings.json` and
   `.vscode/tasks.json` with `runOn: "folderOpen"`.
   [CSA Research Note, Phoenix Security]

## Attack Vectors

| Vector | How | Examples |
|--------|-----|----------|
| Compromised publisher | Stolen PAT → push malicious version | Nx Console, @antv |
| Trojanized npm dependency | Malicious package bundled in node_modules | 19 extensions (path-is-absolute) |
| npm lifecycle scripts | postinstall/preinstall auto-execution | Mini Shai-Hulud |
| tasks.json auto-run | `runOn: "folderOpen"` | TasksJacker, PolinRider |
| Malicious PR | Contaminates legitimate project | Jul 2025 incident |
| GitHub Actions compromise | Cache poisoning + OIDC token theft → publish via legitimate pipeline | TanStack (SLSA L3) |
| Worm propagation | Steal npm tokens/GitHub PATs → auto-infect and republish | Shai-Hulud, Mini Shai-Hulud |
| Leaked secrets in .vsix | Hard-coded PATs extractable from extension archives | Wiz Research (550+ secrets) |

## Mitigations

### Individual Developer
- `extensions.autoUpdate: false`
- `task.allowAutomaticTasks: "off"`
- Minimize extensions (prefer built-in features)
- Audit before install: publisher reputation, update frequency
- Pin extension versions

### Enterprise/Organization
- `extensions.allowed` policy (VSCode 1.96+) — allowlist by publisher,
  extension, version, platform
- Private extension marketplace
- Minimum age blocking: block versions published < 48h ago
- Disable auto-update via Group Policy (ADMX templates)
- Centralized extension inventory
- `ignore-scripts=true` in CI `.npmrc`

### Third-Party Tools
- Aikido Device Protection: real-time blocking on device, minimum age
  blocking, automatic fallback to last safe version
- StepSecurity: compromised package detection, cooldown check
- Tenable One: exposure management with runtime tracing

## Alternative Editors (Secure by Architecture)

| Editor | Sandbox | Marketplace | Auto-update | CVE Count | Maturity |
|--------|---------|-------------|-------------|-----------|----------|
| Zed (hardened) | Yes (extensions) | Small (~300) | User control | 7 (patched, AI/extension only) | v1.4.4 |
| JetBrains IDEs | No (plugins full access) | Reviewed | User control | 0 documented | Mature |
| Sublime Text | No (plugins full access) | Community index | Manual only | 0 documented | Mature |
| Lapce | WASI (structural) | Tiny (~20) | Manual | Unknown | v0.4.6 (pre-1.0) |
| VSCode | NO SANDBOX | 60,000+ | Silent auto | Numerous | Mature |
| Cursor/Windsurf | NO SANDBOX (VSCode fork) | Same as VSCode | Silent auto | Same + AI vectors | Mature |

## Key References

- Phoenix Security (2026). "VS Code Extension Malware: How TeamPCP
  Breached GitHub." phoenix.security
- Aikido Security (2026). "GitHub Breached via VS Code Extension."
  aikido.dev
- Wiz Research (2025). "Over 100 VS Code Extensions Exposed
  Developers." The Hacker News
- ReversingLabs (2025). "A New Playground: Malicious Campaigns
  Proliferate from VSCode to npm." reversinglabs.com
- CSA Research Note (2026). "Mini Shai-Hulud: TeamPCP Worm Targets
  AI Developer Toolchain." cloudsecurityalliance.org
- Unit42/Palo Alto Networks (2026). "The npm Threat Landscape."
  unit42.paloaltonetworks.com
- StepSecurity (2026). "Mini Shai-Hulud Is Back: Self-Spreading
  Supply Chain Attack Hits TanStack." stepsecurity.io
