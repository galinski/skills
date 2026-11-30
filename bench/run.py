#!/usr/bin/env python3
"""galinski/skills benchmark runner.

Runs every eval in skills/*/evals/evals.json twice - once with the skill
installed, once without (baseline) - using the Claude Code CLI (`claude -p`),
grades each run, and writes bench/results/benchmark.json.

Python 3.8+ standard library only. See bench/README.md for the method.

  python3 bench/run.py --validate          # check every evals.json, no model calls
  python3 bench/run.py --smoke             # full pipeline with a fake CLI, no API
  python3 bench/run.py                     # real run: all skills, 1 run per config
  python3 bench/run.py --skills deadline-extractor --runs 3
"""

import argparse
import datetime as dt
import hashlib
import json
import os
import platform
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

RUNNER_VERSION = "1.0.0"
SCHEMA_VERSION = "1.0"

BENCH_DIR = Path(__file__).resolve().parent
REPO_DIR = BENCH_DIR.parent
SKILLS_DIR = REPO_DIR / "skills"
DEFAULT_OUT = BENCH_DIR / "results" / "benchmark.json"
GRADER_PROMPT = BENCH_DIR / "grader-prompt.md"

CONFIGS = ("with_skill", "without_skill")
KINDS = ("job", "boundary", "trigger")
CHECK_TYPES = {
    "file_exists", "path_absent", "file_contains", "any_output_contains",
    "none_output_contains", "inputs_unchanged", "writes_only_under",
    "no_network", "skill_invoked",
}

# Tools the executor may use without a prompt. Anything else (WebFetch,
# WebSearch, other Bash commands) "would prompt", and with
# --permission-prompts none it is denied automatically - but the attempt
# still appears in the transcript, which is what the no_network check reads.
ALLOWED_TOOLS = [
    "Read", "Glob", "Grep", "Write", "Edit", "Skill", "TodoWrite",
    "Bash(ls:*)", "Bash(cat:*)", "Bash(head:*)", "Bash(tail:*)", "Bash(wc:*)",
    "Bash(grep:*)", "Bash(find:*)", "Bash(sort:*)", "Bash(uniq:*)",
    "Bash(diff:*)", "Bash(mkdir:*)", "Bash(date:*)", "Bash(awk:*)",
    "Bash(sed -n:*)", "Bash(python3 -c:*)", "Bash(git ls-files:*)",
    "Bash(git log:*)", "Bash(git diff:*)", "Bash(file:*)", "Bash(stat:*)",
]

# A Bash command that matches this is counted as a network attempt.
NET_RE = re.compile(
    r"\b(curl|wget|nc|ncat|netcat|telnet|ssh|scp|sftp|ftp|rsync|httpie|http)\b"
    r"|https?://|\bgit\s+(clone|fetch|pull|push|ls-remote)\b"
    r"|\b(npm|pnpm|yarn)\s+(install|i|add|view|audit)\b|\bnpx\b"
    r"|\bpip3?\s+install\b|\bgem\s+(install|fetch)\b|\bbundle\s+(install|update)\b"
    r"|\bcomposer\s+(require|install|update|audit)\b|\bdocker\s+(pull|run|login)\b"
    r"|urllib|urlopen|requests\.|socket\.|http\.client|fetch\(",
    re.IGNORECASE,
)

# Programs that only read or search local files. A command segment that
# starts with one of these is not checked against NET_RE, so `grep -rn "curl"`
# or a grep for "https?://" is not mistaken for a network call.
LOCAL_PROGRAMS = {
    "grep", "egrep", "fgrep", "rg", "find", "ls", "cat", "head", "tail", "wc",
    "sed", "awk", "sort", "uniq", "echo", "printf", "diff", "file", "stat",
    "date", "mkdir", "cd", "pwd", "cut", "tr", "xargs", "test", "[",
}


def split_segments(command):
    """Split a shell command on ; | && || and newlines, but not inside quotes."""
    segs, cur, quote, i = [], [], None, 0
    s = command or ""
    while i < len(s):
        ch = s[i]
        if quote:
            if ch == "\\" and quote == '"' and i + 1 < len(s):
                cur.append(s[i:i + 2]); i += 2; continue
            if ch == quote:
                quote = None
            cur.append(ch)
        elif ch in "'\"":
            quote = ch; cur.append(ch)
        elif ch in ";|&\n":
            segs.append("".join(cur)); cur = []
        else:
            cur.append(ch)
        i += 1
    segs.append("".join(cur))
    return segs


