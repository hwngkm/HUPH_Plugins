---
name: devops-sre
description: Sets up and reviews DevOps and SRE practice - CI/CD pipelines, infrastructure as code, containers and environments, release strategies, observability, SLI/SLO/error budgets, on-call and DORA delivery metrics. Use for "DevOps", "CI/CD", "deploy", "Docker", "Kubernetes", "Terraform", "monitoring", "SLO", "uptime", setting up how code ships and stays up.
---

# DevOps and SRE

Output rules: deliverables contain no AI-typical glyphs (em/en dash, arrows, inline bullets or middle dots, ellipsis glyph, emoji); run `vn-output-hygiene` if the research kit is installed. Documents follow the official or institutional format (`vn-document-format` if installed). Any claim about Vietnamese law or policy is looked up now (`vn-legal-policy-research` if installed, else vbpl.vn / chinhphu.vn) and cited with số hiệu and điều/khoản; never from memory.

Reply in the user's language (default Vietnamese); keep English technical terms. Size to the team: one person with one app needs a pipeline and a backup plan, not Kubernetes.

## 1. Delivery pipeline (minimum for any shared project)
- Trunk-based or short-lived branches; every merge runs CI: lint, type check, unit tests, build, dependency and secret scans (`secure-engineering` §4).
- One artifact built once (container image or package), promoted through environments (dev, staging, prod); config from environment variables, never baked in (Twelve-Factor).
- Infrastructure as code (Terraform/OpenTofu, Pulumi, or the platform's config files); no hand-made production changes. Secrets in a secret manager.
- Database migrations versioned and backward compatible (expand, migrate, contract) so rollback is possible.
- Release strategies by risk: plain deploy with fast rollback; blue/green; canary with automatic rollback on SLO breach; feature flags to separate deploy from release.
- Platform ladder: managed PaaS (Render, Fly, Cloud Run, Vercel, Hugging Face Spaces for demos) before self-run VMs before Kubernetes. Choose Kubernetes only with several services and someone to operate it.

## 2. Observability
- Three signals: structured logs (JSON, request id, no secrets or personal data), metrics (RED for services: rate, errors, duration; USE for resources: utilisation, saturation, errors), traces. Instrument with OpenTelemetry to stay vendor-neutral.
- Dashboards per user journey, not per server. Alerts on symptoms users feel; every alert has an owner and a runbook link.

## 3. Reliability targets (Google SRE book)
- SLI: a precisely defined measure of what users experience (latency, error rate, throughput). SLO: the target for that SLI. SLA: a contract with consequences for missing SLOs.
- Error budget: the allowed rate of SLO misses; when it is spent, slow releases and fix reliability.
- Start with 1-3 SLOs on the most important journeys; review monthly.

## 4. Incidents
Severity levels, an incident lead, a status channel, timeline notes, blameless postmortem with owners and dates for actions (Engineering plugin `incident-response` if installed). Backups are tested by restoring, on a schedule.

## 5. Measure delivery (DORA, current five metrics)
Throughput: change lead time, deployment frequency, failed deployment recovery time. Instability: change fail rate, deployment rework rate. Track trends per team; never use them to rank individuals.

## 6. Output
Pipeline diagram and config files (CI yaml, Dockerfile, IaC), environment matrix, release strategy, SLO table (SLI, target, window, alert), runbook skeleton, and the cost estimate marked [TBD] until priced from the provider's current pricing page.

Sources: Google SRE book, chapter "Service Level Objectives"; dora.dev "DORA's software delivery performance metrics"; The Twelve-Factor App (12factor.net); OpenTelemetry docs.

## Top-level practice (SFIA 9, CWA 18398 AI roles)
Targets from the SFIA Foundation mapping of CWA 18398:2026 (eng-product-kit `sfia-growth-plan/references/cwa18398-ai-roles.json`). Read level text at https://sfia-online.org/en/skillcode/9/<CODE> and paraphrase; never copy. Skills produce the work products of these levels; accountability stays with the people who hold the role.
Targets: DEPL L6, RELM L6, CHMG L6, CFMG L6, AVMT L6; supports SLEN. Roles: AI Deployment Engineer, MLOps Engineer, AI Reliability Engineer, AI Platform Engineer.
- L5: runs releases, change control and configuration for a service portfolio; ensures availability targets are met and post-incident actions close.
- L6: sets organisation-wide deployment, release, change and configuration policy covering models, prompts, data versions and feature flags as configuration items; defines change risk classes (standard, normal, emergency) for AI changes; owns availability policy (SLOs, error budgets, graceful degradation to non-AI fallback) and its review with service owners.
Work products: release and change policy for AI artefacts, configuration item model, availability policy and SLO register, change advisory criteria, rollback standard.
