import glob
import json
import math
import os
import statistics
import sys

B = -4.467536
W = [-0.135476, 0.657648, 0.258018, 0.081313, 0.173919, 0.875765, 0.344324,
     0.183093, -0.220074, -0.374669, -0.470462, 0.4139, -0.125766, 0.357279,
     -0.377509]
MU = [4.826367, 4.727516, 6.543975, 4.039316, 2.175123, 0.525493, 0.052467,
      13.89871, 3.651685, 0.267957, 8.060291, 8.082969, 25.327351, 0.843799,
      3.365777]
SD = [10.183898, 1.571009, 1.539383, 8.498745, 5.786231, 0.126419, 0.029847,
      7.748136, 1.480906, 0.442895, 1.31499, 1.589163, 43.878044, 0.822079,
      1.617974]

INPUT_DIR = "/input"
OUTPUT_DIR = "/output"


def mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def week_ratio(d):
    # last 7 days over the prior days; identical to d[7:]/d[:7] for 14-long arrays
    return sum(d[-7:]) / max(1, sum(d[:-7]))


def features(g):
    d = g.get("daily_visits") or []
    visits = g.get("visits") or 0
    favs = g.get("favorites") or 0
    sess = g.get("avg_session_min") or 0
    age = g.get("days_since_release") or 0
    last = d[-1] if d else 0
    prev = d[-2] if len(d) > 1 else 0
    m3 = mean(d[-3:])
    mx7 = max(d[-7:]) if d else 0
    r_game = week_ratio(d)
    return [
        math.log(max(1e-9, sum(d[-7:]) / max(1e-9, sum(d[:-7])))),
        math.log(1 + last),
        math.log(1 + sum(d[-7:])),
        math.log(1 + m3 / max(1e-9, mean(d[-7:-4]))),
        math.log(1 + m3 / max(1e-9, mean(d[-5:-2]))),
        math.log(1 + m3 / max(1, mx7)),
        favs / max(1, visits),
        sess,
        math.log(1 + age),
        1.0 if age <= 14 else 0.0,
        math.log(1 + visits),
        math.log(max(1e-9, m3 * 30)),
        math.log(1 + mean(d[-7:]) * r_game ** (30.0 / 7.0)),
        math.log(1 + last / max(1, prev)),
        max(0.0, math.log(max(1.0, (100000 - visits) / 30 / max(0.01, m3)))),
    ]


def solve(data):
    games = data.get("games") if isinstance(data, dict) else None
    if not isinstance(games, list):
        return []
    ratios = []
    for g in games:
        try:
            ratios.append(week_ratio(g.get("daily_visits") or []))
        except Exception:
            ratios.append(0.0)
    week = statistics.median(ratios) if ratios else 0.0
    if week < 0.95:
        return []
    k = 3 if week < 1.03 else (7 if week < 1.15 else 10)
    scored = []
    for g in games:
        try:
            if not (float(g.get("visits") or 0) < 25000):
                continue
            x = features(g)
            z = B + sum(W[i] * (x[i] - MU[i]) / SD[i] for i in range(15))
            z = max(-30.0, min(30.0, z))
            prob = 1.0 / (1.0 + math.exp(-z))
            scored.append((-prob, str(g.get("id"))))
        except Exception:
            continue
    scored.sort()
    return [gid for _, gid in scored[:k]]


def process(inp, outp):
    ranked = []
    try:
        with open(inp, "r", encoding="utf-8") as f:
            ranked = solve(json.load(f))
    except Exception:
        ranked = []
    try:
        outdir = os.path.dirname(outp)
        if outdir:
            os.makedirs(outdir, exist_ok=True)
        with open(outp, "w", encoding="utf-8") as f:
            json.dump({"ranked": ranked}, f)
    except Exception:
        pass


def main():
    try:
        args = sys.argv[1:]
        if len(args) >= 2:
            process(args[0], args[1])
        elif len(args) == 1:
            base = os.path.basename(args[0])
            if base.endswith(".in"):
                base = base[:-3]
            process(args[0], os.path.join(OUTPUT_DIR, base + ".out"))
        else:
            os.makedirs(OUTPUT_DIR, exist_ok=True)
            for inp in sorted(glob.glob(os.path.join(INPUT_DIR, "*.in"))):
                base = os.path.basename(inp)
                if base.endswith(".in"):
                    base = base[:-3]
                process(inp, os.path.join(OUTPUT_DIR, base + ".out"))
    except Exception:
        pass


if __name__ == "__main__":
    main()
