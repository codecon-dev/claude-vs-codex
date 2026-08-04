# Single-Agent vs Multi-Agent: Evidence (2025-2026)

> Compiled during session 2026-05-30. Cross-cutting finding across coding,
> reasoning, and research domains.

## Core Finding

**Single-agent systems (SAS) match or outperform multi-agent systems (MAS) on most
tasks when token/compute budgets are equalized.** Reported MAS gains are typically
explained by unaccounted computation and context effects, not inherent architectural
benefits.

## Key Papers

### Tran & Kiela, Stanford (arXiv:2604.02460, Apr 2026)
"Single-Agent LLMs Outperform Multi-Agent Systems on Multi-Hop Reasoning Under
Equal Thinking Token Budgets"

- Information-theoretic argument: Data Processing Inequality → multi-agent
  pipeline processing NEVER increases information, only degrades or preserves
- SAS consistently matches or outperforms MAS across 3 model families when
  reasoning tokens are held constant
- MAS becomes competitive only when single-agent context is degraded OR when
  more compute is expended
- Identifies API-based budget control artifacts and benchmark artifacts that
  inflate apparent MAS gains

### Hvozdenko et al., ECER 2026
"When Do Multi-Agent LLM Systems Outperform Single-Agent Approaches?"

- Empirical comparison across: bug fixing, multi-file coding, CSV analysis,
  document QA, web research, email workflows
- **Single-agent baseline outperformed multi-agent on EVERY task family**
- Single-agent was also cheaper and faster
- Conclusion: "multi-agent orchestration is not a universal improvement; it
  appears most justified when tasks genuinely require decomposition, role
  specialization, or explicit cross-checking"

### ICLR 2025 MAD Evaluation (Zhang et al.)
"Multi-LLM-Agents Debate - Performance, Efficiency, and Scaling Challenges"

- Evaluated 5 MAD frameworks across 9 benchmarks
- "Current MAD methods fail to consistently outperform simpler single-agent
  strategies, even with increased computational resources"

### Princeton NLP Group (Sep 2025)
"On the Limits of Multi-Agent LLM Systems"

- Single-agent matched or outperformed multi-agent on 64% of benchmarked tasks
  when both had access to same tools and context
- Multi-agent showed clear advantages only on: parallel execution, specialized
  domain knowledge across multiple domains, adversarial validation patterns

### Anthropic Engineering Guidance (2025)
"Building Effective Agents"

- "Many successful production systems are built from simple, composable patterns
  rather than unnecessarily complex agent structures"
- Recommends starting with single-agent and only adding agents when proven
  insufficient

## When Multi-Agent IS Justified

Only 3 cases where evidence supports multi-agent over single-agent:

1. **Parallel execution:** Independent subtasks that can run simultaneously
   with zero coordination overhead (hub-and-spoke, not lateral communication)
2. **Adversarial validation:** Reviewer checking builder's work — separate
   context window prevents sycophancy/bias
3. **Context degradation:** Single-agent context window is full/stale → fresh
   subagent with isolated context can help

## When Multi-Agent is NOT Justified (Anti-Patterns)

- **"Agent Teams" with lateral communication:** Coordination overhead (message
  passing, summarization) consumes more tokens than information gained
- **Role-playing chains** (planner→implementer→tester→reviewer): Each handoff
  loses fidelity — "telephone game" effect
- **Adding agents before proving one agent is insufficient:** Most common failure
  mode. Start with single-agent, measure, then decide.

## Implication for Coding Agent Design

The bottleneck in coding agents is **context quality**, not agent count.
Invest in:
- Deterministic build graphs (RIG, arXiv:2601.10112)
- Structure-first exploration (RepoAnchor, arXiv:2605.26177)
- Memory store routing (arXiv:2603.15658)

Do NOT invest in:
- Inter-agent communication protocols
- Agent "swarms" or "teams" for coding tasks
- Multi-agent debate/consensus mechanisms for code generation
