# Anti-Hallucination Research Notes (2026)

Compilado de tecnicas de reducao de alucinacao extraidas de fontes pesquisadas
em Maio 2026 durante diagnostico de alucinacao do Hermes Agent.

---

## GenAI ML Institute (Mar 2026)

**Fonte:** https://www.genaimlinstitute.com/blog/advanced-prompt-engineering-strategies-to-reduce-ai-hallucination-and-improve-accuracy

### Verification Chain Pattern
Two-stage process:
1. Generation of initial answer
2. Internal Audit — model identifies every factual claim and verifies it

Benefit: catches errors before output reaches user.

### Negative Constraints
- "Do not make up facts."
- "Do not guess if the answer is unknown."
- "Do not use speculative language."
- Fallback: "If the data is missing, state 'The requested data is not in the source documents'."

### Self-Reflection & Critique Loops
Multi-turn sequence:
1. Model generates answer
2. Instruction: "Analyze your previous answer for any factual errors or logical flaws."
3. Model rewrites answer based on own critique

### Temperature
Low (0.1-0.3) forces model to stay on statistically certain tokens.

### Chain-of-Thought
Forces model to externalize reasoning step by step.

---

## MyEngineeringPath (Mar 2026)

**Fonte:** https://myengineeringpath.dev/genai-engineer/hallucination-mitigation/

### The Hallucination Spectrum

| Type | Description |
|------|-------------|
| Factual fabrication | Invents plausible-sounding facts |
| Citation fabrication | Fake sources with real-looking metadata |
| Entity confusion | Swaps attributes between similar entities |
| Temporal confusion | Mixes information from different periods |
| Numerical fabrication | Invents statistics with false precision |
| Reasoning errors | Correct facts, wrong conclusion |

### 5-Stage Mitigation Pipeline

| Stage | Technique | Hallucination Reduction |
|-------|-----------|------------------------|
| 1 | RAG grounding | 40-60% |
| 2 | Prompt constraints | 10-20% |
| 3 | Self-consistency | 15-25% |
| 4 | NLI verification | 20-30% |
| 5 | Confidence gating | 10-15% |

Reductions compound. Full stack: <2% hallucination rate.

### RAG Grounding key instruction
"Answer using ONLY the provided context. If the context does not contain enough
information, say so. Cite the source document for every claim."

---

## Zylos Research (Abr 2026)

**Fonte:** https://zylos.ai/research/2026-04-10-llm-as-judge-production-agent-verification-2026

### Key findings
- Intrinsic self-correction is UNRELIABLE without external grounding (ICLR 2024, TACL 2024, ACL 2025)
- Self-correction only helps when grounded in external feedback (unit tests, retrieval, tool-output)
- "Judge at boundaries, not every token: before user-facing output"
- Classifying content is simpler than generating it
- 57% of production agent teams use runtime judges (2026)

### Six LLM-as-Judge patterns
1. Offline evaluation harnesses
2. Online runtime verifiers
3. Self-consistency & self-critique loops
4. Reflexion/reflection patterns
5. Constitutional AI / RLAIF
6. Reward models in inference-time search

### Reflexion (Shinn et al., NeurIPS 2023)
- "NeurIPS 2023 Reflexion: 91% pass@1 on HumanEval (vs GPT-4's 80%), +22% on AlfWorld"
- Language agent verbally reflects on task feedback, stores reflections in episodic memory

---

## Hermes Agent — PRs relevantes

### PR #6395 (Abr 2026): Context compression quality
- Higher serializer truncation limits (3K → 6K chars)
- "Tools & Patterns" section in compression prompts
- Degradation warning after repeated compressions

### PR #7983 (Abr 2026): Prevent agent stopping mid-task
- Compression threshold floor: max(50% * context_length, 64_000)
- Budget warning removal (injected [BUDGET WARNING] caused premature abandonment)
- Grace call: one extra API call for text summary when budget exhausted
- Activity touches during long terminal execution

### PR #9895 (Abr 2026): Approval gates
- systemctl restart commands require user approval
- Stuck-loop detection auto-suspends sessions

---

## Hermes Agent Configuration — Anti-Hallucination

### Critical settings
- `agent.tool_use_enforcement: true` — injeta 3 camadas de disciplina
- `display.personality: concise` — evita instrucoes de entusiasmo/fluencia
- `display.show_reasoning: true` — visibilidade do extended thinking
- `compression.threshold: 0.7` — reduz truncamento de documentos

### SOUL.md
Slot #1 do system prompt. Deve conter regras comportamentais anti-alucinacao.
Template: `references/soul-md-anti-hallucination-template.md`