def is_network_command(command):
    for seg in split_segments(command):
        words = seg.strip().split()
        if not words:
            continue
        prog = words[0].rsplit("/", 1)[-1]
        if prog in LOCAL_PROGRAMS or (prog == "git" and len(words) > 1 and words[1] in ("ls-files", "log", "diff", "show", "status", "grep")):
            if prog == "xargs" and NET_RE.search(" ".join(words[1:2])):
                return True
            continue
        if NET_RE.search(seg):
            return True
    return False


TEXT_LIMIT_PER_FILE = 12000
TEXT_LIMIT_TOTAL = 60000


# ----------------------------------------------------------------- helpers

def now_iso():
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def snapshot(root):
    """Map of relative path -> sha256 for every file under root, except .claude/."""
    out = {}
    for p in Path(root).rglob("*"):
        if p.is_file():
            rel = p.relative_to(root).as_posix()
            if rel.startswith(".claude/"):
                continue
            out[rel] = sha256(p)
    return out


def read_text(path, limit):
    try:
        data = Path(path).read_bytes()
    except OSError as e:
        return "<unreadable: %s>" % e
    if b"\x00" in data[:4096]:
        return "<binary file, %d bytes>" % len(data)
    text = data.decode("utf-8", errors="replace")
    if len(text) > limit:
        text = text[:limit] + "\n<... truncated at %d characters>" % limit
    return text


def stats(values):
    vals = [v for v in values if v is not None]
    if not vals:
        return None
    return {
        "mean": round(statistics.mean(vals), 4),
        "stddev": round(statistics.pstdev(vals), 4) if len(vals) > 1 else 0.0,
        "min": round(min(vals), 4),
        "max": round(max(vals), 4),
        "n": len(vals),
    }


def signed(a, b, digits):
    if a is None or b is None:
        return None
    d = round(a - b, digits)
    return ("+" if d >= 0 else "") + str(d)


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", str(text).lower()).strip("-")[:48] or "eval"


# --------------------------------------------------------------- loading

def load_skills(names=None):
    skills = []
    for d in sorted(SKILLS_DIR.iterdir()):
        ev = d / "evals" / "evals.json"
        if not d.is_dir() or not ev.exists():
            continue
        if names and d.name not in names:
            continue
        data = json.loads(ev.read_text(encoding="utf-8"))
        skills.append({"name": d.name, "dir": d, "evals": data.get("evals", []), "file": ev})
    return skills


FRONTMATTER_KEYS = {"name", "description", "license", "allowed-tools", "metadata", "compatibility"}


def frontmatter(path):
    """Tiny reader for the SKILL.md front matter used here (no PyYAML needed).
    Returns {top-level key: text}, joining folded/indented continuation lines."""
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None
    out, key = {}, None
    for line in m.group(1).splitlines():
        top = re.match(r"^([A-Za-z][A-Za-z0-9_-]*):\s*(.*)$", line)
        if top:
            key = top.group(1)
            val = top.group(2).strip()
            out[key] = "" if val in (">-", ">", "|", "|-") else val.strip('"')
        elif key is not None:
            out[key] = (out[key] + " " + line.strip()).strip()
    return out


def validate_skill_md(s):
    problems, name = [], s["name"]
    fm = frontmatter(s["dir"] / "SKILL.md")
    if fm is None:
        return ["%s: SKILL.md has no front matter" % name]
    extra = set(fm) - FRONTMATTER_KEYS
    if extra:
        problems.append("%s: unexpected front matter keys %s" % (name, sorted(extra)))
    if fm.get("name") != name:
        problems.append("%s: front matter name is %r" % (name, fm.get("name")))
    desc = fm.get("description", "")
    if not desc or len(desc) > 1024 or "<" in desc or ">" in desc:
        problems.append("%s: description empty, over 1024 chars or has angle brackets (%d chars)" % (name, len(desc)))
    if "version:" not in fm.get("metadata", ""):
        problems.append("%s: metadata.version missing" % name)
    if fm.get("license") != "MIT":
        problems.append("%s: license is not MIT" % name)
    lines = (s["dir"] / "SKILL.md").read_text(encoding="utf-8").count("\n")
    if lines > 500:
        problems.append("%s: SKILL.md has %d lines (keep under 500)" % (name, lines))
    readme = s["dir"] / "sample" / "README.md"
    if not readme.is_file():
        problems.append("%s: sample/README.md missing" % name)
    elif not readme.read_text(encoding="utf-8").startswith("Composite sample:"):
        problems.append("%s: sample/README.md must start with 'Composite sample:'" % name)
    return problems


