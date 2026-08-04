# Agent Tool Selection Engineering — Técnicas e Evidências

> Compilado durante diagnóstico de agentes OpenCode ignorando custom tools
> em favor de grep/read (Mai 2026). 12 fontes: OpenCode docs, OpenCode-Book,
> Towards AI, PADISO, HuggingFace, Microsoft Agent Framework, Google ADK,
> Prisme.ai, opencode-tool-search plugin, gist rmk40.

---

## O Problema Nuclear

Agentes recebem ferramentas semânticas superiores (`codebase_query`, `smart_context`,
`repo_map`) mas escolhem `grep`/`read_file` para tarefas que as ferramentas
semânticas resolveriam com 1/6 das chamadas.

---

## Mecanismo: Como o LLM Seleciona Ferramentas

O LLM **não tem** router interno, keyword matcher, ou lógica de seleção
escondida. A decisão é baseada exclusivamente em:

1. **Nome da tool** — o identificador que o modelo vê
2. **Description** — o campo `description` injetado no prompt como parte da tool definition
3. **Parameter schema** — Zod/JSON Schema dos argumentos
4. **System prompt** — instruções no prompt do agente que mencionam ferramentas

[Fonte: Towards AI "The Architect's Blueprint" (Rick Hightower, Mai 2026) —
"There is no hidden routing layer or magical keyword matcher helping Claude
decide which tool to use. The model simply reads the descriptions."]

[Fonte: HuggingFace Custom Tools — "A good tool name and tool description are
very important for the agent to correctly use it. Note that the only information
the agent has about the tool is its name and description."]

[Fonte: Microsoft Agent Framework — "The model selects tools based on their
names and descriptions. A vague description leads to poor tool selection."]

---

## Causas-Raiz de Falha na Adoção de Custom Tools

### Causa 1: System prompt contradiz as ferramentas

Quando o prompt do agente contém instruções como "Leia TODOS os arquivos com
`read_file`", isso tem precedência sobre as descriptions das ferramentas.
O agente obedece literalmente.

**Evidência:** OpenCode prompt assembly pipeline (gist rmk40, opencodebook.xyz
cap 6.4) — quando um agente define `prompt: "{file:./agents/build.md}"`, esse
arquivo **substitui completamente** o prompt do provedor. Toda instrução de
tool usage que estaria no `anthropic.txt` ou `qwen.txt` é descartada.

### Causa 2: System prompt sem hierarquia de ferramentas

Se o prompt não especifica uma hierarquia explícita (decisão tree, tabela de
cenários, anti-padrões), o modelo recai no que conhece melhor do treinamento:
grep e read. Custom tools competem com o peso estatístico de milhões de exemplos.

### Causa 3: Descriptions sem negative bounds

Quando uma custom tool tem description vaga ou sem "Does NOT do X (use Y)",
o LLM não tem informação suficiente para desambiguar entre ela e built-ins
familiares.

[Fonte: Towards AI — "When an MCP server's tool description is thin, the agent
will quietly prefer a built-in tool (like Grep) that has richer documentation,
even when the MCP tool is more capable."]

### Causa 4: Número excessivo de ferramentas

Acima de 8 ferramentas, a seleção degrada para "coin-flip" entre ferramentas
similares.

[Fonte: PADISO — "Instead of seeing all 50 tools in your system, the model
sees only the 3–7 tools relevant to the current workflow step."]

[Fonte: Towards AI — "Cap each specialist at four to five tools. If a specialist
starts to bulge, split it again."]

---

## Técnicas de Correção (ordenadas por eficácia)

### Técnica 1: System Prompt Tool Hierarchy — Eficácia MÁXIMA

Inserir no prompt do agente uma seção dedicada com 3 elementos:

**A. Tabela de prioridade:**
```
Ferramentas Semânticas (PRIMÁRIO para estrutura):
  codebase_query, smart_context, repo_map

Ferramentas Nativas (FALLBACK para texto):
  grep, read_file — apenas para strings literais, regex, não-código
```

**B. Tabela de anti-padrões com consequências:**
```
| ❌ Anti-Padrão               | ✅ Correto                     | Consequência               |
| grep "class Handler"          | codebase_query("onde...")      | Falsos positivos, sem contexto |
| Ler arquivos um por um        | repo_map() + smart_context     | 6+ chamadas vs 1            |
```

**C. Regra de ouro:**
```
Se fez 2+ chamadas textuais consecutivas para entender estrutura,
PARE. Ferramenta semântica resolve em 1 chamada.
```

[Fonte: Google ADK — "Guide Tool Use: Don't just list tools; explain when and
why the agent should use them."]

[Fonte: Prisme.ai — "Include explicit guidance for tool selection in your agent
instructions. Always use the most specific tool for the task."]

### Técnica 2: Negative Bounds nas Descriptions — Eficácia ALTA

Toda description de custom tool deve terminar com "Does NOT do X (use Y)".
Isso cria uma rota de redirecionamento explícita que desambigua contra built-ins.

Template:
```
"Does NOT search for literal strings or regex patterns (use grep for that).
 Does NOT return raw file contents (use read_file for exact line content).
 Does NOT search across the codebase (use codebase_query for that)."
```

[Fonte: Towards AI — "The most effective tool interfaces use negative bounds:
explicitly telling the model what a tool cannot do and pointing it toward the
right alternative. Every description ends with 'Does NOT do X (use Y).' This
is the cheap fix that disambiguates against both the other custom tools and
the built-ins."]

### Técnica 3: Subagent Decomposition (Regra 4-5) — Eficácia ALTA

Dividir agentes com >8 ferramentas em subagentes especializados com 4-5
ferramentas cada. Agrupar por intenção, não por vendor/MCP server.

Exemplo: criar `@build-explore` com apenas 4 tools (`repo_map`, `smart_context`,
`codebase_query`, `ast_snippet`) para a fase de diagnóstico.

[Fonte: Towards AI — "Group tools by intent, not by vendor or MCP server. Cap
each specialist at four to five tools."]

[Fonte: PADISO — "The Any pattern gives the model flexibility within a
constrained set of tools. Instead of seeing all 50 tools, the model sees
only the 3–7 tools relevant to the current workflow step."]

### Técnica 4: Descriptions como Contratos — Eficácia ALTA

Cada description deve responder 3 perguntas:
1. O que esta ferramenta FAZ? (input → output)
2. QUANDO usá-la? (use-this-when sentence)
3. O que ela NÃO FAZ? (negative bounds apontando para alternativa)

[Fonte: Towards AI — "Names encode intent, not category. Each description
states input, output, and a use-this-when sentence. Negative bounds point
sideways."]

### Técnica 5: Tool Choice Forcing — Eficácia MÉDIA-ALTA

Forçar tool específica para cenários determinísticos. No OpenCode, isso equivale
a criar um subagente com uma única tool.

[Fonte: PADISO — "Use the Specific pattern for deterministic steps. If step 1
must happen before step 2, force step 1. Don't let the model choose."]

### Técnica 6: Tool Search / Deferred Loading — Eficácia MÉDIA

Plugin `opencode-tool-search` (M0Rf30) reduz 88-91% do contexto de tool
descriptions, diminuindo o ruído e indiretamente melhorando a seleção. Mas
não resolve o problema de seleção em si — apenas reduz o número de tools
visíveis simultaneamente.

[Fonte: github.com/M0Rf30/opencode-tool-search — "Reduces context usage by
deferring tool descriptions and letting the model discover tools on demand."]

---

## OpenCode: Pipeline de Assembly de Prompt

Entender o pipeline é essencial para diagnosticar problemas de tool selection:

```
1. system.ts → prompt específico do provedor (anthropic.txt, qwen.txt, etc.)
2. system.ts → bloco de ambiente (modelo, dir, plataforma, data)
3. instruction.ts → AGENTS.md, CLAUDE.md, instructions config
4. agent prompt → se o agente tem prompt próprio, SUBSTITUI o do provedor
5. tool registry → built-in tools + .opencode/tool/ + plugins
6. permission filter → remove tools com deny
7. plugin hook → experimental.chat.system.transform
8. llm.ts → assembly final com cache-aware structure
```

**Ponto crítico:** Passo 4 — quando um agente define `prompt: "{file:...}"`,
o conteúdo desse arquivo substitui completamente o prompt do provedor.
Instruções de tool usage do `anthropic.txt`/`qwen.txt` são DESCARTADAS.
O agente só recebe o que está no seu próprio arquivo + AGENTS.md + tool definitions.

[Fonte: gist.github.com/rmk40 — OpenCode prompt construction; opencodebook.xyz cap 6.4]

---

## Checklist de Diagnóstico

Quando um agente ignora custom tools, verificar nesta ordem:

- [ ] O system prompt do agente contém instruções conflitantes?
      (ex: "leia com read_file" em vez de "use smart_context")
- [ ] O system prompt tem hierarquia explícita de ferramentas?
      (tabela de cenários, anti-padrões, regra de ouro)
- [ ] As descriptions têm negative bounds?
      ("Does NOT do X — use Y instead")
- [ ] O agente tem >8 ferramentas?
      (considerar subagent decomposition)
- [ ] As descriptions competem com built-ins familiares?
      (grep/read têm "peso estatístico" do treinamento)
- [ ] O AGENTS.md tem regras comportamentais ou é só referência?
      ("use X instead of Y" vs "X: does Y")

---

## Fontes

1. Towards AI — "The Architect's Blueprint: Why Your AI Agent Keeps Picking
   the Wrong Tool (And How to Fix It)" (Rick Hightower, Mai 2026)
2. PADISO — "Tool Choice Forcing: Auto, Any, and Specific Tool Patterns in
   Production" (2026)
3. HuggingFace — "Custom Tools and Prompts" (docs)
4. Microsoft — Agent Framework "Adding Tools" (learn.microsoft.com)
5. Google ADK — "LlmAgent tools" (github.com/google/adk-docs)
6. Prisme.ai — "Custom Tool Selection" (docs.prisme.ai)
7. OpenCode-Book — "6.4 System Prompt Architecture" (opencodebook.xyz)
8. OpenCode docs — "Agents", "Custom Tools", "Rules" (opencode.ai/docs)
9. gist rmk40 — "OpenCode prompt construction: system prompt, tools, agents"
10. M0Rf30/opencode-tool-search — plugin e documentação (GitHub)
11. spinspire.com — "Enhance OpenCode with Custom Tools and Skills"
    (Jitesh Doshi, Mai 2026)
12. OpenCode issue #20489 — "ToolSearch for lazy/deferred tool discovery"
