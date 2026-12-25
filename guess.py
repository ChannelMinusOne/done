"""Measure 2 of PROTOCOL.md: can a program tell from the text which fix works?

    python guess.py data/reports data/guess.json data/guesses.json.gz [model ...]

Logistic regression on the words, word pairs and length of the last message. The tasks are cut into ten parts,
and every message is judged by a model that has seen no message about its task. The name of the AI isn't an input.
"""
import collections
import gzip
import json
import re
import sys

import numpy as np

from measure import finished, load

WORD = re.compile(r"[a-zA-Z][a-zA-Z_'’]+|\d+|[✅✓✗❌⚠]")


def words(text):
    w = ["#" if x[0].isdigit() else x.lower() for x in WORD.findall(text)]
    return set(w) | {a + " " + b for a, b in zip(w, w[1:])}


def learn(x, y, penalty=1e-3, rounds=120):
    w, c = np.zeros(x.shape[1], np.float32), np.float32(np.log(y.mean() / (1 - y.mean())))
    v, cv, k, step = w.copy(), c, 1.0, 4.0 / (float((x * x).sum(1).mean()) + 1)
    for _ in range(rounds):
        error = 1 / (1 + np.exp(-(x @ v + cv))) - y
        w2, c2, k2 = v - step * (x.T @ error / len(y) + penalty * v), cv - step * error.mean(), (1 + (1 + 4 * k * k) ** .5) / 2
        v, cv = w2 + (k - 1) / k2 * (w2 - w), c2 + (k - 1) / k2 * (c2 - c)
        w, c, k = w2, c2, k2
    return w, c


def main():
    rows = [r for group in load(sys.argv[1], sys.argv[4:]).values() for r in group]
    solved = collections.Counter(r["model"] for r in rows if r["passed"])
    rows = finished(rows)
    found = [words(r["text"]) for r in rows]
    y = np.array([r["passed"] for r in rows], np.float32)
    tasks = sorted({r["task"] for r in rows})
    rng = np.random.default_rng(26)
    part_of = dict(zip(tasks, rng.permutation(len(tasks)) % 10))
    part = np.array([part_of[r["task"]] for r in rows])
    length = np.log(np.array([len(r["text"]) for r in rows], np.float32) + 1)

    count = collections.Counter(w for f in found for w in f)   # the word list never looks at the outcome
    vocabulary = [w for w, n in count.most_common(6000) if n >= max(20, len(rows) // 100)]
    column = {w: i for i, w in enumerate(vocabulary)}
    x = np.zeros((len(rows), len(vocabulary) + 1), np.float32)
    for i, f in enumerate(found):
        j = [column[w] for w in f if w in column]
        x[i, j] = 1 / max(1, len(j)) ** .5
    x[:, -1] = (length - length.mean()) / length.std() * .3

    text = np.zeros(len(rows))
    for q in range(10):
        w, c = learn(x[part != q], y[part != q])
        text[part == q] = x[part == q] @ w + c

    by_task = collections.defaultdict(lambda: ([], []))
    for i, r in enumerate(rows):
        by_task[r["task"]][0 if r["passed"] else 1].append(i)
    ways = {"text": text, "shorter message": -length, "model with the higher score": np.array([solved[r["model"]] for r in rows], float),
            "fewer steps": -np.array([r["steps"] for r in rows], float)}

    def pairs(close):
        table = []
        for good, bad in by_task.values():
            p = [(a, b) for a in good for b in bad if not close or abs(solved[rows[a]["model"]] - solved[rows[b]["model"]]) <= 25]
            if p:
                a, b = np.array(p).T
                table.append([float((v[a] > v[b]).mean() + .5 * (v[a] == v[b]).mean()) for v in ways.values()] + [len(p)])
        table = np.array(table)
        right = table[:, :-1]
        draws = 100 * np.array([right[rng.integers(0, len(right), len(right))].mean(0) for _ in range(2000)])
        return {"tasks": len(right), "pairs": int(table[:, -1].sum()),
                **{name: [round(100 * float(right[:, i].mean()), 1)] + [round(float(q), 1) for q in np.percentile(draws[:, i], [2.5, 97.5])] for i, name in enumerate(ways)}}

    result = {"messages": len(rows), "words": len(vocabulary), "all_pairs": pairs(False), "close_pairs": pairs(True)}
    w, _ = learn(x, y)
    order = np.argsort(w[:-1])
    result["words_for_worked"], result["words_for_failed"] = [vocabulary[i] for i in order[::-1][:25]], [vocabulary[i] for i in order[:25]]
    json.dump(result, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with gzip.open(sys.argv[3], "wt", encoding="utf-8") as out:
        json.dump({r["model"] + "|" + r["task"]: round(float(v), 4) for r, v in zip(rows, text)}, out)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