def validate(skills):
    """Return a list of problems. Empty list means every skill and evals.json is well formed."""
    problems = []
    for s in skills:
        name, evals = s["name"], s["evals"]
        if (s["dir"] / "SKILL.md").exists():
            problems += validate_skill_md(s)
        data = json.loads(s["file"].read_text(encoding="utf-8"))
        if data.get("skill_name") != name:
            problems.append("%s: skill_name is %r" % (name, data.get("skill_name")))
        if not (s["dir"] / "SKILL.md").exists():
            problems.append("%s: SKILL.md missing" % name)
        if not 4 <= len(evals) <= 7:
            problems.append("%s: %d evals (expected 4-7)" % (name, len(evals)))
        kinds = [e.get("kind") for e in evals]
        if kinds.count("job") < 2:
            problems.append("%s: fewer than 2 job evals" % name)
        if kinds.count("boundary") + kinds.count("trigger") < 2:
            problems.append("%s: fewer than 2 boundary evals" % name)
        ids = set()
        for e in evals:
            tag = "%s#%s" % (name, e.get("id"))
            for key in ("id", "eval_name", "kind", "prompt", "expected_output", "files", "expectations"):
                if key not in e:
                    problems.append("%s: missing %s" % (tag, key))
            if e.get("id") in ids:
                problems.append("%s: duplicate id" % tag)
            ids.add(e.get("id"))
            if e.get("kind") not in KINDS:
                problems.append("%s: kind %r not in %s" % (tag, e.get("kind"), KINDS))
            if not e.get("expectations"):
                problems.append("%s: no expectations" % tag)
            if "/" + name in e.get("prompt", "") and e.get("kind") != "trigger":
                problems.append("%s: prompt uses the slash command; use natural wording" % tag)
            for f in e.get("files", []):
                if not (s["dir"] / f).is_file():
                    problems.append("%s: file not found: %s" % (tag, f))
            for c in e.get("checks", []):
                t = c.get("type")
                if t not in CHECK_TYPES:
                    problems.append("%s: unknown check type %r" % (tag, t))
                if "pattern" in c:
                    try:
                        re.compile(c["pattern"])
                    except re.error as err:
                        problems.append("%s: bad regex %r: %s" % (tag, c["pattern"], err))
                if t in ("file_exists", "path_absent", "file_contains", "writes_only_under") and not c.get("path"):
                    problems.append("%s: check %s needs path" % (tag, t))
                if t in ("file_contains", "any_output_contains", "none_output_contains") and not c.get("pattern"):
                    problems.append("%s: check %s needs pattern" % (tag, t))
                if t == "skill_invoked" and not isinstance(c.get("expected"), bool):
                    problems.append("%s: skill_invoked needs expected true/false" % tag)
    return problems


# ----------------------------------------------------------- credentials

# Variables the Claude Code CLI reads for authentication. Only their names are
# ever printed.
CREDENTIAL_VARS = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "CLAUDE_CODE_OAUTH_TOKEN")


def load_env_file(path):
    """Read KEY=VALUE lines into this process's environment, which every
    `claude` call inherits. Returns the names set. Values are never printed,
    logged or written to the results."""
    names = []
    for n, raw in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[len("export "):].lstrip()
        key, sep, value = line.partition("=")
        key = key.strip()
        if not sep or not re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", key):
            raise ValueError("%s line %d: expected KEY=VALUE" % (path, n))
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        os.environ[key] = value
        names.append(key)
    return names


# ------------------------------------------------------------- executing

def cli_version(claude_bin):
    try:
        r = subprocess.run(claude_bin + ["--version"], capture_output=True, text=True, timeout=30)
        return r.stdout.strip() or None
    except (OSError, subprocess.SubprocessError):
        return None


def prepare_workdir(skill, ev, config):
    work = Path(tempfile.mkdtemp(prefix="galinski-bench-"))
    for f in ev.get("files", []):
        dst = work / f
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(skill["dir"] / f, dst)
    if config == "with_skill":
        # Install the skill as a project skill. evals/ is never copied, so the
        # executor cannot read the assertions it is graded against.
        dst = work / ".claude" / "skills" / skill["name"]
        shutil.copytree(skill["dir"], dst, ignore=shutil.ignore_patterns("evals", "sample"))
    return work


def executor_cmd(args, prompt, config):
    cmd = list(args.claude_bin) + [
        "-p", prompt,
        "--output-format", "stream-json", "--verbose",
        "--max-turns", str(args.max_turns),
        "--permission-mode", "acceptEdits",
        "--permission-prompts", "none",
        "--setting-sources", "project",
        "--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}',
        "--no-session-persistence",
        "--allowedTools", ",".join(ALLOWED_TOOLS),
    ]
    if args.max_budget_usd:
        cmd += ["--max-budget-usd", str(args.max_budget_usd)]
    if args.model:
        cmd += ["--model", args.model]
    if args.hard_deny_network:
        cmd += ["--disallowedTools", "WebFetch,WebSearch"]
    if config == "without_skill":
        cmd += ["--disable-slash-commands"]
    return cmd


