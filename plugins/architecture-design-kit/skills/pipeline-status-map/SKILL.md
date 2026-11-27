---
name: pipeline-status-map
description: Draws a system or data pipeline as a flow map and shows whether each part is working now, from real health checks - HTTP endpoints, Hugging Face Space runtime and repo state, heartbeat files, and configuration with evidence - never inferred. Statuses are up, degraded, standby, down, stale, disabled, unknown and not monitored, shown by text, shape and colour, with a check timestamp and per-flow verdict. Use for "pipeline còn chạy không", "hệ thống có hoạt động không", "sơ đồ trạng thái", "status map", "health check", "giám sát pipeline", "demo còn sống không".
---

# Pipeline status map

Output rules: deliverables contain no AI-typical glyphs (em/en dash, typed arrows, middle dots, ellipsis glyph, emoji); run `vn-output-hygiene` if installed. Any claim about Vietnamese law or policy is looked up now; never from memory.

Reply in the user's language (default Vietnamese); keep English technical terms.

## Principle
A status map that shows green when a system is down is worse than no map. Every status comes from a check run now or from configuration with cited evidence. Anything that cannot be checked from here is `unknown`, with the reason. The page states when it was checked and that it does not refresh itself.

## Workflow
1. Map the flow from evidence: read the code, config, deployment files or Space files (`architecture-understanding`, `repo-and-model-research` if installed). List components, the edges between them and what flows on each edge, with file and line references. Read config defaults: a feature that is off by default changes the real flow (for example a remote LLM call disabled on public deployments).
2. Define a check for each node in `pipeline.json` (format in `scripts/check_status.py` docstring; a full worked file is `references/example-pipeline.json`, whose `your-org/...` ids are placeholders that check as unknown or down until replaced):
   - service with a URL: `http` (status code range, optional JSON key and value, slow threshold).
   - Hugging Face Space: `hf_space` (runtime stage; SLEEPING and PAUSED are `standby`, not down).
   - model, dataset or file on the Hub: `hf_repo` with `require_files`, optional `max_age_days`; mark the node `"kind": "artifact"` so it reads "Có sẵn" rather than "Đang chạy".
   - batch job or cron: `heartbeat_file` the job touches on success, with `max_age_minutes`.
   - switched off by config: `static` with `status: "disabled"` and the evidence (file and line, or the setting as read). If the setting can be overridden somewhere you cannot see, use `unknown` and say so.
   - behind a secret, on a personal machine, or in a notebook session: `unknown` with the reason.
   - external people or systems: `none`.
3. Define `paths` (named flows through nodes). A path takes the worst status of its nodes.
4. Run checks, then render:
   `python3 <this skill's base dir>/scripts/check_status.py pipeline.json -o status.json`
   `python3 <this skill's base dir>/scripts/render_map.py pipeline.json status.json -o status-map.html`
   Checks send GET requests only; they never wake, restart or change a service. Do not open a sleeping Space's page to test it unless the user agrees, because that starts it and uses their quota.
5. Look at the rendered page (screenshot) before delivering: labels inside boxes, no edge through a node, labels not on lines. Layout comes from each node's `col` and `row`; edges support `flow` (main, fallback, off), `label_pos: "end"`, and `route: "down-left"`.
6. Deliver the page (publish as an artifact if the user will keep or share it) plus a short verdict per path and what would make each unknown checkable.

## Making unknowns checkable
- Add a `/health` endpoint to each service that returns status and the version or model loaded; keep it unauthenticated but free of secrets.
- Have batch jobs write a heartbeat (timestamp file, a row in a table, or a small JSON on the Hub) on success.
- Give tunnels a stable name (named tunnel or reserved domain) so the URL can be checked.
- For continuous watching, schedule the check (a scheduled task, cron, or GitHub Actions) and alert on change; for production use a monitor such as Uptime Kuma or the pipeline tool's own status view (Airflow, Dagster), and keep this map as the explanation layer.

## Limits
Snapshot only; no JavaScript, no live refresh. Browser-side live polling needs CORS on each endpoint and must never embed tokens. Private Hub repos need `HF_TOKEN` in the environment; it is never printed or written to the page.
