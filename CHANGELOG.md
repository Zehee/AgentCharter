# Changelog

Format based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).
This project follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## Versioning Policy

- **`collaboration/README.md`** carries the runtime version (`v3.4.1`) — Agents see this. Updated on every release.
- **`CHANGELOG.md`** carries the full history with patch versions (`3.4.1`). The `[Unreleased]` section accumulates changes between releases.
- **Git tags** mark releases (e.g. `v3.4.1`).
- **`README.md` (outer)** is a marketing page — it does not carry a version number.

## [Unreleased]

### Added

- **Translation state manifest** — `.translation-state.json` records the source hash at last successful translation; `translate-en.py --check` is now truthful (was permanently "9 files stale" since a translated file can never byte-match its Chinese source) and CI no longer re-translates everything on every push
- **CLI whitelist routing matrix** — 4 subprocess tests: agent.py accepts `new-proactive-report` (end-to-end), tpm.py accepts `new-notice` (file lands in inbox/), TPM-only TASK/NOTICE rejected by agent.py; whitelist assertions now suffix-agnostic — regression suite grows to 45 tests
- **English index for wolf-judge examples** — `examples_en/README.md` (full translated index of the case files; the CN side had one, EN visitors landed on a bare directory listing)

### Changed

- **translate-en.py refuses `[TODO: translate]` output** — an API failure no longer overwrites good English files (script-level enforcement, same principle as the CI guard); failed files are retried next run
- **Dead translate entry removed** — `collaboration/scripts/README.md` was listed as both `translate` and inside the `copy-dir` of `scripts/` (copy masked the translation and reverted its output)
- **`--check` copy-dir drift detection** — file counts → per-file hash comparison, matching the three-copy sync guard's criteria
- **sync-english.yml** — commit step now includes `.translation-state.json`
- **`_common.py` imports consolidated** — `classify` / `validate_all` / `archive_chain` hoisted to module top; removed a wrong-directory `sys.path.insert` in `_archive_chain` (inserted `lib/` while `archive.py` lives in `scripts/` — only worked by luck of the entry-script's directory)

### Fixed

- **wolf-judge CN index corrections** — English link pointed to a nonexistent `./README_en.md`; the review-report section header referenced the abolished `reviews/` directory (now annotated: paradigm dirs since v3.3.0); the naming-demo row claimed a `_PETER` filename suffix the actual file doesn't have (now shows archived filenames as-is with a pre-v3.3.0 convention note)
- **daily-check unfilled-field false positives** — `{{var}}` inside inline code spans (prose references like `` `{{round}}` `` in DECISION_023/024) no longer flagged as unfilled template fields
- **`agent.py` whitelist gap** — `new-proactive-report.py` existed but was rejected by the External Agent CLI; the flagship proactive-report channel (one of REGISTER's five core actions) is now callable
- **scripts/README.md inventory** — 4 scripts (`new-notice` / `new-proactive-report` / `new-reply` / `new-review-task`) were never mentioned; full 20-script inventory added, TEST_REPORT creation path corrected (via `charterTool` with `ref` = TASK_TEST's NNN)
- **Historical doc disposition** — `docs/governance-sharding-20260609.md` carries a header note: its `details/` directory and 4 links were proposal sketches, never implemented
- **sync-english.yml commit step would never run** — its guard `if: env.LLM_API_KEY != ''` referenced a step-scoped env from a *different* step (GitHub Actions' env context doesn't cross steps), so the condition was always false and translated files would have been silently discarded even with a key configured; `LLM_API_KEY` now defined at job level

## [3.4.2] — 2026-11-20

### Fixed

- **P0: false-pass validator** — `validate_all()` now returns `{"summary", "files"}`; `validate-all.py` and `charterTool('TPM','validate-all')` report real pass/fail counts (previously always 0 failed)
- **P0: CLI crashes** — `validate-all.py` / `validate-file.py` pass `Path` instead of `str` (AttributeError on every run)
- **P0: naming regex rejected hyphenated identities** — `DECISION_..._TPM-PAIR.md` (25/25 in live instance) judged UNKNOWN; identifiers now allow intra-segment hyphens (`TPM-PAIR`, `TRI-PAIR`)
- **P0: unknown-name files skipped all checks** — unknown filenames now get best-effort type guess + content/cross-ref validation
- **P0: ACTIONS.md parsing hardcoded Chinese headers** — English `ACTIONS.md` (Channel/Purpose/Direction) now parses; header keys normalized
- **P0: REVIEW_REPORT creation broken** — "paradigm-dependent" storage line unparseable; `charterTool` gained `target_dir` override, `new-review-report.py` passes its detected paradigm dir, `outbox/` is the fallback
- **P1: PROACTIVE_REPORT / NOTICE / REPLY / BLOCKING creation broken** — wrongly demanded a `ref`; these types now auto-number (scanning active + archive dirs)
- **P1: REPORT cross-references searched wrong dirs** — now `outbox/` + `archive/outbox/`
- **P1: multi-round files invisible to patrol** — `REPORT_NNN_R1` / `REVIEW_REPORT_NNN_R1` now matched
- **P1: strict name checks** — lowercase identifiers and invalid calendar dates rejected with clear errors
- **P1: bilingual header validation** — content checks accept Chinese or English field synonyms; English-path instances no longer false-flag Chinese template output
- **P1: REVISION reference semantics** — accepts `REPORT` as source (TPM-direct paradigm), not only `REVIEW_REPORT`
- **P1: archive read-marker bilingual** — `> ✅ READ BY` accepted alongside `> ✅ 已读 BY`
- **P1: Windows console encoding** — `charterTool` reconfigures stdout/stderr; subprocess decode forced UTF-8 (GBK console crash fixed)
- **P1: TODO generator** — emits the spec-correct three-segment `TODO_NNN_DESC_SOURCE.md` (was two-segment, violating its own regex)
- **P1: REVIEW_TASK generator** — optional DESC segment now emitted (regex already allowed it)
- **P2: CLI command whitelist** — `agent.py NAME ../../x.py` arbitrary-script execution blocked
- **P2: dead code** — removed `agent.py::_auto_proactive_report` (JSON-era leftover; `new-decision.py` implements the body-mode handoff)
- **P2: nested copy residue** — `scripts/scripts/` (2 copies) removed; sync guard now detects extra files, not just missing ones
- **P2: import dual-track** — `lib/validate.py` flat-imports `naming`; `_common.py` local imports hoisted to module top
- **P2: REGISTER reviews/ residue** — 4 spots (CN + EN) writing REVIEW_REPORT to the abolished `reviews/` dir
- **Ghost dirs** — empty `collaboration/docs/` and undefined `collaboration/archive/events/` removed; archive destinations now list `todos/` (which archive.py actually supports)
- **Redline text** — charter naming redline no longer claims a `{recipient}` segment for all types (DECISION/TODO have none)
- **daily-check metrics** — `read_markers` now counts inbox + outbox (was silently first-dir-only)

### Added

- **`new-todo.py` / `new-task-test.py`** — missing CLI wrappers (TODO auto-numbered with SOURCE segment; TASK_TEST); `new-todo.py` added to the tpm.py whitelist it was silently locked out of
- **Bilingual templates** — all 15 templates carry a `🌐 Purpose(EN)` line; `templates/README.md` bilingual index (writer/location/purpose)
- **TODO auto-numbering** — scans `todos/` + `archive/todos/` for the next NNN
- **Governance metrics in `daily-check.py`** — review coverage (REVIEW_REPORT/REPORT), ACCEPT count, read-marker ratio reported on every patrol
- **DESC fallback warning** — creation result warns when DESC is auto-generated from the title (suggests `<!-- DESC: ENGLISH-DESC -->`)
- **Regression suite** — `tests/test_scripts.py`, 31 tests: naming roundtrip, contract shapes, bilingual ACTIONS parsing, sandboxed creation of all 14 creatable types, three-copy sync guards (scripts + templates + live README), archive logic guards, README snapshot guard, parser robustness, README section parity
- **Independent CI quality gate** — `.github/workflows/quality.yml` runs compileall (3 copies) + regression tests on every push/PR, no longer tied to the translation workflow's path triggers
- **English core docs** — `collaboration_en/README.md`, `TPM.md`, `review-guide.md` fully translated; corrupted `collaboration_en/TPM.md` repaired
- **Live-instance fulfillment** — 👑 signed, CHARTER v1.1, PROJECT/dashboard/REGISTER filled; first end-to-end chain archived (TASK_040 → REPORT_040 → REVIEW_REPORT_040 ACCEPT); errata annotations on DECISION_008/018/025, REPORT_037_R1/R2, RULES_CATALOG

### Changed

- **CI hardening** — sanity gate before translation; no API key ⇒ skip translation instead of committing `[TODO: translate]` files
- **README** — badges, "When NOT to use" honesty section, Star/contributing CTA (CN + EN), live-instance counts corrected (25 DECISION / 34 TASK / 7 TODO)
- **AGENTS.md** — Commands rewritten to actually-executable forms; architecture table refreshed; Notes records the regression baseline
- **CONTRIBUTING / PR template** — structure tree updated; PR checklist requires three-copy sync + green tests; PR & Issue templates bilingualized
- **Log operation enum** — framework spec extended with `Archive` / `Annotate` / `Execute` / `Plan` (real-world high-frequency operations found by auditing live logs); historical log entries kept verbatim
- **Practice-case onboarding** — `practices/TEMPLATE.md` skeleton (bilingual headings, "what you rejected" section) + quality checklist in `practices/README.md`

## [3.4.1] — 2026-06-12

### Added

- **Unified tool entry `charterTool`** (`collaboration/scripts/_common.py`) — single function with three call forms: patrol (`charterTool("KIMI")`), command (`charterTool("TPM", "archive")`), and create (`charterTool("KIMI", "REPORT", body="...", ref="042")`). Body mode writes markdown directly without `{{variable}}` template filling.
- **Body-mode CLI for all `new-*.py` scripts** — read body from stdin or `--body file.md`; `--ref NNN` for non-auto-numbered types.

### Changed

- **Templates cleaned** — body-field `{{variables}}` replaced with instructive `>` blocks; only filename-related placeholders retained as reference.
- **JSON input removed** — `run_and_exit` and CLI entries (`agent.py`, `tpm.py`, `new-*.py`) now reject old-style JSON arguments with a clear migration hint to body mode.
- **Case-insensitive throughout**: JSON keys (`DESC`/`desc`/`Desc`) normalized to uppercase in `run_create_flow`. Filename validation (`classify`/`validate_name`) now uses `re.IGNORECASE` on all patterns. Patrol scans already had `re.IGNORECASE`.

## [3.4.0] — 2026-06-11

### Added

- **Script system** (`collaboration/scripts/`) — Python CLI tools, zero third-party deps. `agent.py` is the single entry point. Templates parsed at runtime via `{{variable}}`. File flow validated against ACTIONS.md. Redlines auto-appended on every call. See `collaboration/scripts/README.md`.
- **Daily patrol** (`collaboration/scripts/daily-check.py`) — full scan of inbox/outbox/decisions for naming, content, and cross-reference compliance.
- **Three review paradigms** (see `collaboration/review-guide.md`) — TPM direct / delegated / self-loop with file flow diagrams.
- **Collaboration decoupled from project root** — `collaboration/` can live anywhere. No config files, no environment variables.

### Changed

- **Reviews directory removed** (`collaboration/reviews/`, `collaboration_en/reviews/`) — REVIEW_REPORT moved to inbox (self-loop) or outbox (delegated) depending on paradigm.
- **Naming convention unified** — all template filenames now use `_author@recipient.md` double suffix. Historical files unaffected.
- **Review task template retained** — marked as "delegated review only".
- **Template validator** (`extras/template-validator/`) → merged into `scripts/lib/`. `scripts/` is the recommended single entry point.
- **CHARTER.md** — added §7 Redlines section. Scripts auto-read `—` to `！` text for every command output.

### Fixed

- **External relative links removed** from `collaboration/README.md` — `../practices/` no longer hardcoded. `collaboration/` is now fully standalone.
- **Evaluation doc** (`docs/evaluation-20260609.md`) — strengths, weaknesses, applicability, fundamental trade-offs
- **Management plan doc** (`docs/management-plan-20260609.md`) — three-phase execution roadmap if managed by Kimi
- **Governance sharding analysis** (`docs/governance-sharding-20260609.md`) — compression vs sharding strategies for rule governance as the framework scales
- **ARCHIVED docs** moved to `docs/archive/` to keep the root docs directory focused on active analysis
- **Archive cleanup** — removed stale `docs/archive/` references and outdated upgrade reports
- **Quick reference expanded** (`collaboration/README.md` §12 / `collaboration_en/README.md` §12) — added 3 entries: pick up revision, pick up test task, check backlog

## [3.3.0] - 2026-06-10

### Added

- **DECISION file type**: 15th template (`DECISION_NNN_DATE_AUTHOR.md`) — structured records of human-AI pair decisions with verbatim reasoning chains
- **collaboration-live/**: the framework's own collaboration instance — 9 DECISIONs, 12 TASKs, 2 TODOs, open to the community
- **Pair decision recording guidelines** in `collaboration/README.md` §6
- **TPM principle #10**: strategic decisions must be filed as DECISION files
- **`docs/decision-protocol.md`**: complete optional spec
- **`docs/deep-dive-20260609.md`**: 21-round dialogue analysis with DeepSeek
- **Bilingual support**: English `collaboration_en/` + `README.md` (EN) + `README_CN.md` (CN)
- **Cooperation Charter**: `collaboration/CHARTER.md`, moved to project root by TPM on init as the supreme global rules
- **ACTIONS.md**: built-in empty template with field reference, channel type quick reference, and examples
- **GitHub community files**: Issue templates (bug + feature), PR template, SECURITY.md
- **TPM Core Principles rewritten**: 8 new principles — project partner, full lifecycle ownership, Agent manager, transparent reporting, tooling ownership, no business code, sole Git authority, concise output
- **CHARTER.md root migration**: TPM moves CHARTER.md to project root `../CHARTER.md` on init; all Agents share the same supreme rules
- **Sub-Agent background loop**: explicitly states Native Sub-Agents should be created in background mode with in-memory loop scanning

### Changed

- **Human-AI pair is now first-class**: TPM and External Agent explicitly labeled as "default human-AI pair." Sub-Agent (Native) as "pure AI"
- **Bidirectional reference chain**: TASK/PROACTIVE_REPORT/TODO all link back to DECISION files
- **README.md / README_CN.md rewritten**: "Trust, not control" philosophy front and center, human-AI pair narrative replaces framework-feature narrative
- **collaboration/README.md v3.2 → v3.3**: DECISION type in quick reference, archive rules, directory tree. 14 → 15 templates
- **AGENTS.md → TPM.md**: prevents AI tools from auto-loading it into non-TPM Agent prompts
- **Guard statement**: TPM.md top line `🛑 Your user must have explicitly told you "You are the TPM"`
- **Initialization extracted**: moved from §1 to standalone `## Initialization` section (6 steps)
- **TPM init command**: `You are TPM. Read the collaboration directory and start working.`
- **Agent onboarding command**: `Read the collaboration directory and join the team.`
- **TPM authority tabularized**: §2 rewritten as T-P-M 3D authority table (18 items + 6 red lines)
- **Outer README rewritten**: philosophy, TPM-centric mode, comparison table (4 types × 9 dimensions), MCP comparison (7 dimensions), extensibility, zero-touch onboarding, user project structure
- **collaboration/README.md streamlined**: 580 → 268 lines, removed marketing language, Agent-focused
- **Deleted scripts/**: runtime tools violate the framework's "files-only" philosophy
- **CONTRIBUTING.md rewritten**: updated project structure, Agent-perspective rules

### Fixed

- TPM.md §3.1 patrol flow residual "keep for one day" (abolished)
- TPM.md §5.5 stale section reference → §5, Task Lifecycle
- REGISTER.md stale REVIEW_TASK references → REPORT → REVIEW_REPORT direct-write pattern
- PROJECT.md TPM role description updated to "Task Planning Manager"
- TPM.md §10 .gitignore description changed from blanket to tiered exclusion
- .gitignore comment stale name AGENTS

## [3.2.0] - 2026-06-06

### Added

- **Practice case system**: `practices/` directory for community practice cases
  - First case: wolf-judge (5-person team, full-stack project, 120+ tasks)
  - Practice contribution guide

### Changed

- **collaboration/README.md major expansion**: 106 → 430+ lines, 4 → 13 sections
  - Completed general rules, task & reports, role definitions, onboarding, best practices
- **REGISTER.md upgraded**: 3 → 5 actions (added proactive report, blocking dependencies)
- **5 templates generalized**: NOTICE/LOG_ENTRY/REPLY/TASK_TEST/TODO had instance references removed

## [0.1.0] - 2026-05-30

### Initial Release

- Framework spec, 8 file templates, registration form, project config

[Unreleased]: https://github.com/Zehee/AgentCharter/compare/v3.4.2...HEAD
[3.4.2]: https://github.com/Zehee/AgentCharter/compare/v3.4.1...v3.4.2
[3.4.1]: https://github.com/Zehee/AgentCharter/compare/v3.4.0...v3.4.1
[3.4.0]: https://github.com/Zehee/AgentCharter/compare/v3.3.0...v3.4.0
[3.3.0]: https://github.com/Zehee/AgentCharter/compare/v3.2.0...v3.3.0