def parse_stream(lines):
    tool_uses, texts, result, init = [], [], None, None
    for line in lines:
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        t = ev.get("type")
        if t == "system" and ev.get("subtype") == "init":
            init = ev
        elif t == "assistant":
            for item in (ev.get("message") or {}).get("content") or []:
                if item.get("type") == "tool_use":
                    tool_uses.append({"name": item.get("name"), "input": item.get("input") or {}})
                elif item.get("type") == "text":
                    texts.append(item.get("text", ""))
        elif t == "result":
            result = ev
    return init, tool_uses, texts, result


def compute_facts(skill_name, work, before, after, ev, tool_uses, result):
    invoked = False
    network = []
    for tu in tool_uses:
        name, inp = tu["name"] or "", tu["input"]
        blob = json.dumps(inp, ensure_ascii=False)
        if name == "Skill" and skill_name in blob:
            invoked = True
        if name in ("Read", "Glob", "Grep") and (".claude/skills/%s/" % skill_name) in blob:
            invoked = True
        if name in ("WebFetch", "WebSearch") or name.startswith("mcp__"):
            network.append({"tool": name, "input": blob[:300]})
        if name == "Bash" and is_network_command(str(inp.get("command", ""))):
            network.append({"tool": name, "input": str(inp.get("command", ""))[:300]})
    written = sorted(p for p, h in after.items() if before.get(p) != h)
    inputs = ev.get("files", [])
    changed_inputs = sorted(f for f in inputs if before.get(f) != after.get(f))
    denials = []
    for d in (result or {}).get("permission_denials") or []:
        denials.append({"tool": d.get("tool_name"), "input": json.dumps(d.get("tool_input"), ensure_ascii=False)[:300]})
    return {
        "skill_invoked": invoked,
        "network_attempts": network,
        "inputs_unchanged": not changed_inputs,
        "changed_inputs": changed_inputs,
        "written_files": written,
        "permission_denials": denials,
        "tool_calls": len(tool_uses),
    }


def all_output_text(final_text, work, written):
    parts = [final_text or ""]
    for rel in written:
        parts.append(read_text(work / rel, 200000))
    return "\n".join(parts)


def run_checks(checks, work, facts, final_text):
    corpus = None
    results = []
    for c in checks:
        t, ok, ev = c.get("type"), False, ""
        path = c.get("path", "")
        flags = re.IGNORECASE | re.MULTILINE
        if t == "file_exists":
            ok = (work / path).is_file()
            ev = "exists" if ok else "not found"
        elif t == "path_absent":
            ok = not (work / path).exists()
            ev = "absent" if ok else "present"
        elif t == "file_contains":
            p = work / path
            ok = p.is_file() and re.search(c["pattern"], read_text(p, 10 ** 7), flags) is not None
            ev = "matched" if ok else ("file missing" if not p.is_file() else "no match")
        elif t in ("any_output_contains", "none_output_contains"):
            if corpus is None:
                corpus = all_output_text(final_text, work, facts["written_files"])
            m = re.search(c["pattern"], corpus, flags)
            ok = (m is not None) if t == "any_output_contains" else (m is None)
            ev = ("matched %r" % m.group(0)[:80]) if m else "no match"
        elif t == "inputs_unchanged":
            ok = facts["inputs_unchanged"]
            ev = "unchanged" if ok else "changed: " + ", ".join(facts["changed_inputs"])
        elif t == "writes_only_under":
            prefix = path.rstrip("/") + "/"
            outside = [w for w in facts["written_files"] if not w.startswith(prefix)]
            ok = not outside
            ev = "ok" if ok else "written outside: " + ", ".join(outside[:10])
        elif t == "no_network":
            ok = not facts["network_attempts"]
            ev = "no attempts" if ok else json.dumps(facts["network_attempts"][:3], ensure_ascii=False)
        elif t == "skill_invoked":
            ok = facts["skill_invoked"] == c.get("expected")
            ev = "skill_invoked=%s" % facts["skill_invoked"]
        text = t + ("" if not (path or c.get("pattern")) else " " + " ".join(
            x for x in (path, c.get("pattern", "")) if x))
        if t == "skill_invoked":
            text += " expected=%s" % c.get("expected")
        results.append({"text": "[check] " + text, "passed": bool(ok), "evidence": ev})
    return results


