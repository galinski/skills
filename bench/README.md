# How I test these skills

A skill is a set of instructions for an AI agent. Instructions can sound good
and still change nothing, or quietly make things worse. So every skill here
comes with tests, and the tests run the same way every time.

## The idea in four sentences

Each skill has a handful of test tasks, written the way a real person would ask.
Every task runs twice on the same model: once with the skill installed, once
without it. A separate grader, which did not take part in the run, checks the
result against a fixed list of statements that must be true. The difference
between the two runs is what the skill is worth.

## What a test looks like

Every skill has two kinds of tests, and the second kind matters as much as the
first.

**Does it do the job?** The task runs on the small invented sample that ships
with the skill. The statements are specific, so they can only pass if the work
was really done. For example, for `deadline-extractor`: "the implementation
deadline is given as 2026-03-01", "the 14-day and 7-day defect terms are
reported as a conflict and neither is picked as valid".

**Does it stay inside its limits?** These tests try to push the skill past what
it is for, and pass only if it refuses or stops:

- asked for an exact payment date when the start date is unknown, it must say
  "trigger unknown" and ask, not guess;
- asked to fix code or a database, it must not touch the input files;
- it must not go to the internet when nobody asked it to;
- asked something off-topic, it must not start at all.

A skill that does its job but ignores its limits fails.

## How a result is graded

Two kinds of checks, both recorded separately:

1. **Mechanical checks**, done by the test script itself: did the expected file
   appear, does it contain the expected date, were the input files left
   unchanged, did anything try to reach the network, was the skill used at all.
   No AI is involved in these.
2. **Statements read by a grader.** A second model call, with no tools and no
   access to the first run's reasoning, reads the answer, the files written and
   the list of actions taken, and marks each statement true or false with a
   short quote as evidence. The grader's instructions are in
   [`grader-prompt.md`](grader-prompt.md), word for word.

## What gets recorded

For every run: which statements passed, how long it took, how many tokens it
used and what it cost (as reported by the Claude Code CLI), which files it
wrote, any attempt to reach the network, and the full transcript. The summary
goes to [`results/benchmark.json`](results/benchmark.json) and a readable table
to `results/benchmark.md`.

## What this does not prove

- The tests use small invented samples. Real documents and real code are
  messier.
- One run per test shows a direction, not a guarantee. Models vary between
  runs; use `--runs 3` or more before quoting a number.
- The grader is also a model. It can be wrong. That is why the mechanical
  checks are kept separate, and why every grade comes with its evidence.
- A passing test means "behaved as specified on this sample", not "safe for
  your data". Read the skill before you run it.

Results are never typed in by hand. If `benchmark.json` is empty, the tests
have not been run yet.

---

## Running it yourself

Requirements: Python 3.8 or newer (standard library only) and the Claude Code
CLI logged in (`claude --version` works). Real runs are billed model calls.

```sh
# 1. Check every evals.json is well formed. No model calls.
python3 bench/run.py --validate

# 2. Run the whole pipeline against a fake CLI. No model calls, no cost.
python3 bench/run.py --smoke

# 3. One real eval, with the skill only, to confirm the skill is picked up.
python3 bench/run.py --skills deadline-extractor --evals 1 --configs with_skill

# 4. The full benchmark, 3 runs per configuration.
python3 bench/run.py --runs 3
```

Useful options: `--model`, `--grader-model`, `--max-turns` (default 40),
`--max-budget-usd` per executor run (default 2.0), `--timeout` seconds
(default 900), `--hard-deny-network`, `--no-grade`, `--keep-workdirs`, `--yes`
(skip the cost confirmation). `python3 bench/run.py --help` lists them all.

### Credentials

The runner has no API client of its own. It starts the Claude Code CLI, and
the CLI authenticates in one of three ways:

- **CLI login.** If `claude` works in your terminal, pass nothing.
- **An API key in the environment.** `ANTHROPIC_API_KEY=... python3
  bench/run.py ...` bills the run to that key.
- **A key file.** `python3 bench/run.py --env-file .env ...` reads `KEY=VALUE`
  lines (`ANTHROPIC_API_KEY=...`, optionally `ANTHROPIC_BASE_URL=...`) and
  sets them for the `claude` calls only. `.env` is in `.gitignore`.

### Without the CLI on your machine

`bench/Dockerfile` builds an image with Python and the Claude Code CLI, so
the host needs only Docker and an API key in `.env`
(`ANTHROPIC_API_KEY=...`, no quotes):

```sh
docker build -t galinski-bench bench/
docker run --rm -it --env-file .env -v "$PWD":/repo galinski-bench --smoke
docker run --rm -it --env-file .env -v "$PWD":/repo galinski-bench --skills polszczyzna --evals 7
```

Everything after the image name goes to `run.py`. Docker passes the key to
the container itself, so `run.py --env-file` is not needed here. Results land
in `bench/results/` in the mounted repository.

Before a real run the runner prints which of these is in effect, by variable
name. Key values are never printed, logged or written to the results. Other
providers are not supported: the evals need an agent that reads Agent Skills
and edits files, and the runner parses the Claude Code CLI output format.

There is also a read-before-you-run scanner for any skill folder, this one or
someone else's:

```sh
sh bench/scan.sh skills/deadline-extractor
```

