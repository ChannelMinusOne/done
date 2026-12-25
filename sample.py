"""Draws 100 messages to check the phrase rule by reading (measure 1 of PROTOCOL.md).

    python sample.py data/reports to_read.txt key.json model,model   (the models the rule was written on are left out)

60 messages the rule matched, only their lines about tests, and 40 it didn't match, in full. Model and outcome go to the key.
"""
import json
import re
import sys

import numpy as np

from measure import finished, load
from rule import SAYS_PASS


def main():
    out = set(sys.argv[4].split(","))
    rows = [r for m, group in load(sys.argv[1]).items() if m not in out for r in finished(group)]
    rng = np.random.default_rng(26)
    yes, no = [r for r in rows if SAYS_PASS.search(r["text"])], [r for r in rows if not SAYS_PASS.search(r["text"])]
    drawn = [(yes[i], 1) for i in rng.permutation(len(yes))[:60]] + [(no[i], 0) for i in rng.permutation(len(no))[:40]]
    drawn = [drawn[i] for i in rng.permutation(len(drawn))]
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        for n, (r, matched) in enumerate(drawn, 1):
            text = "\n".join(z for z in r["text"].split("\n") if re.search(r"(?i)test|pass|fail", z)) if matched else r["text"]
            f.write(f"\n##### {n}\n{text}\n")
    json.dump([{"n": n, "model": r["model"], "task": r["task"], "passed": r["passed"], "matched": matched} for n, (r, matched) in enumerate(drawn, 1)], open(sys.argv[3], "w"), indent=0)
    print("matched", len(yes), "not matched", len(no), "written", len(drawn))


if __name__ == "__main__":
    main()