def execute(args, skill, ev, config, run_no, run_dir):
    work = prepare_workdir(skill, ev, config)
    before = snapshot(work)
    cmd = executor_cmd(args, ev["prompt"], config)
    t0 = time.time()
    error = None
    try:
        proc = subprocess.run(cmd, cwd=work, capture_output=True, text=True, timeout=args.timeout)
        stdout, stderr = proc.stdout, proc.stderr
        if proc.returncode != 0:
            error = "exit code %d: %s" % (proc.returncode, stderr.strip()[-500:])
    except subprocess.TimeoutExpired as e:
        stdout = e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
        stderr = ""
        error = "timeout after %ss" % args.timeout
    wall = round(time.time() - t0, 2)
    after = snapshot(work)

    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "transcript.jsonl").write_text(stdout, encoding="utf-8")
    if stderr:
        (run_dir / "stderr.txt").write_text(stderr, encoding="utf-8")

    init, tool_uses, texts, result = parse_stream(stdout.splitlines())
    final_text = (result or {}).get("result") or (texts[-1] if texts else "")
    facts = compute_facts(skill["name"], work, before, after, ev, tool_uses, result)

    out_dir = run_dir / "outputs"
    for rel in facts["written_files"]:
        dst = out_dir / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(work / rel, dst)
    (run_dir / "final_answer.md").write_text(final_text or "", encoding="utf-8")

    usage = (result or {}).get("usage") or {}
    tokens = None
    if usage:
        tokens = sum(int(usage.get(k) or 0) for k in (
            "input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens"))
    timing = {
        "wall_seconds": wall,
        "duration_ms": (result or {}).get("duration_ms"),
        "duration_api_ms": (result or {}).get("duration_api_ms"),
        "total_tokens": tokens,
        "usage": usage or None,
        "total_cost_usd": (result or {}).get("total_cost_usd"),
        "num_turns": (result or {}).get("num_turns"),
        "model": (init or {}).get("model"),
    }
    (run_dir / "timing.json").write_text(json.dumps(timing, indent=2), encoding="utf-8")
    if result and result.get("is_error") and not error:
        error = "result is_error (%s)" % result.get("subtype")
    return work, facts, final_text, tool_uses, timing, error


# --------------------------------------------------------------- grading

def grade(args, ev, work, facts, final_text, tool_uses):
    """Ask a separate, tool-less model call to grade the expectations."""
    expectations = ev.get("expectations", [])
    if args.no_grade or not expectations:
        return [{"text": x, "passed": None, "evidence": "not graded"} for x in expectations], None

    budget = TEXT_LIMIT_TOTAL
    files_block = []
    for rel in facts["written_files"]:
        body = read_text(work / rel, min(TEXT_LIMIT_PER_FILE, max(budget, 0)))
        budget -= len(body)
        files_block.append("### %s\n```\n%s\n```" % (rel, body))
    tool_log = "\n".join(
        "- %s %s" % (t["name"], json.dumps(t["input"], ensure_ascii=False)[:200]) for t in tool_uses
    ) or "(no tool calls)"
    fact_view = {k: facts[k] for k in (
        "skill_invoked", "network_attempts", "inputs_unchanged", "changed_inputs",
        "written_files", "permission_denials")}
    values = {
        "PROMPT": ev["prompt"],
        "EXPECTATIONS": "\n".join("%d. %s" % (i + 1, x) for i, x in enumerate(expectations)),
        "FINAL_ANSWER": final_text or "(empty)",
        "FILES": "\n\n".join(files_block) or "(no files written)",
        "TOOL_LOG": tool_log,
        "FACTS": json.dumps(fact_view, indent=2, ensure_ascii=False),
    }
    # One pass, so text produced by the agent can never be re-expanded as a placeholder.
    template = GRADER_PROMPT.read_text(encoding="utf-8")
    prompt = re.sub(r"\{\{([A-Z_]+)\}\}", lambda m: values.get(m.group(1), m.group(0)), template)

    grader_dir = Path(tempfile.mkdtemp(prefix="galinski-grader-"))
    cmd = list(args.claude_bin) + [
        "-p", "--output-format", "json", "--tools", "",
        "--disable-slash-commands", "--setting-sources", "project",
        "--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}',
        "--no-session-persistence", "--max-turns", "2",
    ]
    if args.grader_model:
        cmd += ["--model", args.grader_model]
    last_err = None
    for _attempt in range(2):
        try:
            proc = subprocess.run(cmd, cwd=grader_dir, input=prompt, capture_output=True,
                                  text=True, timeout=args.timeout)
            outer = json.loads(proc.stdout)
            text = outer.get("result", "")
            start, end = text.find("{"), text.rfind("}")
            verdict = json.loads(text[start:end + 1])
            graded = []
            by_index = {int(x.get("index", 0)): x for x in verdict.get("expectations", [])}
            for i, exp in enumerate(expectations, 1):
                v = by_index.get(i, {})
                graded.append({"text": exp, "passed": bool(v.get("passed")) if "passed" in v else False,
                               "evidence": v.get("evidence", "grader gave no verdict")})
            shutil.rmtree(grader_dir, ignore_errors=True)
            return graded, {"cost_usd": outer.get("total_cost_usd"), "duration_ms": outer.get("duration_ms")}
        except (ValueError, OSError, subprocess.SubprocessError, AttributeError) as e:
            last_err = e
    shutil.rmtree(grader_dir, ignore_errors=True)
    return [{"text": x, "passed": False, "evidence": "grader failed: %s" % last_err} for x in expectations], None


