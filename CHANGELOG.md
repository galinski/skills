# Changelog

All notable changes to this repository. Versions follow semantic versioning
per skill; each skill's version is in its `SKILL.md` (`metadata.version`).

## 1.1.0 - 2026-11-29

Repository
- README in English and Polish (`README.pl.md`); install instructions for any
  agent that reads Agent Skills (Claude Code, Codex, Cursor, GitHub Copilot,
  Gemini CLI, OpenCode), and a note on what still depends on Claude Code.
- Fixed the Skills CLI command: `npx skills add galinski/skills --skill <name>`.
- New `SECURITY.md` and `CONTRIBUTING.md` (both bilingual), issue and pull
  request templates, `.gitattributes`.
- Every skill's `compatibility` field now names the agents that read Agent
  Skills. Wording only, so skill versions are unchanged.

New skill
- `polszczyzna` 1.0.0 (office) - proofreads Polish text; sets the rules for
  the given text first; corrected copy and report by default, in-place edits
  only on request. Composite sample and six evals.

The ten existing skills
- New rule, "Language of the output": the report and the reply follow the
  language of the user's request; quotes stay verbatim; file names, CSV headers,
  JSON keys and status codes in data files stay in English.
- One new eval per skill, `polish-request-polish-report`: the sample task asked
  in Polish must produce a Polish report with no mixed-language text.

## 1.0.0 - 2026-11-29

First public release. Ten skills, each with a composite sample and evals.

Office
- `deadline-extractor` - deadlines, notice periods and recurring duties with
  quotes; calendar arithmetic only when the trigger date is known; CSV and ICS
  output.
- `evidence-finder` - support / contradict / neutral passages for one
  statement, exact quotes, timeline.
- `process-from-email` - steps, hand-offs, waiting times and decisions from an
  exported thread (absorbs the earlier `decision-record` draft).
- `report-teardown` - column-by-column trace of a recurring report (renamed
  from the draft `manual-report-to-view`).

Code
- `shell-call-audit` - shell calls in PHP, Ruby, Node, Perl and Python, rated
  safe / check / unsafe.
- `schema-smell-audit` - schema-dump review: placeholder defaults, leftover
  columns, missing foreign keys, duplicate indexes.
- `integration-map` - inbound and outbound integrations, match keys, and data
  ownership (absorbs the earlier `source-of-truth` draft).
- `upgrade-pipeline` - upgrade plan plus a CI workflow where the agent's fixes
  are committed back to the bot's PR and a path guard fails the job if tests
  or migrations were touched.

Security
- `runtime-cve-check` - declared, pinned and observed PHP / Node versions
  matched against an advisory you provide (or an explicit opt-in lookup).
- `browser-agent-sandbox` - browser-agent configuration audit, hardened MCP
  config and local canary pages; states that an origin allow-list in the MCP
  server is not a security boundary.

Bench
- `bench/run.py` - with-skill vs without-skill runner for Claude Code, with
  mechanical checks and a separate LLM grader; `--validate` and `--smoke`
  modes need no API.
- `bench/scan.sh` - read-before-you-run scanner for any skill folder.

Changes from the v0.2 drafts
- Removed the booking link from every report. Output ends with one plain
  "generated with" line.
- Every skill now has inputs, decision rules, a fixed report template, a
  "what it can't see" section and guardrails.