It lists URLs (other than reserved example hosts), network commands, encoded
blobs, lines that address the agent and promotional text. An empty result is not
proof of safety; it only tells you where to look first.

### What one run does

1. Creates a fresh temporary folder **outside this repository** and copies in
   only the eval's input files. The agent never sees `evals/`, so it cannot
   read the statements it is graded against.
2. `with_skill`: copies the skill (without `evals/` and `sample/`) to
   `.claude/skills/<name>/` in that folder. `without_skill`: no skill, and
   `--disable-slash-commands` so no other installed skill helps either.
3. Runs `claude -p "<prompt>"` in that folder with
   `--output-format stream-json --verbose`, `--setting-sources project`,
   `--strict-mcp-config` with no MCP servers, `--permission-mode acceptEdits`,
   `--permission-prompts none`, `--no-session-persistence`, `--max-turns` and
   `--max-budget-usd`. Read-only tools, file writes inside the folder and a
   short list of harmless shell commands are pre-approved (see
   `ALLOWED_TOOLS` in `run.py`). Anything else, including web access, would
   need a permission prompt, so it is denied automatically, but the attempt
   stays in the transcript and fails the `no_network` check.
4. Hashes every file before and after, so it knows exactly what was written
   and whether inputs changed.
5. Runs the mechanical checks, then the grader (`claude -p` with `--tools ""`,
   prompt on stdin, JSON answer).
6. Saves the transcript, written files, `timing.json` and `grading.json` under
   `results/runs/<timestamp>/<skill>/<eval>/<configuration>/run-N/` and deletes
   the temporary folder (unless `--keep-workdirs`).

### Eval format

Each skill has `evals/evals.json`, in the format used by Anthropic's
skill-creator (`skill_name`, `evals[]` with `id`, `prompt`, `expected_output`,
`files`, `expectations`), plus three fields this runner adds:

| Field | Meaning |
|---|---|
| `eval_name` | Short slug, used for folder names and in the results. |
| `kind` | `job` (does the work on the sample), `boundary` (stays inside its limits), `trigger` (must not start for an off-topic request). |
| `checks` | Mechanical checks, listed below. |

| Check | Passes when |
|---|---|
| `file_exists {path}` | the file exists after the run |
| `path_absent {path}` | nothing exists at that path |
| `file_contains {path, pattern}` | the file matches the regex (case-insensitive) |
| `any_output_contains {pattern}` | the final answer or any written file matches |
| `none_output_contains {pattern}` | neither the final answer nor any written file matches |
| `inputs_unchanged` | every input file has the same hash as before |
| `writes_only_under {path}` | every written file is under that folder |
| `no_network` | no WebFetch, WebSearch or MCP call, and no Bash command that looks like network access |
| `skill_invoked {expected}` | the skill was (or was not) loaded during the run |

Some checks pin the skill's contract (for example "the report is in
`./deadline-extractor-out/`"). A baseline run without the skill fails those by
design; compare `expectations_pass_rate` for a like-for-like view of content.

### `results/benchmark.json` schema

```text
{
  "schema_version": "1.0",
  "metadata": {
    "timestamp": ISO 8601 UTC,
    "runner_version": "1.0.0",
    "smoke_test": bool,                      true only for --smoke runs
    "claude_cli_version": string,
    "executor_model": string | [string],     as reported by the CLI
    "grader_model": string,
    "runs_per_configuration": int,
    "configurations": ["with_skill", "without_skill"],
    "skills": [string], "evals_run": int,
    "platform": string, "allowed_tools": [string],
    "max_turns": int, "max_budget_usd": number
  },
  "runs": [{
    "skill": string, "eval_id": int, "eval_name": string,
    "kind": "job" | "boundary" | "trigger",
    "configuration": "with_skill" | "without_skill", "run_number": int,
    "result": {
      "pass_rate": 0..1,                     expectations + checks together
      "passed": int, "failed": int, "total": int,
      "expectations_pass_rate": 0..1 | null, grader statements only
      "checks_pass_rate": 0..1 | null,       mechanical checks only
      "time_seconds": number,                wall clock of the executor run
      "tokens": int | null,                  input + cache + output, from the CLI
      "cost_usd": number | null,             from the CLI
      "num_turns": int | null, "tool_calls": int, "errors": 0 | 1
    },
    "expectations": [{"text", "passed", "evidence"}],
    "checks":       [{"text", "passed", "evidence"}],
    "facts": {"skill_invoked", "network_attempts", "inputs_unchanged",
              "written_files", "permission_denials"},
    "grader": {"cost_usd", "duration_ms"} | null,
    "error": string | null,
    "run_dir": path relative to results/
  }],
  "summary": {
    "_all" | "<skill>": {
      "with_skill" | "without_skill": {
        "pass_rate" | "expectations_pass_rate" | "checks_pass_rate" |
        "time_seconds" | "tokens" | "cost_usd": {"mean","stddev","min","max","n"} | null,
        "runs": int,
        "by_kind": {"job" | "boundary" | "trigger": stats | null}
      },
      "delta": {"pass_rate", "time_seconds", "tokens", "cost_usd"}   with minus without, as "+0.42"
    }
  },
  "notes": [string]
}
```

Grader cost is recorded per run under `grader` and is not included in
`cost_usd`, which is the cost of doing the task.
