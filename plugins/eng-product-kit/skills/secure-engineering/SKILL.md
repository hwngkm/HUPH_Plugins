---
name: secure-engineering
description: Builds and reviews software for security - OWASP Top 10:2025, LLM/agent-specific risks (prompt injection, tool abuse, data leakage), secrets, dependency and supply-chain audits, threat modelling, and personal/health data protection under Vietnamese law. Use for "bảo mật", "security review", "threat model", "kiểm lỗ hổng", "bảo vệ dữ liệu cá nhân trong hệ thống", before shipping anything that handles users or data. Questions about what a law or decree says go to vn-legal-policy-research. Also DPIA for a system or product; red teaming of model behaviour goes to ai-safety-engineering.
---

# Secure engineering

Output rules: deliverables contain no AI-typical glyphs (em/en dash, arrows, inline bullets or middle dots, ellipsis glyph, emoji); run `vn-output-hygiene` if the research kit is installed. Documents follow the official or institutional format (`vn-document-format` if installed). Any claim about Vietnamese law or policy is looked up now (`vn-legal-policy-research` if installed, else vbpl.vn / chinhphu.vn) and cited with số hiệu and điều/khoản; never from memory.

Reply in the user's language (default Vietnamese); keep English technical terms. Defensive work only: find and fix weaknesses in the user's own systems; never write exploits or attack third-party systems.

## 1. Threat model (15 minutes, before code)
Assets (data, credentials, money, availability) -> actors (anonymous user, logged-in user, admin, insider, compromised dependency, the LLM itself) -> entry points (forms, APIs, file uploads, webhooks, LLM inputs, tool outputs) -> trust boundaries -> top threats with STRIDE (spoofing, tampering, repudiation, information disclosure, denial of service, elevation of privilege) -> mitigation per threat.

## 2. OWASP Top 10:2025 checklist
| # | Risk | Check |
|---|---|---|
| A01 | Broken Access Control (now includes SSRF) | deny by default; check ownership on every object access server-side; block internal URLs in fetchers |
| A02 | Security Misconfiguration | no default creds, debug off, least-privilege cloud roles, security headers, CORS minimal |
| A03 | Software Supply Chain Failures | lockfiles, pinned versions, audits (§4), signed/verified builds, minimal CI permissions |
| A04 | Cryptographic Failures | TLS everywhere; argon2/bcrypt for passwords; no home-made crypto; keys in a secret manager |
| A05 | Injection | parameterised queries; no shell string building; output encoding; validate at boundaries |
| A06 | Insecure Design | threat model done; rate limits; abuse cases tested |
| A07 | Authentication Failures | MFA option, lockout/backoff, secure session cookies, no credentials in URLs |
| A08 | Software or Data Integrity Failures | verify updates and serialized data; no unsafe deserialization (pickle from untrusted) |
| A09 | Security Logging & Alerting Failures | log auth and access-control failures without secrets/PII; alerts someone reads |
| A10 | Mishandling of Exceptional Conditions | fail closed; no stack traces to users; handle timeouts and partial failures |
The list is an awareness starting point, not a compliance standard.

## 3. LLM and agent applications
- Prompt injection: treat all retrieved/user/tool text as data; separate instructions from data; never let model output directly grant permissions, run shell, or send messages without policy checks and human approval for risky actions.
- Output handling: validate model output against a schema before use; escape before rendering; never `eval`.
- Data leakage: don't put secrets or other users' data in prompts; redact PII before sending to external APIs; log prompts with care.
- Tool abuse: least-privilege tools, allow-listed commands, sandboxed execution, rate and cost limits.
- Supply chain for models: pin model/version; verify downloaded weights (hash, `safetensors` over pickle).

## 4. Commands (run, read results, fix)
```bash
gitleaks detect --source .            # secrets in repo history
pip-audit            # Python   |  npm audit --omit=dev   # Node
govulncheck ./...    # Go       |  cargo audit            # Rust
osv-scanner -r .     # any lockfile, OSV database
semgrep --config auto .               # static analysis incl. OWASP rules
```
Tools missing -> install per their official docs; report what couldn't run.

