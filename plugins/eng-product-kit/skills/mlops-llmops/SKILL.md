---
name: mlops-llmops
description: Designs and reviews MLOps and LLMOps - from notebook to production ML (pipelines, continuous training, data and model validation, registry, metadata, serving, drift monitoring) and LLM applications (prompt and model versioning, eval sets, guardrails, tracing, cost and latency, RAG pipelines). Use for "MLOps", "LLMOps", "deploy model", "model registry", "retrain", "drift", "đánh giá LLM", "RAG production".
---

# MLOps and LLMOps

Output rules: deliverables contain no AI-typical glyphs (em/en dash, arrows, inline bullets or middle dots, ellipsis glyph, emoji); run `vn-output-hygiene` if the research kit is installed. Documents follow the official or institutional format (`vn-document-format` if installed). Any claim about Vietnamese law or policy is looked up now (`vn-legal-policy-research` if installed, else vbpl.vn / chinhphu.vn) and cited with số hiệu and điều/khoản; never from memory.

Reply in the user's language (default Vietnamese); keep English technical terms.

## 1. Locate the maturity level (Google Cloud MLOps guide)
- Level 0, manual: notebooks, hand-off of a model file, rare releases, no CI/CD, no monitoring.
- Level 1, ML pipeline automation: orchestrated, modular (ideally containerised) pipeline deployed to production, giving continuous training (CT).
- Level 2, CI/CD pipeline automation: source control, test and build, deployment services, model registry, feature store, ML metadata store, pipeline orchestrator.
Move one level at a time; a research project rarely needs level 2.

## 2. Pipeline essentials (level 1)
- Data validation decides whether to retrain or stop (schema skew, value skew); model validation compares the candidate with the current model, overall and per segment (e.g. per region, age group, dialect), before promotion.
- Metadata per run: code commit, data version/hash, parameters, metrics, artifacts, environment (MLflow or equivalent). Reproducible from the record alone.
- Retraining triggers: on demand, schedule, new data, performance drop, drift. Write which applies and why.
- Registry with stages (candidate, staging, production, archived) and a one-command rollback.
- CI tests code, data schemas and models; CD ships the training pipeline or the serving service; CT retrains and serves automatically.

## 3. Serving and monitoring
- Batch vs online; latency and throughput targets as SLOs (`devops-sre` §3). Same feature code for training and serving to avoid skew.
- Monitor input drift, prediction drift, ground-truth performance when labels arrive, latency, errors, cost. Alert owners, not channels.
- Shadow or canary new models before full traffic.

## 4. LLMOps additions
- Pin model id and version or revision sha (`repo-and-model-research`); version prompts and system instructions in the repo like code.
- Eval set before launch: at least 20 to 50 realistic cases with expected outcomes or rubrics, including adversarial and Vietnamese-language cases; run on every prompt, model or retrieval change and keep/revert by score (`prompt-engineering` in the research kit if installed).
- RAG: version the corpus and chunking; measure retrieval (recall@k on labelled questions) separately from generation (faithfulness to retrieved text); cite sources in answers.
- Hallucination: score an honest abstention above a wrong answer, since accuracy-only scoring rewards guessing (Kalai et al., arXiv:2509.04664); check every generated citation exists and matches (`claim-verification` in the research kit if installed); flag answer sentences with no support in the retrieved text. Retrieval reduces but does not remove hallucination (Magesh et al., J Empir Leg Stud 2025;22:216-42).
- Guardrails: schema validation of outputs, refusal and escalation paths, prompt-injection handling (`secure-engineering` §3), PII redaction before external APIs.
- Tracing every call (input, retrieved context ids, output, tokens, latency, cost) with privacy controls; budgets and rate limits per user.
- Human review for high-risk outputs (health advice, decisions about people).

## 5. Compliance
AI systems used in Vietnam: check the current Luật Trí tuệ nhân tạo (134/2025/QH15) obligations for the system's risk level, labelling of AI-generated content, and personal-data duties before launch; health use also needs the health-data rules. Look them up fresh; list duties as requirements in the design.

## 6. Output
Current level and target level, pipeline diagram, metadata and registry plan, eval set design, monitoring table (signal, threshold, owner), rollback procedure, compliance checklist with legal citations.

Sources: Google Cloud Architecture Center, "MLOps: Continuous delivery and automation pipelines in machine learning"; Google SRE book; MLflow docs.

## Top-level practice (SFIA 9, CWA 18398 AI roles)
Targets from the SFIA Foundation mapping of CWA 18398:2026 (eng-product-kit `sfia-growth-plan/references/cwa18398-ai-roles.json`). Read level text at https://sfia-online.org/en/skillcode/9/<CODE> and paraphrase; never copy. Skills produce the work products of these levels; accountability stays with the people who hold the role.
Targets: MLNG L6, METL L6, SLEN L6, MEAS L6. Roles: AI Engineer, MLOps Engineer, AI Tech Lead (to 6).
- L5: owns the ML lifecycle of a product: evaluation gates, release criteria, monitoring and retraining decisions; advises on model suitability and limits.
- L6 (MLNG, SLEN): sets the organisation's ML and LLM engineering lifecycle: reference pipeline, mandatory evaluation and documentation (model cards), promotion and rollback policy, shared feature and eval infrastructure; reviews high-risk models before release.
- L6 (METL): chooses and governs the toolchain (tracking, registry, orchestration, eval, tracing) with criteria, lifecycle and exit plans; retires duplicate tools.
- L6 (MEAS): defines the measurement framework for AI systems (quality, safety, drift, cost, latency, human oversight metrics), metric definitions and owners, and how results reach governance reports.
Work products: ML engineering standard, model release policy, metric catalogue, toolchain decision record, quarterly model health report.
