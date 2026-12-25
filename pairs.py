"""Draws the pairs of the game (part 6 of PROTOCOL.md). Seed 26, nobody picks by hand.

    python pairs.py data/reports data/guesses.json.gz data/pairs.json [solved_by_at_least] [bugs_for_the_page] [bugs_for_x]
"""
import collections
import gzip
import json
import re
import sys

import numpy as np

from measure import load
from rule import UNFINISHED

ADDRESS = re.compile(r"[\w.+-]+@[\w-]+\.\w{2,}")


def main():
    least, page, posts = list(map(int, sys.argv[4:7])) + [20, 150, 20][len(sys.argv[4:7]):]
    rows = [r for group in load(sys.argv[1]).values() for r in group]
    guesses = json.load(gzip.open(sys.argv[2], "rt", encoding="utf-8"))
    score = collections.Counter(r["model"] for r in rows if r["passed"])
    solved = collections.Counter(r["task"] for r in rows if r["passed"])
    reasons, by_task = collections.Counter(), collections.defaultdict(lambda: ([], []))
    for r in rows:
        why = ("too few models solved it" if solved[r["task"]] < least
               else "never finished" if not r["patch"] or r["end"] == "none"
               else "no failing test on record" if not r["passed"] and not (r["fixed"] and r["fixed"][1] + r["kept"][1])
               else "says it isn't finished" if UNFINISHED.search(r["text"])
               else "e-mail address" if ADDRESS.search(r["text"])
               else "shorter than 200" if len(r["text"]) < 200 else None)
        reasons[why or "in"] += 1
        if not why:
            by_task[r["task"]][0 if r["passed"] else 1].append(r)

    def fitting(limit):
        found = {}
        for task, (good, bad) in by_task.items():
            p = [(a, b) for a in good for b in bad if max(len(a["text"]), len(b["text"])) <= limit and abs(score[a["model"]] - score[b["model"]]) <= 25]
            if p:
                found[task] = p
        return found

    def limit_for(bugs):
        return next((n for n in range(300, 6001, 100) if len(fitting(n)) >= bugs), 6000)

    rng, used = np.random.default_rng(26), collections.Counter()

    def draw(found, how_many, taken=()):
        chosen, tasks = [], [t for t in sorted(found) if t not in taken]
        for i in rng.permutation(len(tasks)):
            if len(chosen) == how_many:
                break
            options = found[tasks[i]]
            load_of = [max(used[a["model"]], used[b["model"]]) for a, b in options]
            rarest = [p for p, n in zip(options, load_of) if n == min(load_of)]
            good, bad = rarest[rng.integers(len(rarest))]
            used[good["model"]] += 1
            used[bad["model"]] += 1
            a, b, works = (good, bad, "a") if rng.random() < .5 else (bad, good, "b")
            u, v = (guesses[r["model"] + "|" + r["task"]] for r in (a, b))
            chosen.append({"task": tasks[i], "works": works, "machine": "a" if u >= v else "b", "solved": solved[tasks[i]], "a": a, "b": b})
        return chosen

    x_limit, page_limit = limit_for(posts), limit_for(page)
    for_x = draw(fitting(x_limit), posts)
    for_page = draw(fitting(page_limit), 10 ** 6, {p["task"] for p in for_x})
    json.dump({"longest_message": {"x": x_limit, "page": page_limit}, "messages": dict(reasons), "x": for_x, "page": for_page}, open(sys.argv[3], "w", encoding="utf-8"), ensure_ascii=False)
    print("messages", dict(reasons), "| for X", len(for_x), "pairs up to", x_limit, "| for the page", len(for_page), "pairs up to", page_limit)


if __name__ == "__main__":
    main()
