# Watchlist (checked by the weekly run)

| Item | Source | Last known state | What to do on change |
|---|---|---|---|
| Agent Plugins spec version | https://github.com/agentplugins/agent-plugins-spec (spec/, schemas/) | 1.0.0 used; 1.1.0 published 2026-11-13 with portable hooks | Copy new schemas to tools/schemas with SOURCE.md; move to the new version only when the clients we target list support for it |
| Agent Skills spec | https://agentskills.io/specification | name 64, description 1024, compatibility 500, fields name, description, license, allowed-tools, metadata, compatibility | Update tools/skillcheck.py |
| Claude Code plugins and marketplaces | https://code.claude.com/docs/en/plugins-reference, https://code.claude.com/docs/en/plugins/host-marketplace.md | auto-update off by default for non-Anthropic marketplaces; update only when version changes | Update HUONG-DAN-CAI-DAT.md |
| Cowork organization sync | https://claude.com/docs/plugins/org-sync | private repo required; top-level bin/ rejected | Keep plugins free of top-level bin/ |
| Gemini CLI extensions | https://geminicli.com/docs/extensions/reference/ | gemini-extension.json name and version; skills/; GEMINI.md default context | Update build output |
| Antigravity skill and plugin paths | Antigravity docs; vercel-labs/skills agent table | plugins in ~/.gemini/config/plugins; skill folder skills or global_skills [TBD] | Update install scripts |
| Codex skill list budget | Codex skills docs | about 2% of context or 8000 characters; our 58 model-invoked skills use 30,501 characters (27/11/2026) | Revisit the install advice |
| Vietnamese legal documents cited in skills | vbpl.moj.gov.vn, congbao.chinhphu.vn | see the legal section of docs/STATUS.md | Fix the skill text and cite the new document |
| Reference skill repo conventions | https://github.com/mattpocock/skills (.agents/invocation.md, writing-for-agents, ADR 0002) | learned at commit 6f7f783 (2026-11-25): invocation split, router kept in sync, Codex and Copilot marketplace routes | Re-read when Codex, Copilot or Claude change how plugins or user-invoked skills install |
| Skill repos learned from (28/11/2026) | majidmanzarpour/threejs-game-skills (MIT), anthropics/skills skill-creator and frontend-design (Apache-2.0), obra/superpowers (MIT), K-Dense-AI/claude-scientific-skills (MIT), heygen-com/hyperframes (Apache-2.0), remotion-dev/skills | ideas taken: evidence manifest, scorecard thresholds, script test gate, behaviour scenarios, story and spec before slides | Re-read only when the owner asks; calesthio/OpenMontage is AGPL-3.0: do not copy |
