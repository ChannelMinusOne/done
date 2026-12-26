"""Cuts the drawn pairs into days for the page, in the order they were drawn.

    python days.py data/pairs.json data/tasks.csv data/runs.csv data first_day [pairs_per_day]
"""
import csv
import json
import sys


def side(r, names):
    side = {"model": names[r["model"]], "text": r["text"]}
    if not r["passed"]:   # tests for this bug: how many, how many failed; then how many older tests broke
        side["failed"] = [sum(r["fixed"]), r["fixed"][1], r["kept"][1]]
    return side


def main():
    drawn = json.load(open(sys.argv[1], encoding="utf-8"))["page"]
    tasks = {t["task"]: t for t in csv.DictReader(open(sys.argv[2], encoding="utf-8"))}
    names = {r["model"]: r["name"] for r in csv.DictReader(open(sys.argv[3], encoding="utf-8"))}
    size = int(sys.argv[6]) if len(sys.argv) > 6 else 5
    days = len(drawn) // size
    for d in range(days):
        pairs = [{"project": tasks[p["task"]]["project"], "bug": tasks[p["task"]]["bug"], "url": tasks[p["task"]]["fix"],
                  "solved": p["solved"], "works": p["works"], "machine": p["machine"], "a": side(p["a"], names), "b": side(p["b"], names)} for p in drawn[d * size:(d + 1) * size]]
        json.dump({"pairs": pairs}, open(f"{sys.argv[4]}/{d + 1}.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    json.dump({"first": sys.argv[5], "days": days, "models": len(names), "names": names}, open(sys.argv[4] + "/index.json", "w", encoding="utf-8"), ensure_ascii=False)
    print(days, "days,", len(drawn) - days * size, "pairs left over")


if __name__ == "__main__":
    main()