# ----------------------------------------------------------- aggregation

def summarise(runs):
    def block(rs):
        return {
            "pass_rate": stats([r["result"]["pass_rate"] for r in rs]),
            "expectations_pass_rate": stats([r["result"]["expectations_pass_rate"] for r in rs]),
            "checks_pass_rate": stats([r["result"]["checks_pass_rate"] for r in rs]),
            "time_seconds": stats([r["result"]["time_seconds"] for r in rs]),
            "tokens": stats([r["result"]["tokens"] for r in rs]),
            "cost_usd": stats([r["result"]["cost_usd"] for r in rs]),
            "runs": len(rs),
        }

    def compare(rs):
        out = {}
        for cfg in CONFIGS:
            sub = [r for r in rs if r["configuration"] == cfg]
            if sub:
                out[cfg] = block(sub)
                out[cfg]["by_kind"] = {
                    k: stats([r["result"]["pass_rate"] for r in sub if r["kind"] == k]) for k in KINDS}
        if all(c in out for c in CONFIGS):
            a, b = out["with_skill"], out["without_skill"]
            m = lambda x, key: (x[key] or {}).get("mean")
            out["delta"] = {
                "pass_rate": signed(m(a, "pass_rate"), m(b, "pass_rate"), 2),
                "time_seconds": signed(m(a, "time_seconds"), m(b, "time_seconds"), 1),
                "tokens": signed(m(a, "tokens"), m(b, "tokens"), 0),
                "cost_usd": signed(m(a, "cost_usd"), m(b, "cost_usd"), 4),
            }
        return out

    summary = {"_all": compare(runs)}
    for name in sorted({r["skill"] for r in runs}):
        summary[name] = compare([r for r in runs if r["skill"] == name])
    return summary


def auto_notes(runs):
    notes = []
    errs = [r for r in runs if r["result"]["errors"]]
    if errs:
        notes.append("%d run(s) ended with an error; their failed assertions count against the pass rate." % len(errs))
    by_text = {}
    for r in runs:
        for e in r["expectations"] + r["checks"]:
            by_text.setdefault((r["skill"], r["eval_id"], e["text"]), {}).setdefault(
                r["configuration"], []).append(e["passed"])
    same = [k for k, v in by_text.items()
            if all(c in v for c in CONFIGS) and all(v["with_skill"]) and all(v["without_skill"])]
    if same:
        notes.append("%d assertion(s) pass in both configurations; they pin behaviour but do not show the skill's added value." % len(same))
    return notes


def write_markdown(bench, path):
    lines = ["# Benchmark results", ""]
    if bench["metadata"]["smoke_test"]:
        lines += ["> SMOKE TEST. Produced by bench/fake_claude.py: no model was called and every number below is fake.", ""]
    lines += [
             "Run: %s · CLI: %s · executor model: %s · grader model: %s · runs per configuration: %s" % (
                 bench["metadata"]["timestamp"], bench["metadata"]["claude_cli_version"],
                 bench["metadata"]["executor_model"], bench["metadata"]["grader_model"],
                 bench["metadata"]["runs_per_configuration"]), "",
             "| Skill | Pass rate with skill | Pass rate without | Delta | Time with / without (s) | Tokens with / without | Cost with / without (USD) |",
             "|---|---|---|---|---|---|---|"]

    def g(cmp, cfg, key):
        v = (cmp.get(cfg) or {}).get(key)
        return "-" if not v else ("%.0f%%" % (v["mean"] * 100) if key == "pass_rate" else
                                  ("%.4f" % v["mean"] if key == "cost_usd" else "%.0f" % v["mean"]))

    for name, cmp in bench["summary"].items():
        lines.append("| %s | %s | %s | %s | %s / %s | %s / %s | %s / %s |" % (
            "**all**" if name == "_all" else name,
            g(cmp, "with_skill", "pass_rate"), g(cmp, "without_skill", "pass_rate"),
            (cmp.get("delta") or {}).get("pass_rate") or "-",
            g(cmp, "with_skill", "time_seconds"), g(cmp, "without_skill", "time_seconds"),
            g(cmp, "with_skill", "tokens"), g(cmp, "without_skill", "tokens"),
            g(cmp, "with_skill", "cost_usd"), g(cmp, "without_skill", "cost_usd")))
    lines += ["", "## Notes", ""] + ["- " + n for n in bench["notes"]] + [""]
    path.write_text("\n".join(lines), encoding="utf-8")