## 5. Personal and health data (Vietnam)
- Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15 is in force from 01/01/2026, detailed by Nghị định 356/2025/NĐ-CP. Check current status, sensitive-data categories (health data handling), consent and cross-border transfer duties with `vn-legal-policy-research` (research kit) if installed, otherwise on vbpl.vn / chinhphu.vn, before design sign-off; this skill gives engineering controls, not legal advice.
- Related laws to check (verified 24/11/2026, re-verify before citing): Luật Dữ liệu 60/2024/QH15 (effective 01/7/2025); Luật Trí tuệ nhân tạo 134/2025/QH15 (effective 01/3/2026: risk tiers, labelling AI-generated content) with Nghị định 142/2026/NĐ-CP (effective 01/5/2026); Luật Công nghiệp công nghệ số 71/2025/QH15 (effective 01/01/2026; its AI provisions, including Chương IV, were repealed from 01/3/2026 by Luật 134/2025); Luật An ninh mạng 116/2025/QH15 (effective 01/7/2026, replacing Luật An toàn thông tin mạng 86/2015 and Luật An ninh mạng 2018) with Nghị định 331/2026/NĐ-CP (information system levels) and 333/2026/NĐ-CP (details, business duties), both effective 19/8/2026; Nghị định 356/2025/NĐ-CP, amended from 15/11/2026 by Chương VII of Nghị định 392/2026/NĐ-CP (processing and transfer impact assessment dossiers still due within 60 days on Mẫu 01a/01b and 02a/02b as in 356; review now 11 working days, by the Bộ Công an data protection agency or provincial Công an); sanctions for cybersecurity and personal data: Nghị định 330/2026/NĐ-CP (effective 19/8/2026); sanctions for data: Nghị định 363/2026/NĐ-CP (effective 11/11/2026); health data: Nghị định 102/2025/NĐ-CP, Thông tư 13/2025/TT-BYT (hồ sơ bệnh án điện tử), Luật Khám bệnh, chữa bệnh 15/2023/QH15.
- Engineering controls: collect the minimum; consent records; encryption at rest and in transit; role-based access with audit logs; de-identification/pseudonymisation for analytics and research; retention and deletion jobs; data-subject request handling (access, correction, deletion).

## 6. Review output
Findings ranked Critical/High/Medium/Low, each with `file:line`, concrete exploit scenario, fix, and test that proves the fix. End with what was not checked.

## Top-level practice (SFIA 9, CWA 18398 AI roles)
Targets from the SFIA Foundation mapping of CWA 18398:2026 (eng-product-kit `sfia-growth-plan/references/cwa18398-ai-roles.json`). Read level text at https://sfia-online.org/en/skillcode/9/<CODE> and paraphrase; never copy. Skills produce the work products of these levels; accountability stays with the people who hold the role.
Targets: SCTY L7, PENT L6, THIN L6, VUAS L5; with SCAD, IAMT, INAS. Roles: AI Security Specialist (3-6), CAIO and AI Risk Manager (SCTY to 7).
- L5: leads AI threat modelling, vulnerability assessment and security testing of AI systems (prompt injection, data poisoning, model extraction, supply chain of models and datasets, agent tool abuse).
- L6: sets the AI security testing programme (red team and penetration test scope, frequency, rules of engagement), threat intelligence intake for AI-specific threats (MITRE ATLAS, OWASP LLM and agent lists, vendor advisories), and secure ML lifecycle standards.
- L7 (SCTY): sets information security strategy and policy that covers AI across the organisation, aligned with risk appetite and law; accountable for the security posture reported to the board.
- References to check live: ISO/IEC 27001:2022; ISO/IEC 27090 on AI security threats (iso.org showed it under publication when checked on 2026-11-24).
Work products: AI security policy, AI threat model template, testing programme, threat intelligence digest, security posture report.
