"""league_eval.py — 历史版本联赛:V1-V5 两两对战(双席位 × 多种子)。

用法:
  python tools/league_eval.py [--seeds 10] [--fast]
输出:
  - 胜率矩阵(行胜列)
  - 平均余额矩阵
  - 每对局的余额差(看碾压程度,不只是胜负)
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

VERSIONS = [
    ("v1", "EXP/EXP000/main.py"),
    ("v2", "EXP/EXP001/main.py"),
    ("v3", "EXP/EXP002/main.py"),
    ("v4", "EXP/EXP003/main.py"),
    ("v5", "EXP/EXP004/main.py"),
]


def load(name, path):
    from tools.eval_agent import load_agent
    return name, load_agent(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=10)
    args = ap.parse_args()

    agents = [load(n, p) for n, p in VERSIONS]
    from kaggle_environments import make

    n = len(agents)
    results = {}
    for i in range(n):
        for j in range(i, n):
            na, a = agents[i]
            nb, b = agents[j]
            key = (na, nb)
            rows = []
            for seed in range(1, args.seeds + 1):
                for p0, p1, seat in ((a, b, 0), (b, a, 1)):
                    env = make("kaggriculture",
                               configuration={"episodeSteps": 720, "seed": seed},
                               debug=False)
                    agents_run = [p0, p1] if seat == 0 else [p1, p0]
                    env.run(agents_run)
                    f = env.steps[-1]
                    rows.append((f[0].reward, f[1].reward, seed, seat))
            results[key] = rows
            results[(nb, na)] = [(b_, a_, seed, 1 - seat) for (a_, b_, seed, seat) in rows]

    names = [n for n, _ in agents]
    win = {n: 0 for n in names}
    tot = {n: 0 for n in names}
    mean = {n: [] for n in names}
    print("\n=== 联赛胜率矩阵(行胜列,百分比)===")
    print(f"{'':>6}" + "".join(f"{n:>7}" for n in names))
    for i in range(n):
        line = f"{names[i]:>6}"
        for j in range(n):
            if i == j:
                line += f"{'--':>7}"
                continue
            rows = results[(names[i], names[j])]
            w = sum(1 for a_, b_, _, _ in rows if a_ > b_)
            line += f"{100 * w / len(rows):6.0f}%"
        print(line)
    print("\n=== 平均余额差(行-列,胜者正)===")
    print(f"{'':>6}" + "".join(f"{n:>7}" for n in names))
    for i in range(n):
        line = f"{names[i]:>6}"
        for j in range(n):
            if i == j:
                line += f"{'--':>7}"
                continue
            rows = results[(names[i], names[j])]
            diff = sum(a_ - b_ for a_, b_, _, _ in rows) / len(rows)
            line += f"{diff:7.0f}"
        print(line)
    print("\n=== V5 对阵各历史版本(逐局)===")
    for j in range(n - 1):
        nb = names[j]
        rows = results[("v5", nb)]
        print(f"v5 vs {nb}: " + " ".join(
            f"s{seed}{'L' if seat else 'R'}:{a_:.0f}/{b_:.0f}"
            for a_, b_, seed, seat in rows))
    out = {
        name: {opponent_name: results[(name, opponent_name)] for opponent_name in names}
        for name in names
    }
    output_path = ROOT / "output" / "league.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print("\n详细结果已存 output/league.json")


if __name__ == "__main__":
    main()
