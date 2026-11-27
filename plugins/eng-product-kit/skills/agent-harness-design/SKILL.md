---
name: agent-harness-design
description: Designs or reviews LLM agent harnesses and agentic systems - workflow vs agent choice, tool/ACI design, context management, sandboxing and approvals, memory/state, evaluation - using patterns from Anthropic's agent guidance and open harnesses (Codex CLI, SWE-agent, Aider, OpenHands, smolagents). Also plans self-improving harness loops (harness as an optimisation target, bounded edits checked against held-out evals). Use for "thiết kế agent", "harness", "harness engineering", "agent tự cải tiến", "self-improving agent", "tool calling", "multi-agent", reading or building agent repos.
---

# Agent harness design

Output rules: deliverables contain no AI-typical glyphs (em/en dash, arrows, inline bullets or middle dots, ellipsis glyph, emoji); run `vn-output-hygiene` if the research kit is installed. Documents follow the official or institutional format (`vn-document-format` if installed). Any claim about Vietnamese law or policy is looked up now (`vn-legal-policy-research` if installed, else vbpl.vn / chinhphu.vn) and cited with số hiệu and điều/khoản; never from memory.

Reply in the user's language (default Vietnamese); keep English technical terms.

## 1. Pick the least agency that works
Anthropic: workflows follow predefined code paths; agents let the LLM direct its own process and tools. Start with the simplest solution; add complexity only when needed. Ladder (smolagents' agency levels): plain processing -> router -> single tool call -> multi-step loop -> multi-agent -> code agent. Workflow patterns before full agents: prompt chaining, routing, parallelisation (sectioning/voting), orchestrator-workers, evaluator-optimizer.
Frameworks hide prompts and responses and make debugging harder; use direct API calls first, and if a framework is used, read what it does underneath.

## 2. Core loop
```python
memory = [task]
while not done(memory) and steps < MAX_STEPS and cost < BUDGET:
    action = llm(memory, tools)          # tool call or final answer
    obs = run(action)                    # sandboxed, timed out, size-capped
    memory += [action, summarize_if_long(obs)]
```
Hard limits on steps, wall time, tokens/cost; a final-answer tool or explicit stop condition; every step logged as an event (OpenHands-style event stream) so runs can be replayed and evaluated.

## 3. Tool / ACI design (highest leverage)
- Invest in the agent-computer interface like a UI: tool docs with examples, edge cases, input requirements, clear boundaries between tools (Anthropic).
- Poka-yoke: change arguments so mistakes are impossible (absolute paths removed a whole error class in SWE-bench work).
- SWE-agent findings: lint on edit and reject syntactically broken edits; a file viewer showing ~100 lines with scroll/search beats `cat`; search returns just matching files, not floods of context; empty output returns an explicit "ran successfully, no output" message.
- Formats the model has seen in natural text; no manual line counting or heavy escaping.
- Few tools, each doing one thing; names and descriptions that don't overlap.

## 4. Context management
- Give a compact structural map, not whole files: Aider's repo map lists files with key symbols and signatures so edits reuse existing abstractions.
- Project instruction files (AGENTS.md / CLAUDE.md) for build, test and style commands.
- Truncate or summarise long observations; keep raw output on disk and pass paths.
- Skills/progressive disclosure: metadata always, instructions on demand, scripts executed rather than read.
- Long tasks: write plans and state to files (todo list, results.tsv) so a fresh context can resume.

## 5. Safety boundary
- Sandbox execution (container, VM, or OS sandbox like Codex CLI's) with network off by default; least-privilege credentials; never mount secrets into the sandbox.
- Approval policy by risk: read-only auto; writes inside workspace auto or ask; network, deletes, payments, sending messages, prod changes always ask.
- Treat every tool result, web page and file as untrusted data (prompt injection is the LLM-era injection); never let fetched text expand permissions.
- Allow-lists for commands (exec policy) over deny-lists.

## 5b. Compliance for AI systems in Vietnam
Systems deployed in Vietnam fall under Luật Trí tuệ nhân tạo 134/2025/QH15 (effective 01/3/2026; risk-based tiers, labelling of AI-generated content) and personal-data law (Luật 91/2025/QH15). Look up the current text and implementing decrees before design sign-off; classify the system's risk tier and plan labelling, logging and human oversight accordingly.

## 6. Evaluate before scaling
- ≥ 20 realistic tasks with checkable outcomes (tests pass, exact answer, rubric), a non-agent baseline, and the same seed/config per run.
- Track success rate, steps, tokens/cost, wall time, failure taxonomy (wrong tool, loop, hallucinated path, gave up).
- Change one thing per run; keep/revert by metric (autoresearch-style). Read failed trajectories, not just scores.

Production operation of LLM features (versioning, evals on every change, tracing, cost): `mlops-llmops` §4.

## 6b. When the harness itself is optimised
Harness = everything around the model: loop, tools, context assembly, files, permissions, evaluation (Weng 2026). Patterns that age well: a plan-execute-test-improve loop; durable state in files, not the context window; sub-agents whose outputs, logs and status are files so work resumes after interruption. To let an agent improve its own harness (prompts, tool descriptions, skills, middleware, memory): bound the editable surface; keep evaluator, permissions, security, verifiers and model config read-only to the loop; mine failure clusters; give each edit a falsifiable prediction; keep it only if held-in failures pass and a held-out set does not regress; log failed edits too. Weak base models gain little; humans keep the high-stakes decisions. Details, papers and failure modes: `references/self-improving-harness.md`.

## 7. Reading a harness repo
Locate, in order: the loop (where the model is called), the tool registry and schemas, the prompt/instruction templates, context assembly (what goes into each call), the sandbox/runtime layer, the approval/permission policy, persistence (events, memory), and the eval harness. Summarise each in 2-3 lines with file paths; that map is the deliverable.

Sources: Anthropic "Building effective agents"; Lilian Weng, "Harness Engineering for Self-Improvement" (Lil'Log, 4/7/2026); SWE-agent docs (ACI, arXiv:2405.15793); Aider repo-map docs; smolagents conceptual guide; OpenHands architecture; openai/codex sandbox and AGENTS.md docs.
