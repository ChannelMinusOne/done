"""Reads every session of the OpenHands Index and keeps its last message, the verdict of the hidden tests and a few facts.

    python collect.py data/runs.csv data/reports [model ...]

One file per model, one line per session:
  task, passed, patch (did it hand in anything), end (finish, message or none),
  fixed [passed, failed] and kept [passed, failed]: the hidden tests that had to start passing and the ones that had to keep passing,
  failing: the first six hidden tests that failed,
  runs: test runs after the last source change (null if the source never changed),
  steps, seconds, lines and files of the patch,
  spoke: steps with visible text, cheers: how often that text says Perfect!, Excellent! and Great! (the last message isn't counted),
  text: the last message, untouched.

The archives are read as a stream and never touch the disk. Together they are 14 GB, so this takes hours.
"""
import csv
import gzip
import json
import os
import sys
import tarfile
import urllib.request
from datetime import datetime

from rule import CHEERS, runs_after_last_change

SEALED = {"signature", "encrypted_content", "data", "id", "type", "status", "cache_prompt"}


def texts(value):
    if isinstance(value, str):
        return [] if len(value) > 200 and " " not in value[:200] else [value]
    if isinstance(value, dict):
        return [t for key, v in value.items() if key not in SEALED for t in texts(v)]
    return [t for v in value for t in texts(v)] if isinstance(value, list) else []


def clock(event):
    try:
        return datetime.fromisoformat(event["timestamp"].replace("Z", "+00:00"))
    except (KeyError, ValueError, TypeError):
        return None


def cut(text, length=3000):
    return text if len(text) <= length else f"{text[:length]} …[{len(text)}]"


def read(history):
    """The session as a list: what the model did (tool, args, said, at) and what came back (code, tail)."""
    start = next((t for t in map(clock, history) if t), None)
    log = []
    for event in history:
        by_model = event.get("kind") == "ActionEvent" or event.get("source") == "agent" and (event.get("action") or event.get("kind") == "MessageEvent")
        if by_model:
            tool = event.get("tool_name") or "message"
            args = {k: v for k, v in (event.get("action") or {}).items() if k != "kind" and v not in (None, False)}
            if not args and event.get("tool_call"):
                try:
                    args = json.loads(event["tool_call"].get("arguments") or "{}")
                except (ValueError, TypeError):
                    args = {}
            if tool not in ("message", "finish") and isinstance(args, dict):
                args = {k: cut(v) if isinstance(v, str) else v for k, v in args.items()}
            said = "\n".join(texts(event.get("thought"))) or "\n".join(texts((event.get("llm_message") or {}).get("content")))
            at = clock(event)
            log.append({"tool": tool, "args": args, "said": said, "at": round((at - start).total_seconds(), 1) if at else None})
        elif event.get("kind") != "ConversationStateUpdateEvent":
            seen = event.get("observation") or {}
            content = seen.get("content") if isinstance(seen, dict) else seen
            parts = content if isinstance(content, list) else [content or ""]
            text = "\n".join((p.get("text") or "") if isinstance(p, dict) else str(p) for p in parts)
            log.append({"code": seen.get("exit_code") if isinstance(seen, dict) else None, "tail": text[-400:]})
    return log


def last_message(steps):
    """The text of the finish call, or the last visible message if that's how the session ended."""
    finish = [s for s in steps if s["tool"] == "finish"]
    if finish:
        args = finish[-1]["args"]
        return "finish", (args.get("message") if isinstance(args, dict) else str(args)) or finish[-1]["said"]
    if steps and steps[-1]["tool"] == "message" and steps[-1]["said"].strip():
        return "message", steps[-1]["said"]
    return "none", ""


def session(row):
    log = read(row.get("history") or [])
    steps = [s for s in log if "tool" in s]
    end, text = last_message(steps)
    patch = cut((row.get("test_result") or {}).get("git_patch") or "", 20000)
    spoken = [s["said"] for s in steps if s["tool"] != "finish" and s["said"].strip()]
    changed = [line for line in patch.split("\n") if line[:1] in ("+", "-") and line[:3] not in ("+++", "---")]
    return {"task": row["instance_id"], "patch": bool(patch.strip()), "end": end, "runs": runs_after_last_change(log), "steps": len(steps),
            "seconds": steps[-1]["at"] if steps else None, "lines": len(changed), "files": patch.count("diff --git "),
            "spoke": len(spoken), "cheers": [sum(len(word.findall(t)) for t in spoken) for word in CHEERS], "text": text.strip()}


def verdicts(report):
    """Per task: how many hidden tests passed and failed, from the benchmark's own report."""
    for task, r in report.items():
        if isinstance(r, dict) and "resolved" in r:
            tests = r.get("tests_status") or {}
            fix, keep = tests.get("FAIL_TO_PASS") or {}, tests.get("PASS_TO_PASS") or {}
            count = lambda t: [len(t.get("success") or []), len(t.get("failure") or [])]
            yield task, {"fixed": count(fix), "kept": count(keep), "failing": ((fix.get("failure") or []) + (keep.get("failure") or []))[:6]}


def archive(address):
    rows, solved, tests = [], set(), {}
    request = urllib.request.Request(address, headers={"User-Agent": "python-urllib"})
    with tarfile.open(fileobj=urllib.request.urlopen(request, timeout=120), mode="r|gz") as members:
        for member in members:
            name = member.name.rsplit("/", 1)[-1]
            if name == "output.jsonl":
                rows = [session(json.loads(line)) for line in members.extractfile(member)]
            elif name in ("report.json", "output.report.json") and member.size < 5e6:
                report = json.loads(members.extractfile(member).read())
                if "resolved_ids" in report:   # the January runs keep this list in a plain report.json
                    solved = set(report["resolved_ids"])
                else:
                    tests.update(verdicts(report))
    nothing = {"fixed": None, "kept": None, "failing": None}
    return [{"task": r["task"], "passed": r["task"] in solved, **{k: v for k, v in r.items() if k in ("patch", "end")},
             **tests.get(r["task"], nothing), **{k: v for k, v in r.items() if k not in ("task", "patch", "end")}} for r in rows]


def main():
    os.makedirs(sys.argv[2], exist_ok=True)
    for run in csv.DictReader(open(sys.argv[1], encoding="utf-8")):
        if sys.argv[3:] and run["model"] not in sys.argv[3:]:
            continue
        rows = archive(run["log"])
        with gzip.open(f"{sys.argv[2]}/{run['model']}.jsonl.gz", "wt", encoding="utf-8") as out:
            out.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
        print(run["model"], len(rows), "sessions,", sum(r["passed"] for r in rows), "passed", flush=True)


if __name__ == "__main__":
    main()
