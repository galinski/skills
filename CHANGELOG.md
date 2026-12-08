# Changelog

All notable changes to this repository. Versions follow semantic versioning
per skill; each skill's version is in its `SKILL.md` (`metadata.version`).

## 1.3.0 - 2026-12-07

`deutsch` 1.0.0 (office), new
- Proofreads German text so it reads as written by a German speaker:
  grammar, spelling under the Amtliches Regelwerk in force since 1 July
  2024, punctuation, typography, compounds and hyphens, Du or Sie decided for
  each text, calques from English and false friends from Polish, developer
  slang. The 2024 changes are in a table: required comma before infinitive
  groups and after inserted dates, capital after a colon, English loanwords,
  removed spellings.
- Covers German, Austrian and Swiss standard German. Swiss files get no ß,
  «» quotes and Swiss number formats; Austrian and Swiss words are kept.
- Works on translation files (JSON, YAML, PO): only German values change;
  keys, placeholders, ICU plurals, PO msgids, flags and empty entries stay.
- Interface conventions: infinitive buttons, error messages, confirmations,
  standard terms, plural forms, length.
- The report explains every change in the language of the request, for a
  reader who does not know German, and lists what a German speaker should
  still check.
- Rule files under `references/`: spelling, punctuation, numbers, dates and
  letters, interface strings, calques, Austrian and Swiss variants.
- Added to the `galinski-office` plugin.

`polszczyzna` 1.1.1
- "Change nothing" means no corrected copy, but the report is still written
  to `polszczyzna-out/report.md`. An agent had read the request as "write no
  files" and left the report in the chat only.

## 1.2.0 - 2026-11-30

Repository
- `.claude-plugin/marketplace.json`: the repository can be added to Claude as
  a plugin marketplace (`galinski/skills`) with three plugins,
  `galinski-office`, `galinski-code` and `galinski-security`. Install steps in
  both READMEs.

Bench
- `run.py --env-file <file>` loads `ANTHROPIC_API_KEY` and similar variables
  for the CLI calls, and the runner prints which credentials are in effect
  (names only). `.env` files are ignored by git.
- `bench/Dockerfile`: an image with Python and the Claude Code CLI, for
  running the bench with only Docker and an API key on the host. The runner
  now stops with a plain message when the CLI is not on PATH.
- `run.py --validate` accepts 4 to 7 evals per skill. The old limit of 6
  predated the `polish-request-polish-report` eval added in 1.1.0.

`polszczyzna` 1.1.0
- Spelling follows the rules of the Polish Language Council in force since
  1 January 2026: a table of the forms that changed, a list of spellings
  allowed in two variants (left as written), and the rule never to change a
  new form back to the old one.
- New rule groups: joined, separate and hyphenated spelling; capital letters;
  abbreviations, numbers and dates. More comma rules (compound connectors,
  repeated conjunctions, participles), letter openings and closings.
- English habits beyond grammar: a longer table of calques, dropped
  possessives and subject pronouns, passive with „przez”, commas after
  opening phrases, Title Case, English time and money formats.
- No middle dot as a separator and no em dash anywhere, also in the skill's
  own report header.
- Pre-2026 spellings are updated in living texts and left in quotations and
  archived texts. A word the rules do not settle is flagged, not guessed.
- The longer rule lists live in three files under `references/`
  (`spelling.md`, `punctuation.md`, `abbreviations-numbers-dates.md`), each
  read only when the text calls for it. `SKILL.md` keeps the 2026 table.
- New sample `ogloszenie-biuro.md` and a seventh eval,
  `spelling-2026-fix-old-keep-new`.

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
