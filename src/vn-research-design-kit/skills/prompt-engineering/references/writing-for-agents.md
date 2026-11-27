# Writing documents an agent reads (skills, AGENTS.md, rules files)

Adapted, in our own words, from the ideas in mattpocock/skills, `writing-for-agents` and `.agents/invocation.md` (MIT, commit 6f7f783, 2026-11-25). Use when writing or pruning a SKILL.md, a description, AGENTS.md, CLAUDE.md, HOUSE-RULES.md or the self-improvement procedure.

## 1. Two budgets
- Context load: every always-loaded line (a skill description, an AGENTS.md line) costs tokens and attention on every turn, whether it fires or not. Our 58 descriptions total 36,274 characters (build of 2026-11-26), against a Codex skill-list budget of about 8,000.
- Cognitive load: what the human must remember (which skill exists, when to call it). Spend it only where human judgement matters.

## 2. Descriptions are context pointers
- A description names the material and the condition for reaching it. Its wording, not the body, decides whether the skill fires.
- Front-load the leading word of the skill (what it is), then one trigger per distinct branch. Synonyms that rename the same branch are one branch: keep the phrase the user actually types, drop the rest.
- Cut identity the body already carries (long feature lists, standards the body explains).
- A must-have rule behind a weak pointer is a variance bug: sharpen the pointer before inlining the material.

## 3. Invocation choice
- Model-invoked (default): keeps a model-facing description with trigger branches; the model and other skills can reach it; costs context load.
- User-invoked: `disable-model-invocation: true` in the front matter (Claude Code) plus `agents/openai.yaml` with `policy: {allow_implicit_invocation: false}` (Codex). The description becomes a one-line human summary; zero context load in harnesses that honour the flag; only the human typing the name can start it, and no other skill can call it.
- Test: could the model usefully reach for this on its own? If not, make it user-invoked. Router, handoff and review-on-request skills are typical user-invoked skills.
- Support of the flag outside Claude Code and Codex is not verified [TBD]; other clients may simply list the skill as usual.

## 4. Dependencies between skills
- Operative dependency: write "Call the Skill tool with `<skill-name>`" (one call per skill), not a deep `../other-skill/FILE.md` path. A path breaks when a skill is installed alone (claude.ai single-skill upload, skill-only installs).
- Where a sibling script path is unavoidable, the build checks it resolves inside the same kit and `make_skill_zips.py` names the skill to upload with it.
- A user-invoked skill cannot be reached by another skill: tell the user to run it instead.

## 5. Steps and completion criteria
- Every step ends on a checkable, exhaustive criterion ("every reference resolved or marked [TBD]"), not a vague one ("understanding reached"). Vague criteria invite premature completion.
- Demand drives legwork: "every modified file accounted for" forces thoroughness that "list the changes" does not.
- If later steps tempt the agent to rush, split the sequence across a real context boundary (handoff or a subagent with a fresh context window).

## 6. Hierarchy and pruning
- Ladder: in-file steps, then in-file reference, then disclosed reference in `references/` behind a pointer. Inline what every branch needs; disclose what only some branches reach.
- Keep each meaning in one source of truth; a document that restates the environment (config, `--help`, directory layout) is a cache that goes stale.
- Delete no-ops: sentences that do not change behaviour versus the model's default. Test by running, not by debate.
- Prefer a pretrained leading word (tight loop, frontier, tracer bullet) over a coined term or a repeated triad.
- State the target behaviour positively; a bare prohibition makes the forbidden behaviour more available. Keep a prohibition only as a hard guardrail, paired with the positive target.

## 7. Subagents
- Every skill that dispatches a subagent says to start it with a fresh context window; a forked subagent inherits the parent context and is no longer independent (some harnesses fork by default).

## 8. Mechanical versus judgement failures
- A mechanical failure (fixed pattern, banned glyph, wrong path, missing field) becomes a deterministic check: a script, hook or build gate.
- Only judgement calls stay as prose rules.
