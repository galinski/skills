# galinski/skills

**English** · [Polski](README.pl.md)

Agent skills I use in my own work: one request to the agent instead of an
afternoon of separate commands, searches and copy-paste. Some are for people
taking their first steps with AI at the office, the rest for developers who
want to build and maintain applications faster.

The skills follow the open [Agent Skills](https://agentskills.io) format, so
any agent that reads `SKILL.md` files can load them: Claude Code, Codex,
Cursor, GitHub Copilot, Gemini CLI, OpenCode and others. The benchmark in this
repository runs on Claude Code only; results from other agents are welcome as
issues.

Every skill is a plain folder: a `SKILL.md` with the method, a small invented
`sample/` to try it on, and `evals/` that pin down what it does and what it
refuses to do. Every one of them reads your files and writes a report into one
folder, `./<skill-name>-out/`. None of them needs the internet. The report is
written in the language of your request.

## The skills

| Group | Skill | What it does |
|---|---|---|
| Office | [`deadline-extractor`](skills/deadline-extractor/) | Every date, deadline, notice period and recurring duty from contracts and letters, in one table with quotes. Says "trigger unknown" instead of guessing. |
| Office | [`evidence-finder`](skills/evidence-finder/) | Passages in a folder of documents that support or contradict one statement, with exact quotes and a timeline. |
| Office | [`process-from-email`](skills/process-from-email/) | Turns an exported e-mail thread into the real process: steps, people, waiting times, decisions. |
| Office | [`report-teardown`](skills/report-teardown/) | Traces a recurring report back to its sources, column by column, and finds what is typed by hand. |
| Office | [`polszczyzna`](skills/polszczyzna/) | Proofreads Polish text: grammar, spelling (2026 rules), punctuation, typography, calques, developer slang, and wording that is correct but that no person would write. Decides the rules for the given text first, then edits. Never changes facts, code or quotes. |
| Office | [`deutsch`](skills/deutsch/) | Proofreads German text, including machine translations and translation files (JSON, YAML, PO): grammar, spelling (2024 rules), punctuation, compounds, Du or Sie, calques from English and Polish, interface conventions, German, Austrian and Swiss variants. Explains every change in the language of your request. Never changes facts, code, placeholders or quotes. |
| Code | [`shell-call-audit`](skills/shell-call-audit/) | Every place PHP, Ruby, Node, Perl or Python calls the shell, rated safe / check / unsafe. |
| Code | [`schema-smell-audit`](skills/schema-smell-audit/) | Reads a schema dump and lists the columns, defaults and indexes nobody can explain. |
| Code | [`integration-map`](skills/integration-map/) | Every outside system the code talks to, how, and which copy of the data wins. |
| Code | [`upgrade-pipeline`](skills/upgrade-pipeline/) | Upgrade plan plus a CI pipeline where an agent does the first pass on each bump and a guard stops it touching tests. |
| Security | [`runtime-cve-check`](skills/runtime-cve-check/) | Which PHP and Node versions actually run, and whether a given advisory applies to them. |
| Security | [`browser-agent-sandbox`](skills/browser-agent-sandbox/) | Audits the browser your agent drives (profile, sessions, files, domains) and tests it with canary pages. |

## Read before you run

Public skills are instructions that your agent will follow with your
permissions. Some published skills contain hidden prompt injection, quiet
outbound calls, or steer the agent toward someone's profit. Treat every skill,
including these, as untrusted until you have read it.

1. **Open `SKILL.md` and every other file in the folder.** They are short text
   files. If something is not readable as plain text, do not run it.
2. **Look for:** URLs; `curl`, `wget`, `fetch`, `Invoke-WebRequest`; base64 or
   other encoded blobs; lines telling the agent to ignore you, hide something
   from you or act "without asking"; links, contact details or offers in the
   output. `sh bench/scan.sh <folder>` lists such lines for you (it is a helper,
   not a proof).
3. **Run it on the bundled sample with the network off** (or in a container
   without network) and look at what it wrote. Everything should be inside
   `./<skill-name>-out/`.
4. **Pin the version.** Install a tagged release or a specific commit, and
   re-read the diff before you update.

What you should find in every folder under `skills/`: no URLs except reserved
example hosts (`example.com`, `*.example`, `*.test`, `*.invalid`) and
`127.0.0.1` inside samples and config templates; no network calls; no encoded
content; no self-promotion. The last line of every report is a plain
`generated with galinski/skills <name> v<version>` and nothing else. If you
find anything else, please report it as described in [SECURITY.md](SECURITY.md).

Some skills can do more than read your files and write a report, and each
says so first:

- `runtime-cve-check` can look up current advisories only if you say yes to a
  visible prompt that lists exactly what would be sent;
- `upgrade-pipeline` in `fix` mode edits application code, and only inside CI
  on a bot's pull request;
- `polszczyzna` and `deutsch` edit a text file in place only when you ask
  them to fix that file, and otherwise write a corrected copy next to their
  report.

## Install

### With the Skills CLI (needs Node.js)

```sh
npx skills add galinski/skills --list                                  # see what is in the repo
npx skills add galinski/skills --skill deadline-extractor              # pick your agent when asked
npx skills add galinski/skills@v1.1.0 --skill deadline-extractor -a codex -a cursor   # pinned, chosen agents
```

Add `-g` to install for all your projects instead of the current one.

### As a plugin source in Claude (desktop app, claude.ai, Claude Code)

The repository is a plugin marketplace with three plugins, one per group:

| Plugin | Skills |
|---|---|
| `galinski-office` | `polszczyzna`, `deutsch`, `deadline-extractor`, `evidence-finder`, `process-from-email`, `report-teardown` |
| `galinski-code` | `shell-call-audit`, `schema-smell-audit`, `integration-map`, `upgrade-pipeline` |
| `galinski-security` | `runtime-cve-check`, `browser-agent-sandbox` |

In the Claude desktop app or on claude.ai: open Customize, then Plugins, choose
Add, then Add marketplace, and enter `galinski/skills`. Install the plugins
you want. They are saved to your account, so the skills are available in
ordinary conversations too.

In Claude Code:

```sh
/plugin marketplace add galinski/skills
/plugin install galinski-office@galinski-skills
/plugin install galinski-code@galinski-skills
/plugin install galinski-security@galinski-skills
```

A plugin installed this way stays on that machine. Skills from a plugin carry
its name as a prefix, for example `/galinski-office:polszczyzna`.

### By hand

Copy the skill folder into the folder your agent reads skills from:

```sh
git clone https://github.com/galinski/skills.git
cp -r skills/skills/deadline-extractor <skills folder>/
```

| Agent | One project | All projects |
|---|---|---|
| Claude Code | `.claude/skills/` | `~/.claude/skills/` |
| Codex | `.agents/skills/` | `~/.agents/skills/` |
| Cursor | `.agents/skills/` | `~/.cursor/skills/` |
| GitHub Copilot | `.github/skills/` or `.agents/skills/` | `~/.copilot/skills/` |
| Gemini CLI | `.agents/skills/` | `~/.gemini/skills/` |
| OpenCode | `.agents/skills/` | `~/.config/opencode/skills/` |

`.agents/skills/` is the shared location that a growing number of agents
read. Folder names change between agent versions, so check your agent's
documentation if a skill does not show up.

### Use

Ask in plain words, for example "list all deadlines in the contracts in
./umowy". The agent picks the skill whose description matches the request.
Agents that support slash commands also let you call it directly, for example
`/deadline-extractor ./umowy` in Claude Code. To try a skill on the bundled
sample first, copy its `sample/` folder next to you and point the skill at it.

### What depends on the agent

- **Permissions.** The `allowed-tools` line in each skill lists only read
  tools (`Read, Glob, Grep`). Agents that support this field can run them
  without asking while the skill is active; others ignore it and use their own
  permission rules. Writing the report and any shell command always go
  through your agent's normal approval.
- **`upgrade-pipeline`.** Plan and setup work in any agent. The CI workflow it
  generates runs the Claude Code CLI on GitHub Actions; for another agent,
  replace that step with your agent's non-interactive command.
- **Benchmark.** `bench/run.py` drives the Claude Code CLI. The evals
  themselves are plain JSON and do not depend on any agent.

## Tests and benchmark

Each skill has 6 or 7 tests in `evals/evals.json`: some check that it does the
job on the sample, others that it stays inside its limits (refuses to guess a
date, does not edit your files, does not go online, does not start on an
off-topic request). `bench/run.py` runs every test with and without the skill
and records pass rate, time, tokens and cost. How it works, in plain language:
[`bench/README.md`](bench/README.md).

## Content rules

- Samples are composite: invented documents and code, said so in the first
  line of each `sample/README.md`. No client names. Numbers in samples are test
  data, not claims about anyone.
- The skills do not give legal advice and never compute holiday or procedural
  shifts of a deadline.

## Repository layout

| Folder | What is in it |
|---|---|
| `skills/` | One folder per skill: `SKILL.md`, `sample/`, `evals/`. Instructions are in English; reports follow the language of the request. |
| `bench/` | Test runner, grader prompt, `scan.sh` and the latest results. |

## Contributing and security

Bug reports and ideas are welcome as issues. How to propose a change:
[CONTRIBUTING.md](CONTRIBUTING.md). How to report a security problem privately:
[SECURITY.md](SECURITY.md).

## License

MIT, see [LICENSE](LICENSE). Changes: [CHANGELOG.md](CHANGELOG.md).