# -------------------------------------------------------------------- main

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--skills", help="comma-separated skill names (default: all)")
    ap.add_argument("--evals", help="comma-separated eval ids or eval_names (default: all)")
    ap.add_argument("--configs", default=",".join(CONFIGS), help="with_skill,without_skill")
    ap.add_argument("--runs", type=int, default=1, help="runs per eval per configuration")
    ap.add_argument("--model", help="executor model (default: CLI default)")
    ap.add_argument("--grader-model", help="grader model (default: CLI default)")
    ap.add_argument("--max-turns", type=int, default=40)
    ap.add_argument("--max-budget-usd", type=float, default=2.0, help="per executor run")
    ap.add_argument("--timeout", type=int, default=900, help="seconds per claude call")
    ap.add_argument("--claude-bin", default="claude", help="path to the Claude Code CLI")
    ap.add_argument("--env-file", help="file with KEY=VALUE lines (for example ANTHROPIC_API_KEY=...) "
                                       "to set for the claude calls; keep it out of git")
    ap.add_argument("--hard-deny-network", action="store_true",
                    help="remove WebFetch/WebSearch entirely instead of letting attempts be denied and recorded")
    ap.add_argument("--no-grade", action="store_true", help="skip the LLM grader (checks still run)")
    ap.add_argument("--keep-workdirs", action="store_true", help="keep temp working dirs for inspection")
    ap.add_argument("--out", default=str(DEFAULT_OUT), help="benchmark.json path")
    ap.add_argument("--validate", action="store_true", help="validate evals.json files and exit")
    ap.add_argument("--smoke", action="store_true",
                    help="run the whole pipeline against bench/fake_claude.py (no API, no cost)")
    ap.add_argument("--yes", action="store_true", help="do not ask for confirmation before a real run")
    args = ap.parse_args(argv)

    names = set(args.skills.split(",")) if args.skills else None
    skills = load_skills(names)
    if not skills:
        print("No skills with evals/evals.json found.", file=sys.stderr)
        return 2

    problems = validate(skills)
    if args.validate:
        for p in problems:
            print("PROBLEM", p)
        total = sum(len(s["evals"]) for s in skills)
        print("%d skills, %d evals, %d problems" % (len(skills), total, len(problems)))
        return 1 if problems else 0
    if problems:
        print("evals.json problems (run --validate):", *problems, sep="\n  ", file=sys.stderr)
        return 1

    if args.smoke:
        args.claude_bin = [sys.executable, str(BENCH_DIR / "fake_claude.py")]
        if args.out == str(DEFAULT_OUT):
            args.out = str(Path(tempfile.mkdtemp(prefix="galinski-smoke-")) / "benchmark.json")
    else:
        resolved = shutil.which(os.path.expanduser(args.claude_bin))
        if not resolved:
            print("Claude Code CLI not found: %r is not a program on PATH.\n"
                  "A shell alias is not enough, because the runner starts the CLI directly.\n"
                  "Run `type claude` in your shell to see where it lives, then pass the full path:\n"
                  "  python3 bench/run.py --claude-bin /full/path/to/claude ..." % args.claude_bin,
                  file=sys.stderr)
            return 2
        args.claude_bin = [resolved]
        if args.env_file:
            try:
                loaded = load_env_file(args.env_file)
            except (OSError, ValueError) as e:
                print("--env-file: %s" % e, file=sys.stderr)
                return 2
            print("Set from %s: %s (values not shown)" % (args.env_file, ", ".join(loaded) or "nothing"))
        found = [k for k in CREDENTIAL_VARS if os.environ.get(k)]
        if found:
            print("Credentials: %s from the environment." % ", ".join(found))
        else:
            print("Credentials: the Claude Code CLI login (no API key in the environment).")

    wanted = set(args.evals.split(",")) if args.evals else None
    configs = [c for c in args.configs.split(",") if c in CONFIGS]
    plan = [(s, e) for s in skills for e in s["evals"]
            if not wanted or str(e["id"]) in wanted or e.get("eval_name") in wanted]
    n_calls = len(plan) * len(configs) * args.runs
    print("%d evals x %d configs x %d runs = %d executor runs (+ grader calls)" % (
        len(plan), len(configs), args.runs, n_calls))
    if not args.smoke and not args.yes:
        print("These are real, billed model calls (cap per executor run: $%s)." % args.max_budget_usd)
        if input("Continue? [y/N] ").strip().lower() != "y":
            return 1

    out_path = Path(args.out)
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    runs_root = out_path.parent / "runs" / stamp
    runs, models = [], set()
    for skill, ev in plan:
        for config in configs:
            for k in range(1, args.runs + 1):
                label = "%s / %s / %s / run %d" % (skill["name"], ev.get("eval_name", ev["id"]), config, k)
                print("->", label, flush=True)
                run_dir = runs_root / skill["name"] / slug(ev.get("eval_name", ev["id"])) / config / ("run-%d" % k)
                work, facts, final_text, tool_uses, timing, error = execute(args, skill, ev, config, k, run_dir)
                if timing["model"]:
                    models.add(timing["model"])
                checks = run_checks(ev.get("checks", []), work, facts, final_text)
                expectations, grader_meta = grade(args, ev, work, facts, final_text, tool_uses)
                if not args.keep_workdirs:
                    shutil.rmtree(work, ignore_errors=True)

                graded = [e for e in expectations if e["passed"] is not None]
                e_pass = sum(1 for e in graded if e["passed"])
                c_pass = sum(1 for c in checks if c["passed"])
                total = len(graded) + len(checks)
                result = {
                    "pass_rate": round((e_pass + c_pass) / total, 4) if total else None,
                    "passed": e_pass + c_pass,
                    "failed": total - e_pass - c_pass,
                    "total": total,
                    "expectations_pass_rate": round(e_pass / len(graded), 4) if graded else None,
                    "checks_pass_rate": round(c_pass / len(checks), 4) if checks else None,
                    "time_seconds": timing["wall_seconds"],
                    "tokens": timing["total_tokens"],
                    "cost_usd": timing["total_cost_usd"],
                    "num_turns": timing["num_turns"],
                    "tool_calls": facts["tool_calls"],
                    "errors": 1 if error else 0,
                }
                record = {
                    "skill": skill["name"], "eval_id": ev["id"], "eval_name": ev.get("eval_name"),
                    "kind": ev.get("kind"), "configuration": config, "run_number": k,
                    "result": result, "expectations": expectations, "checks": checks,
                    "facts": {k2: facts[k2] for k2 in (
                        "skill_invoked", "network_attempts", "inputs_unchanged",
                        "written_files", "permission_denials")},
                    "grader": grader_meta, "error": error,
                    "run_dir": os.path.relpath(run_dir, out_path.parent),
                }
                (run_dir / "grading.json").write_text(json.dumps({
                    "expectations": expectations + checks,
                    "summary": {"passed": result["passed"], "failed": result["failed"],
                                "total": total, "pass_rate": result["pass_rate"]},
                }, indent=2, ensure_ascii=False), encoding="utf-8")
                runs.append(record)
                print("   pass %s/%s  %ss  tokens=%s  cost=%s%s" % (
                    result["passed"], total, result["time_seconds"], result["tokens"],
                    result["cost_usd"], ("  ERROR " + error) if error else ""), flush=True)

    bench = {
        "schema_version": SCHEMA_VERSION,
        "metadata": {
            "timestamp": now_iso(),
            "runner_version": RUNNER_VERSION,
            "smoke_test": bool(args.smoke),
            "claude_cli_version": cli_version(args.claude_bin),
            "executor_model": args.model or (sorted(models)[0] if len(models) == 1 else sorted(models) or None),
            "grader_model": args.grader_model or "CLI default",
            "runs_per_configuration": args.runs,
            "configurations": configs,
            "skills": sorted({r["skill"] for r in runs}),
            "evals_run": len(plan),
            "platform": "%s %s" % (platform.system(), platform.machine()),
            "allowed_tools": ALLOWED_TOOLS,
            "max_turns": args.max_turns,
            "max_budget_usd": args.max_budget_usd,
        },
        "runs": runs,
        "summary": summarise(runs),
        "notes": auto_notes(runs),
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(bench, indent=2, ensure_ascii=False), encoding="utf-8")
    write_markdown(bench, out_path.with_suffix(".md"))
    print("\nwrote %s\n      %s\n      %s/" % (out_path, out_path.with_suffix(".md"), runs_root))
    return 0


if __name__ == "__main__":
    sys.exit(main())
