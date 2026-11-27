# Self-improving harnesses (harness as an optimisation target)

Source: Lilian Weng, "Harness Engineering for Self-Improvement", Lil'Log, 4 July 2026, https://lilianweng.github.io/posts/2026-07-04-harness/ (read 25/11/2026). Paraphrased; the papers named here are as cited in that post, check them before citing in a deliverable.

## What a harness is
The system around a base model that runs it: planning and reasoning flow, tool calls, context assembly, artifact storage, evaluation, permissions and persistent state. Compared with early "LLM + memory + tools + planning" agents it adds loop design, evaluation, permission control and state management. Coding-agent harnesses (Claude Code, Codex, OpenCode) have converged on one tool surface: file system, shell, IO and git, external context (MCP, skills), web search, artifacts, background jobs, and sub-agent delegation (spawn, wait, interrupt, close).

## Three design patterns
1. Workflow loop: plan, execute, observe or test, improve, repeat until the goal is met (Karpathy's autoresearch). The model analyses its own trajectories and failures through the runtime, not from a static prompt.
2. File system as memory: experiment logs, diffs, error traces and rollouts live in files, not the context window.
3. Sub-agents and background jobs: run hypotheses in parallel without polluting the main context; the parent launches, inspects, cancels and merges. Outputs, logs and status go to files so work can resume after an interruption.

## Optimisation ladder
What gets optimised moves up: instruction prompt, structured context, workflow, harness code, the optimiser itself.
- Context: ACE (2025) keeps context as an itemised playbook updated by generator, reflector and curator roles with deterministic merges, avoiding context collapse; MCE (2026) separates how context is managed from what it holds; Meta-Harness (2026) has a coding agent propose harness code, keep Pareto-front candidates and read the full run history from files.
- Workflow: AI Scientist (2026) end to end research pipeline; ScientistOne (2026) traces every claim to evidence with chain-of-evidence audits; ADAS (2025) searches agent workflows written as code; AFlow (2025) searches workflow graphs with MCTS.
- Self-improving harness: STOP (2023) improves the improver but helped only with the strongest base model; Self-Harness (2026) runs weakness mining, bounded proposals, then held-in and held-out regression; AHE (2026) makes seven file-based components observable (system prompt, tool descriptions, tool code, middleware, skills, sub-agent config, long-term memory) and records each edit with a falsifiable prediction and a manifest; Lin et al. (2026) found the ability to write useful harness edits flat across models, while the benefit from an improved harness was largest for mid-tier models.
- Evolutionary search (Promptbreeder, GEPA, AlphaEvolve, ShinkaEvolve, Darwin Gödel Machine): useful when candidates are cheap to score automatically and hard to optimise directly; weak when evaluation is slow, fuzzy or heuristic.

## Rules for a self-improving loop
1. Keep the harness simple and generic; reuse ordinary software practice (version control, tests, logs).
2. Make the editable surface explicit and bounded. The evaluator, permissions, security layer, run directories, verifiers and model config are read-only to the loop.
3. Mine weaknesses from verifier-grounded failure clusters, not single cases.
4. Every edit carries a falsifiable prediction (what it should fix, what must not move) checked in the next round.
5. Validate on held-in failures and a held-out set; reject edits that regress.
6. Keep failed attempts in the log to steer later search; keep candidate diversity.
7. Self-improvement needs a capable base model; weak models may not improve their own mechanisms.
8. Humans stay at high-stakes decision points and move up to oversight, not out of the loop.

## Failure modes and open problems
Failure modes seen in autonomous research attempts (Trehan and Chopra 2026): defaults from training data (stale libraries, unchecked assumptions), drift from the plan under execution pressure, memory and context decay in long projects, over-optimism (declaring success on noise), missing tacit domain knowledge, weak scientific taste.
Bottlenecks: fuzzy evaluators, context and memory lifecycle, negative results, diversity collapse, reward hacking of tests and judges, long-term quality (maintainability, compatibility) that sandbox rewards miss, and the place of humans.

## Benchmarks for research agents (as reported in the post)
PaperBench (replicating ICML papers), CORE-Bench (computational reproducibility), ScienceAgentBench (data-driven discovery tasks), RE-Bench (ML research engineering against human 8-hour attempts), MLE-bench (Kaggle competitions), KernelBench (GPU kernels, correct and faster). Check the current scores on each benchmark's own page before quoting them.
