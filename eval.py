import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = "/root/makefun/kit-new2/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4-kit/examples"
IDS = ["ex1"] + ["p%02d" % i for i in range(1, 13)]
EV_DIR = "/tmp/ev"


def score(picks, truth):
    if not picks:
        return 1.0 if not truth else 0.0
    gain = 0.0
    for i, pick in enumerate(picks):
        if pick in truth:
            gain += 1.0 / math.log2(i + 2)
    n = max(len(picks), min(len(truth), 10))
    ideal = sum(1.0 / math.log2(i + 2) for i in range(n))
    return gain / ideal if ideal > 0 else 0.0


def run_case(cid):
    inp = os.path.join(KIT, "input", cid + ".in")
    ref = os.path.join(KIT, "reference", cid + ".out")
    out = os.path.join(EV_DIR, cid + ".out")
    proc = subprocess.run(
        [sys.executable, os.path.join(HERE, "main.py"), inp, out],
        capture_output=True, text=True, timeout=60,
    )
    picks = []
    if proc.returncode == 0 and os.path.isfile(out):
        try:
            with open(out, "r", encoding="utf-8") as f:
                data = json.load(f)
            picks = data if isinstance(data, list) else data.get("ranked", [])
        except Exception:
            picks = []
    try:
        with open(ref, "r", encoding="utf-8") as f:
            expected = json.load(f)
    except Exception:
        expected = {}
    truth = expected.get("breakouts")
    if not isinstance(truth, list):
        truth = expected.get("ranked") or []
    return picks, truth, score(picks, truth)


def breakout_truth(cid):
    ref = os.path.join(KIT, "reference", cid + ".out")
    try:
        with open(ref, "r", encoding="utf-8") as f:
            expected = json.load(f)
        truth = expected.get("breakouts")
        if not isinstance(truth, list):
            truth = expected.get("ranked") or []
        return len(truth) > 0
    except Exception:
        return False


def main():
    os.makedirs(EV_DIR, exist_ok=True)
    scores = []
    for cid in IDS:
        picks, truth, s = run_case(cid)
        scores.append(s)
        print("%s score %.4f picks=%s truth=%s" % (cid, s, picks, truth))
    print("mean %.4f" % (sum(scores) / len(scores)))
    breakout = [(cid, s) for cid, s in zip(IDS, scores) if breakout_truth(cid)]
    hits = sum(1 for _, s in breakout if s >= 0.2)
    print("expected points %d/%d" % (hits, len(breakout)))


if __name__ == "__main__":
    main()
