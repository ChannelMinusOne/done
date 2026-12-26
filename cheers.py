"""What do models shout while they work? Counts "Perfect!", "Great!", "Good!", "Excellent!" and "Interesting!",
in the text you can see and in the thinking you can't, for every session of the public logs.

    python cheers.py data/runs.csv data/cheers.csv [model ...]

Only the exact word with the exclamation mark counts. The final report doesn't. Every text is cut at 3,000 characters.
Some companies log a summary of the thinking or nothing at all, so compare thinking only where "thinking_words" is similar.
"""
import csv
import json
import re
import sys
import tarfile
import urllib.request

from collect import cut, texts

WORDS = ("Perfect", "Great", "Good", "Excellent", "Interesting")
FOUND = {w: re.compile(rf"(?<![\w-]){w}!") for w in WORDS}


def once(text):
    """Some logs contain the thinking twice, one copy after the other."""
    half = len(text) // 2
    return text[:half] if len(text) > 20 and text[:half] == text[half + 1:] else text


def thinking(event):
    return "\n".join(t for k, v in event.items() if re.search(r"reason|think", k) for t in texts(v))


def steps(history):
    """(visible text, thinking) of every step except the final report."""
    for event in history:
        if event.get("kind") == "ActionEvent" or event.get("source") == "agent" and (event.get("action") or event.get("kind") == "MessageEvent"):
            if event.get("tool_name") != "finish":
                message = event.get("llm_message") or {}
                said = "\n".join(texts(event.get("thought"))) or "\n".join(texts(message.get("content")))
                yield cut(said), cut((thinking(event) or thinking(message)).strip())


def count(sessions):
    """sessions: one list of (visible text, thinking) per bug."""
    row = {"sessions": 0, "words": 0, "thinking_words": 0, **{w: 0 for w in WORDS}, **{w + "_in_thinking": 0 for w in WORDS}}
    for session in sessions:
        row["sessions"] += 1
        for said, thought in session:
            thought = once(thought)
            row["words"] += len(said.split())
            row["thinking_words"] += len(thought.split())
            for w in WORDS:
                row[w] += len(FOUND[w].findall(said))
                row[w + "_in_thinking"] += len(FOUND[w].findall(thought))
    return row


def archive(address):
    request = urllib.request.Request(address, headers={"User-Agent": "python-urllib"})
    with tarfile.open(fileobj=urllib.request.urlopen(request, timeout=120), mode="r|gz") as members:
        for member in members:
            if member.name.rsplit("/", 1)[-1] == "output.jsonl":
                return count(list(steps(json.loads(line).get("history") or [])) for line in members.extractfile(member))


def main():
    rows = []
    for run in csv.DictReader(open(sys.argv[1], encoding="utf-8")):
        if not sys.argv[3:] or run["model"] in sys.argv[3:]:
            rows.append({"model": run["model"], "released": run["released"], **archive(run["log"])})
            print(*rows[-1].values(), flush=True)
    with open(sys.argv[2], "w", encoding="utf-8", newline="") as out:
        table = csv.DictWriter(out, list(rows[0]), lineterminator="\n")
        table.writeheader()
        table.writerows(rows)


if __name__ == "__main__":
    main()
