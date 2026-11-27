---
name: session-handoff
description: Writes a handoff document so a fresh session or agent can continue the current work without re-asking. Run before context runs out, before switching tools (Claude, Antigravity, Codex), or at the end of a long working session.
disable-model-invocation: true
argument-hint: "What will the next session do?"
---

# Session handoff

Goal: a fresh agent holding only this document can start the next step without asking the user anything already settled. Write it in the language the user works in (Vietnamese by default, English technical terms kept).

## Steps

1. Scope: if the user passed an argument, it names the next session's focus; tailor every section to it. Otherwise cover the open work of this session.
2. Collect evidence, not memory. For each item you will call done, find its proof now: a file path, command output, commit or PR link, published artifact link. Anything without proof is listed under Unverified, never under Done.
3. Write the document with these sections, in this order:
   - Goal: one or two sentences on what the work is for.
   - Done: each item finished in this session that the next step builds on (a reproduction, a passing build, a merged change), with its proof (path, link, commit). The work the next session will do is never Done; it goes under Next step.
   - Unverified or [TBD]: what was assumed, not checked, or failed.
   - Decisions: each with who decided (the user, or a proposal the user has not confirmed) and why.
   - Constraints: rules that bind the next session (house rules, licences, privacy, tools not to use, things the user refused).
   - Next step: the exact first action, with the command or file to open.
   - Open questions for the user.
   - Pointers: files, repos, project docs, artifacts, connectors needed. Reference specs, plans, logs and commits by path or link; do not copy their content.
   - Suggested skills: the skills the next agent should call the Skill tool with, one line each on when.
4. Redact secrets (keys, tokens, passwords, cookies) and personal data the next step does not need.
5. Fresh-reader test: dispatch a subagent started with a fresh context window, give it only the document, and ask it to list what it would need to ask before starting the next step. Fix every gap it names, or mark it [TBD]. Done when its list is empty or every remaining item is in Open questions. If no subagent can be started here, re-read the document as if you had only it, fix what you find, and add to Unverified: "fresh-reader test not run"; do not call the test passed.
6. Save where the next session will find it. A location the user names wins; otherwise the first match:
   - a claude.ai Project is attached: project doc `claude/handoff-YYYY-MM-DD-<slug>.md`;
   - the work changed files of a git repo: `docs/handoff/YYYY-MM-DD-<slug>.md` in that repo (commit only if the user asks);
   - otherwise the OS temp folder, and send the file to the user.
7. Reply with the saved location and the Next step line only.

Before delivery the document passes vn-output-hygiene: call the Skill tool with `vn-output-hygiene`.
