"""eval_agent.py — 本地智能体评估工具(Kaggriculture 专用)。

用法:
  python tools/eval_agent.py --agent dist/main_v28.py [--seeds 30] [--quick]

- 与内置对手(pass / random / starter)多种子双席位对战,输出平均 reward 与胜率。
- --quick 只跑 6 个种子 + 单席位(开发冒烟用)。
- 附带 price 函数与官方实现一致性单测(python tools/eval_agent.py --selftest)。
  对真实交付件(dist/main_vXX.py)逐点比对;引擎升 1.32.7 后 hinge 公式以此为准。
"""
import argparse
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def load_agent_module(path, _seen=None):
    """与 load_agent 相同的唯一模块名机制,但返回模块本身(selftest 需要读内部函数)。"""
    if _seen is None:
        _seen = {}
    path = str(path)
    if path not in _seen:
        ident = hashlib.sha256(path.encode("utf-8")).hexdigest()[:16]
        spec = importlib.util.spec_from_file_location(f"kaggriculture_agent_{ident}", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _seen[path] = mod
    return _seen[path]


def load_agent(path, _seen=None):
    """加载 agent 为独立模块(唯一模块名),避免多 agent 同进程共享模块级全局状态。

    坑:route 型 agent(EXP010+)内部有模块级全局(_ACTIONS/_BRANCH_STATE/_WEED_STATE),
    若用固定模块名加载多个到同一进程,会互相污染,导致评估结果完全失真
    (曾出现同一对 agent 40/40 全胜与 0/60 全输的矛盾结果)。
    这里用文件路径派生的唯一模块名,保证每个 agent 的全局状态隔离。
    """
    if _seen is None:
        _seen = {}
    path = str(path)
    if path not in _seen:
        ident = hashlib.sha256(path.encode("utf-8")).hexdigest()[:16]
        spec = importlib.util.spec_from_file_location(f"kaggriculture_agent_{ident}", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _seen[path] = mod
    return _seen[path].agent


def play(agent_fn, opponent, seed, player=0, steps=720):
    from kaggle_environments import make
    env = make("kaggriculture", configuration={"episodeSteps": steps, "seed": seed}, debug=False)
    agents = [agent_fn, opponent] if player == 0 else [opponent, agent_fn]
    env.run(agents)
    final = env.steps[-1]
    # 全步 ERROR 扫描:引擎把最后一步一律标 DONE,崩溃局会伪装成普通败局
    # (busyaprime 情报,weekly-2026-09-23 §B.3)。中间步的 ERROR 才是崩溃的真痕迹。
    err_step = next((i for i, s in enumerate(env.steps)
                     for a in s if getattr(a, "status", "") == "ERROR"), None)
    mine = -1e9 if err_step is not None else final[player].reward
    theirs = final[1 - player].reward if final[1 - player].status != "ERROR" else -1e9
    return mine, theirs, final[0].status, final[1].status, err_step


def evaluate(agent_fn, seeds, opponents=("pass", "random", "starter")):
    rows = []
    for opp in opponents:
        for seed in seeds:
            for player in (0, 1):
                mine, theirs, s0, s1, err_step = play(agent_fn, opp, seed, player)
                rows.append({
                    "opponent": opp, "seed": seed, "player": player,
                    "mine": mine, "theirs": theirs, "win": mine > theirs,
                    "tie": mine == theirs, "status0": s0, "status1": s1,
                    "err_step": err_step,
                })
    return rows


def summarize(rows):
    out = {"per_opponent": {}, "total_games": len(rows)}
    wins = ties = errors = 0
    for opp in ("pass", "random", "starter"):
        sub = [r for r in rows if r["opponent"] == opp]
        if not sub:
            continue
        mean = sum(r["mine"] for r in sub) / len(sub)
        w = sum(r["win"] for r in sub)
        t = sum(r["tie"] for r in sub)
        e = sum(1 for r in sub if r["mine"] == -1e9)
        out["per_opponent"][opp] = {"games": len(sub), "mean_money": round(mean, 1),
                                    "wins": w, "ties": t, "losses": len(sub) - w - t,
                                    "errors": e}
        wins += w
        ties += t
        errors += e
    out["total_wins"] = wins
    out["total_ties"] = ties
    out["total_errors"] = errors
    return out


def selftest_price(agent_path):
    """对真实交付件的价格模型与官方引擎逐点比对(1.32.7 hinge 口径)。

    自动识别交付件内的价格函数:优先 *_market_price / market_price / price,
    兼容 (item, inv) 与 (params_dict, inv) 两种签名。
    """
    from kaggle_environments.envs.kaggriculture.kaggriculture import market_price, MARKET_PARAMS
    mod = load_agent_module(agent_path)
    fn = None
    for name in sorted(vars(mod)):
        obj = getattr(mod, name)
        if not callable(obj) or getattr(obj, "__module__", "") != mod.__name__:
            continue
        if name.endswith("market_price") or name == "price":
            fn = obj
            fn_name = name
            break
    if fn is None:
        print("price selftest: FAILED (agent 内未找到价格函数 *_market_price/price)")
        return False
    style = None
    probe = next(iter(MARKET_PARAMS))
    try:
        fn(probe, 10000)
        style = "item"
    except TypeError:
        try:
            fn(MARKET_PARAMS[probe], 10000)
            style = "params"
        except TypeError:
            print(f"price selftest: FAILED ({fn_name} 签名无法识别)")
            return False
    ok = True
    for pname in MARKET_PARAMS:
        for inv in [0, 1, 100, 5000, 9999, 10000, 10001, 10020, 10062, 10100, 10200, 11000, 20000]:
            a = market_price(pname, inv)
            b = fn(pname, inv) if style == "item" else fn(MARKET_PARAMS[pname], inv)
            if a != b:
                ok = False
                print(f"MISMATCH {pname} inv={inv}: env={a} mine={b}")
    print(f"price selftest ({agent_path}, fn={fn_name}, style={style}):",
          "OK" if ok else "FAILED")
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--agent", default=str(ROOT / "dist" / "main_v28.py"))
    ap.add_argument("--seeds", type=int, default=30)
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()

    if args.selftest:
        sys.exit(0 if selftest_price(args.agent) else 1)

    agent_fn = load_agent(args.agent)
    seeds = list(range(1, args.seeds + 1))
    if args.quick:
        seeds = seeds[:6]
    print(f"evaluating {args.agent} vs builtins, seeds={seeds[:5]}...({len(seeds)} seeds)")
    rows = evaluate(agent_fn, seeds)
    summary = summarize(rows)
    out_dir = ROOT / "output" / "eval"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "eval_v1.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    (out_dir / "eval_v1_rows.csv").write_text(
        "opponent,seed,player,mine,theirs,win,err_step\n" + "\n".join(
            f"{r['opponent']},{r['seed']},{r['player']},{r['mine']},{r['theirs']},"
            f"{int(r['win'])},{r['err_step']}"
            for r in rows), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
