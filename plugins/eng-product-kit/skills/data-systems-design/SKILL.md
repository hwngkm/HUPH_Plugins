---
name: data-systems-design
description: Designs data systems end to end - data modelling, storage choice, ingestion and ETL/ELT pipelines, data quality tests, data contracts, analytics/dashboards, ML data pipelines, privacy and governance. Use for "thiết kế hệ thống dữ liệu", "pipeline", "database nào", "data quality tests in a pipeline", "ETL", "data warehouse", cleaning one research dataset goes to statistical-analysis-plan, drawing a finished ERD to diagram-design, the pipeline and storage behind a dashboard (the dashboard itself goes to data-science-analytics).
---

# Data systems design

Output rules: deliverables contain no AI-typical glyphs (em/en dash, arrows, inline bullets or middle dots, ellipsis glyph, emoji); run `vn-output-hygiene` if the research kit is installed. Documents follow the official or institutional format (`vn-document-format` if installed). Any claim about Vietnamese law or policy is looked up now (`vn-legal-policy-research` if installed, else vbpl.vn / chinhphu.vn) and cited with số hiệu and điều/khoản; never from memory.

Reply in the user's language (default Vietnamese); keep English technical terms. Size the system to the data you actually have; most projects are "small data".

## 1. Size first
Record volume (rows, GB), growth/day, freshness needed (real-time, hourly, daily), readers/writers, query shapes. Fits in one machine's memory/disk -> single-node tools.

## 2. Storage choice
| Situation | Default |
|---|---|
| Transactions, app data, multi-user writes | Postgres |
| Single user / embedded / mobile | SQLite |
| Local analytics on files up to hundreds of GB | DuckDB over Parquet |
| Shared analytics at scale | cloud warehouse (BigQuery, Snowflake, Redshift) or lakehouse (Parquet/Iceberg/Delta) |
| Files, media, raw dumps | object storage, immutable raw zone |
| Search | Postgres full-text first; dedicated engine only when measured |
| Vectors for RAG | pgvector first; dedicated vector DB at proven scale |
Prefer one database you operate well over three you don't.

## 3. Modelling
- OLTP: normalised tables, real foreign keys, constraints (NOT NULL, CHECK, UNIQUE) as the first quality gate.
- Analytics: layered raw -> cleaned -> modelled (bronze/silver/gold); facts + dimensions (star schema) for BI.
- Every table: owner, grain (one row = ?), primary key, timestamps (created/updated, event vs load time), units.

## 4. Pipelines
- Idempotent: re-running a day yields the same result (upsert/merge on keys, partition overwrite).
- Incremental by watermark with periodic full reconciles; backfills are a first-class command.
- Raw data kept immutable; transformations in versioned code (SQL models, e.g. dbt; Python for what SQL can't).
- Orchestrate only when needed: cron/GitHub Actions -> a scheduler (Dagster, Airflow, Prefect) at many dependent jobs.
- Retries with backoff, dead-letter for bad records, alerts on failure and on silence (no data arrived).

## 5. Data quality and contracts
- Tests at each layer: schema, nulls, uniqueness, accepted values, ranges, referential integrity, row-count deltas, freshness (dbt tests, pandera, Great Expectations).
- Data contract per upstream source: schema, semantics, SLA, owner, change process; breaking changes fail CI, not dashboards.
- Every reported number traces to a query/model and a run id (provenance).

## 6. ML and NLP data
Dedup before split; split by entity/time to avoid leakage; never fit preprocessing on test; version datasets (hash or DVC); label guidelines versioned with inter-annotator agreement (Cohen's κ); keep a frozen test set.

## 7. Privacy and governance
Classify columns (public, internal, personal, sensitive/health); minimise; pseudonymise IDs for analytics; access by role with audit logs; retention and deletion jobs; legal duties under Vietnamese personal data law via `secure-engineering` §5 (and `vn-legal-policy-research` if the research kit is installed).

## 8. Output
Architecture sketch (sources -> storage -> transforms -> serving), table list with grain and keys, pipeline schedule, quality tests, privacy classification, and an ops runbook (backfill, failure, schema change). Record big decisions as an ADR.

## Top-level practice (SFIA 9, CWA 18398 AI roles)
Targets from the SFIA Foundation mapping of CWA 18398:2026 (eng-product-kit `sfia-growth-plan/references/cwa18398-ai-roles.json`). Read level text at https://sfia-online.org/en/skillcode/9/<CODE> and paraphrase; never copy. Skills produce the work products of these levels; accountability stays with the people who hold the role.
Targets: DATM L6, DENG L6, ANCC L6, DTAN L5, DBAD L5; IRMG with governance. Roles: Data Engineer, Data Curation Lead (4-6), AI Data Trainer (to 5).
- L5: owns data pipelines and data products for AI: lineage, versioning, quality checks, labelling flows, access control.
- L6 (DATM, DENG): sets data management and engineering policy for AI (data ownership, metadata and catalogue standards, retention and deprecation, training data provenance, data contracts, quality metrics and thresholds) across the organisation.
- L6 (ANCC): sets annotation and classification standards: guidelines, gold sets, inter-annotator agreement targets, annotator qualification, adjudication, bias review of labels (`measurement-instruments`).
Work products: data management policy, catalogue standard, datasheet template (Gebru et al. 2021, doi:10.1145/3458723), labelling standard, data quality scorecard.
