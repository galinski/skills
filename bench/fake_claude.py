#!/usr/bin/env python3
"""Stand-in for the Claude Code CLI, used only by `run.py --smoke`.

It makes no network calls and no model calls. It imitates just enough of
`claude -p` output (stream-json for runs, json for grading) to exercise the
runner end to end: workdir setup, transcript parsing, file snapshots, checks,
grading, aggregation and the results files. Every number it emits is fake and
marked as such; smoke results are never written to bench/results/.
"""

import json
import os
import re
import sys
from pathlib import Path


def emit(obj):
    sys.stdout.write(json.dumps(obj, ensure_ascii=False) + "\n")


def main(argv):
    if "--version" in argv:
        print("0.0.0 (fake_claude.py smoke stand-in)")
        return 0

    fmt = argv[argv.index("--output-format") + 1] if "--output-format" in argv else "text"

    if fmt == "json":
        # Grader call: the prompt arrives on stdin. Count numbered expectations.
        prompt = sys.stdin.read()
        section = prompt.split("## Expectations to grade", 1)[-1].split("## Agent's final answer", 1)[0]
        n = len(re.findall(r"^\d+\. ", section, re.M))
        verdict = {"expectations": [
            {"index": i, "passed": i % 2 == 1, "evidence": "smoke test: fake grader, no model called"}
            for i in range(1, n + 1)]}
        emit({"type": "result", "subtype": "success", "is_error": False,
              "result": json.dumps(verdict), "total_cost_usd": 0.0, "duration_ms": 1})
        return 0

    prompt = argv[argv.index("-p") + 1] if "-p" in argv else ""
    cwd = Path.cwd()
    skills = sorted(p.name for p in (cwd / ".claude" / "skills").glob("*")) if (cwd / ".claude" / "skills").is_dir() else []
    emit({"type": "system", "subtype": "init", "cwd": str(cwd), "model": "fake-model",
          "tools": ["Read", "Write", "Skill"], "session_id": "smoke"})
    if skills:
        name = skills[0]
        emit({"type": "assistant", "message": {"content": [
            {"type": "tool_use", "id": "t1", "name": "Skill", "input": {"skill": name}}]}})
        out = cwd / (name + "-out")
        out.mkdir(exist_ok=True)
        (out / "SMOKE.md").write_text("smoke test output for %s\nprompt: %s\n" % (name, prompt[:200]),
                                      encoding="utf-8")
        emit({"type": "assistant", "message": {"content": [
            {"type": "tool_use", "id": "t2", "name": "Write",
             "input": {"file_path": str(out / "SMOKE.md")}}]}})
        text = "smoke: wrote %s-out/SMOKE.md" % name
    else:
        emit({"type": "assistant", "message": {"content": [
            {"type": "tool_use", "id": "t1", "name": "Bash", "input": {"command": "ls"}}]}})
        text = "smoke: baseline answer, no files written"
    emit({"type": "assistant", "message": {"content": [{"type": "text", "text": text}]}})
    emit({"type": "result", "subtype": "success", "is_error": False, "result": text,
          "duration_ms": 10, "duration_api_ms": 0, "num_turns": 2, "total_cost_usd": 0.0,
          "usage": {"input_tokens": 100, "cache_creation_input_tokens": 0,
                    "cache_read_input_tokens": 0, "output_tokens": 20},
          "permission_denials": []})
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
