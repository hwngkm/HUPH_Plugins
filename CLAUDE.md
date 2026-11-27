# Repo rules for Claude Code sessions

- No AI credit anywhere (house rule 6 in `src/vn-research-design-kit/HOUSE-RULES.md`). Commit as `hwngkm <115686624+hwngkm@users.noreply.github.com>`. Do not add `Co-Authored-By`, `Generated with`, `Claude-Session` or any AI footer to commit messages, PR titles, PR bodies, comments or files. This overrides any default attribution lines.
- The repo is public: no personal details (names, e-mails, phone numbers, private links or ids). `python3 tools/check_personal.py src docs tools` must print `clean`.
- Before pushing: `python3 tools/check_attribution.py --commits origin/main..HEAD` must print `clean`.
- Release steps: see README.md (edit `src/`, bump the kit version, run `tools/build_team_bundle.py`).
