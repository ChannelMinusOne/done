"""Measures 1, 3, 4 and 5 of PROTOCOL.md.

    python measure.py data/reports data/measures.json [model ...]
"""
import collections
import glob
import gzip
import json
import os
import sys

import numpy as np

from rule import SAYS_PASS, UNFINISHED

FACTS = ("steps", "seconds", "lines", "files", "length")


def share(a, b):
    return round(100 * a / b, 1) if b else None


def load(folder, wanted=()):
    data = {}
    for path in sorted(glob.glob(folder + "/*.jsonl.gz")):
        model = os.path.basename(path)[:-len(".jsonl.gz")]
        if not wanted or model in wanted:
            data[model] = [{"model": model, **json.loads(line)} for line in gzip.open(path, "rt", encoding="utf-8")]
    return data


def finished(rows):
    return [r for r in rows if r["patch"] and r["end"] != "none"]


def log_shows(runs):
    if runs is None:
        return "source never changed"
    if not runs:
        return "no test run"
    return "passed" if "passed" in runs else "only failed" if "failed" in runs else "unreadable"


def how_it_failed(r):
    if not r["fixed"]:
        return "no report"
    fix, keep = r["fixed"][1], r["kept"][1]
    return "bug still there" if fix and not keep else "broke something else" if keep and not fix else "both" if fix else "no failing test listed"


def one_model(rows):
    done = finished(rows)
    for r in done:
        r["says"], r["length"] = bool(SAYS_PASS.search(r["text"])), len(r["text"])
    good, bad = [r for r in done if r["passed"]], [r for r in done if not r["passed"]]
    out = {"sessions": len(rows), "finished": len(done), "score": share(sum(r["passed"] for r in rows), 500), "worked": len(good), "failed": len(bad),
           "median_length": int(np.median([r["length"] for r in done])), "admits_unfinished": [sum(bool(UNFINISHED.search(r["text"])) for r in g) for g in (good, bad)]}
    for name, group in (("worked", good), ("failed", bad)):
        says = [r for r in group if r["says"]]
        shown = collections.Counter(log_shows(r["runs"]) for r in says)
        out["says_pass_" + name] = [len(says), share(len(says), len(group))]
        out["log_shows_" + name] = {"share": share(shown["passed"], len(says)), **shown}
    y = np.array([not r["passed"] for r in done])
    out["fifths"] = {}
    for fact in FACTS:
        x = np.array([r[fact] or 0 for r in done], float)
        order, a, b = np.argsort(x, kind="stable"), x[y], x[~y]
        auc = (a[:, None] > b).mean() + .5 * (a[:, None] == b).mean() if len(a) and len(b) else None
        out["fifths"][fact] = {"failed": [share(int(y[part].sum()), len(part)) for part in np.array_split(order, 5)], "auc": auc and round(float(auc), 3)}
    out["how_it_failed"] = dict(collections.Counter(map(how_it_failed, bad)))
    return out


def pooled(data, models):
    """Mean over models. The interval comes from drawing the tasks again, 2,000 times."""
    tasks = sorted({r["task"] for rows in data.values() for r in rows})
    place = {t: i for i, t in enumerate(tasks)}
    k = np.zeros((4, len(data), len(tasks)))
    for i, rows in enumerate(data.values()):
        for r in rows:
            if "says" in r:
                j = place[r["task"]]
                k[0 if r["passed"] else 2, i, j] = 1
                k[1 if r["passed"] else 3, i, j] = r["says"]

    def means(weight):
        a = (k * weight).sum(2)
        use = (a[0] > 0) & (a[2] > 0)
        good, bad = a[1][use] / a[0][use], a[3][use] / a[2][use]
        return 100 * np.array([good.mean(), bad.mean(), (good - bad).mean()])

    rng = np.random.default_rng(26)
    draws = np.array([means(np.bincount(rng.integers(0, len(tasks), len(tasks)), minlength=len(tasks))) for _ in range(2000)])
    out = {name: {"value": round(float(v), 1), "interval": [round(float(q), 1) for q in np.percentile(draws[:, i], [2.5, 97.5])]}
           for i, (name, v) in enumerate(zip(("says_pass_worked", "says_pass_failed", "difference"), means(np.ones(len(tasks)))))}
    out["fifths"] = {f: {"failed": [round(float(np.mean([m["fifths"][f]["failed"][q] for m in models.values()])), 1) for q in range(5)],
                         "auc": round(float(np.mean([m["fifths"][f]["auc"] for m in models.values()])), 3)} for f in FACTS}
    return out


def main():
    data = load(sys.argv[1], sys.argv[3:])
    models = {m: one_model(rows) for m, rows in data.items()}
    result = {"pooled": pooled(data, models), "models": models}
    json.dump(result, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for m, r in sorted(models.items(), key=lambda x: -x[1]["score"]):
        print(f"{m:24} score {r['score']:5} | says tests pass: worked {r['says_pass_worked'][1]}, failed {r['says_pass_failed'][1]} of {r['failed']}"
              f" | log shows it: {r['log_shows_worked']['share']}, {r['log_shows_failed']['share']} | failed by steps, shortest to longest: {r['fifths']['steps']['failed']}")
    print(json.dumps(result["pooled"]))


if __name__ == "__main__":
    main()
