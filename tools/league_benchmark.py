"""league_benchmark.py — 参数化全池评测(替代逐实验复制的 benchmark 脚本)。

用法:
  # 单候选 vs 全池(opponents/*.py, 16卡), 标准种子, 双席位
  python tools/league_benchmark.py --agent dist/main_v28.py

  # 两个候选:各自打全池 + 互相 30 种子 H2H
  python tools/league_benchmark.py --agent dist/main_r1.py --agent dist/main_v28.py --h2h-seeds 30

  # 指定对手/种子
  python tools/league_benchmark.py --agent dist/main_v28.py --only O1,O14 --seeds 42,100

输出:
  stdout  每对手 W/T/L + 场均净胜 + 净胜总分 + 总汇总
  output/benchmarks/<agent>_<ts>.json  全量明细
"""
import argparse
import importlib.util
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SEEDS = [42, 100, 687352103]


def load_module(path: Path, tag: str):
    spec = importlib.util.spec_from_file_location(f"bench_{tag}", str(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run_match(task):
    """task = (a_path, b_path, seed, a_seat) -> (a_reward, b_reward, err_steps)"""
    a_path, b_path, seed, a_seat = task
    from kaggle_environments import make

    ma = load_module(Path(a_path), f"a{seed}_{a_seat}")
    mb = load_module(Path(b_path), f"b{seed}_{a_seat}")
    agents = [ma.agent, mb.agent] if a_seat == 0 else [mb.agent, ma.agent]
    env = make("kaggriculture", configuration={"episodeSteps": 720, "seed": seed}, debug=False)
    env.run(agents)
    ra = env.state[a_seat].reward
    rb = env.state[1 - a_seat].reward
    # 全步 ERROR 扫描:引擎末步一律标 DONE,崩溃局必须查中间步(weekly-2026-09-23 §B.3)
    err_steps = [i for i, s in enumerate(env.steps)
                 for a in s if getattr(a, "status", "") == "ERROR"]
    return ra, rb, err_steps


def summarize(rows):
    w = sum(1 for a, b, *_ in rows if a > b)
    t = sum(1 for a, b, *_ in rows if a == b)
    l = sum(1 for a, b, *_ in rows if a < b)
    net = sum(a - b for a, b, *_ in rows)
    errs = sum(1 for _, _, e, *_ in rows if e)
    n = max(1, len(rows))
    return w, t, l, net / n, net, errs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--agent", action="append", required=True, help="候选 agent 路径,可重复")
    ap.add_argument("--only", default=None, help="逗号分隔的对手文件名子串过滤,如 O1,O14")
    ap.add_argument("--seeds", default=",".join(map(str, DEFAULT_SEEDS)))
    ap.add_argument("--h2h-seeds", type=int, default=0,
                    help="两个候选时的 H2H 种子数(双席位),0=不做 H2H")
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()

    sys.stdout.reconfigure(encoding="utf-8")
    seeds = [int(s) for s in args.seeds.split(",") if s.strip()]
    opponents = sorted((ROOT / "opponents").glob("O*.py"))
    if args.only:
        keys = [k.strip() for k in args.only.split(",")]
        opponents = [p for p in opponents if any(k in p.name for k in keys)]
    if not opponents:
        raise SystemExit("opponents/ 下没有匹配的 O*.py")

    agents = [Path(ROOT, a) if not Path(a).is_absolute() else Path(a) for a in args.agent]
    for a in agents:
        if not a.exists():
            raise SystemExit(f"agent 不存在: {a}")

    detail = {}
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        for agent_path in agents:
            print(f"\n=== {agent_path.name} vs {len(opponents)} 对手 × 种子{seeds} 双席位 ===")
            rows_all = []
            for opp_path in opponents:
                tasks = [(agent_path, opp_path, s, seat) for s in seeds for seat in (0, 1)]
                results = list(ex.map(run_match, tasks))
                w, t, l, avg, net, errs = summarize(results)
                rows_all.extend(results)
                status = "PASS" if l == 0 and t == 0 and errs == 0 else (
                    "PASS*" if l == 0 and errs == 0 else "FAIL")
                print(f"[{status:5s}] {opp_path.stem:<48} {w}W {t}T {l}L "
                      f"{errs}ERR | avg {avg:+10,.0f} | net {net:+12,.0f}")
                detail[f"{agent_path.name}|{opp_path.stem}"] = {
                    "rows": [r[:2] + (r[2],) for r in results], "w": w, "t": t, "l": l,
                    "errors": errs, "avg": round(avg, 1), "net": net}
            w, t, l, avg, net, errs = summarize(rows_all)
            n = len(rows_all)
            print(f"---- TOTAL {w}W {t}T {l}L {errs}ERR ({w/n*100:.1f}%) | "
                  f"avg {avg:+,.0f} | net {net:+,.0f}")
            detail[f"{agent_path.name}|TOTAL"] = {
                "w": w, "t": t, "l": l, "errors": errs, "avg": round(avg, 1),
                "net": net, "games": n}

        if len(agents) == 2 and args.h2h_seeds > 0:
            h2h_seeds = list(range(1, args.h2h_seeds + 1))
            print(f"\n=== H2H {agents[0].name} vs {agents[1].name} × {len(h2h_seeds)} 种子双席位 ===")
            tasks = [(agents[0], agents[1], s, seat) for s in h2h_seeds for seat in (0, 1)]
            results = list(ex.map(run_match, tasks))
            w, t, l, avg, net, errs = summarize(results)
            print(f"{agents[0].name}: {w}W {t}T {l}L {errs}ERR ({w/len(results)*100:.1f}%) | "
                  f"avg {avg:+,.1f} | net {net:+,.0f}")
            detail[f"H2H|{agents[0].name}_vs_{agents[1].name}"] = {
                "rows": results, "w": w, "t": t, "l": l, "errors": errs,
                "avg": round(avg, 1), "net": net}

    out_dir = ROOT / "output" / "benchmarks"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{agents[0].stem}_{int(time.time())}.json"
    out_path.write_text(json.dumps(detail, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\n明细已存 {out_path} (总耗时 {time.time()-t0:.0f}s)")


if __name__ == "__main__":
    main()
