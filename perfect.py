"""How often does each model say "Perfect!" while it works? The rules are at the end of PROTOCOL.md.

    python perfect.py data/reports data/perfect.csv
"""
import csv
import sys

from measure import load


def mean(rows, i=0):
    return round(sum(r["cheers"][i] for r in rows) / len(rows), 2) if rows else ""


def main():
    table = []
    for model, rows in load(sys.argv[1]).items():
        good, bad = [r for r in rows if r["passed"]], [r for r in rows if not r["passed"]]
        silent = sum(r["spoke"] == 0 for r in rows)
        table.append({"model": model, "sessions": len(rows), "perfect": sum(r["cheers"][0] for r in rows), "sessions_with_it": sum(r["cheers"][0] > 0 for r in rows),
                      "per_session": mean(rows), "when_the_fix_worked": mean(good), "when_it_failed": mean(bad),
                      "excellent": sum(r["cheers"][1] for r in rows), "great": sum(r["cheers"][2] for r in rows),
                      "silent_sessions": silent, "speaks": "yes" if silent <= len(rows) / 2 else "no"})
    table.sort(key=lambda r: -r["perfect"])
    with open(sys.argv[2], "w", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, list(table[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(table)
    for r in table:
        print(*r.values())


if __name__ == "__main__":
    main()
