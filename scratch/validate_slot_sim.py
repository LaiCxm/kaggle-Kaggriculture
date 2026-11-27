"""validate_slot_sim.py — 用真实对局回放逐回合验证 slot_sim 的资金流精确性。

对齐关系(kaggle_environments 源码确认):
- steps[t].observation = T_{t-1} 后的状态;T_t(处理 a_t)产出 steps[t+1]
- steps[t+1].action = a_t  ← 注意 off-by-one:动作在 steps[t+1],不在 steps[t]
- interpreter 相位: 农场动作(收获入 shed) → _process_market → _town_consume → 日终
- 因此 shed 在市场结算时可能含本回合收获;SELL 超出可见 shed 的回合列为 shed-ambiguous,
  不计入精确性门槛(守卫侧按可见 shed 打分,超出部分由父层协调)
"""
import copy
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scratch"))
sys.stdout.reconfigure(encoding="utf-8")

from slot_sim import simulate_turn  # noqa: E402


def load(path, tag):
    spec = importlib.util.spec_from_file_location(tag, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _d(x):
    return x if isinstance(x, dict) else {}


def validate_game(env, base_params):
    turns = mism = ambiguous = 0
    bad = []
    n = len(env.steps)
    for i in range(n - 1):
        # T_i: obs=steps[i], action=steps[i+1], 结果=steps[i+1]
        obs = env.steps[i][0].observation
        acts = []
        money = [0.0, 0.0]
        hires = [0, 0]
        lands = [0, 0]
        sheds = [{}, {}]
        for p in range(2):
            s_next = env.steps[i + 1][p]
            act = s_next.action if isinstance(s_next.action, dict) else {}
            acts.append(act.get("market", []) or [])
            s_obs = env.steps[i][p].observation
            farms = obs.farms if hasattr(obs, "farms") else obs.get("farms")
            priv = getattr(s_obs, "private", None) or _d(s_obs.get("private"))
            farm = farms[p]
            money[p] = float(farm.get("money", 0))
            hires[p] = int(farm.get("hires_today", 0))
            lands[p] = len(farm.get("unlocked_quadrants", [1])) - 1
            sheds[p] = copy.deepcopy(_d(priv.get("shed")))
        # 参数:MARKET_PARAMS + 观测补丁
        params = {k: dict(v) for k, v in base_params.items()}
        for k, patch in _d(_d(obs.market).get("params")).items():
            if k in params:
                params[k].update(patch)
        inv = copy.deepcopy(_d(_d(obs.market).get("inventory")))
        # shed-ambiguous: 本回合 SELL 数量超过可见 shed(可能有未入账收获) → 跳过
        skip = False
        for p in range(2):
            demand = {}
            for o in acts[p]:
                if isinstance(o, (list, tuple)) and len(o) >= 3 and o[0] == "SELL":
                    demand[o[1]] = demand.get(o[1], 0) + int(o[2])
            for item, q in demand.items():
                if sheds[p].get(item, 0) < q:
                    skip = True
        if skip:
            ambiguous += 1
            continue
        try:
            pred_money, _, _, _ = simulate_turn(
                acts[0], acts[1], inv, params, money, hires, lands, sheds)
        except Exception as e:
            mism += 1
            bad.append((i, f"sim error: {e}"))
            continue
        turns += 1
        for p in range(2):
            nxt = env.steps[i + 1][p].observation
            farms_n = nxt.farms if hasattr(nxt, "farms") else nxt.get("farms")
            actual = float(farms_n[p].get("money", 0))
            if abs(pred_money[p] - actual) > 0.5:
                mism += 1
                if len(bad) < 8:
                    bad.append((i, f"p{p} T{i} (d{i//24} h{i%24}) "
                                   f"pred={pred_money[p]:.0f} actual={actual:.0f} "
                                   f"diff={pred_money[p]-actual:+.0f} acts={acts[p][:4]}"))
    return turns, mism, ambiguous, bad


def main():
    from kaggle_environments.envs.kaggriculture.kaggriculture import MARKET_PARAMS
    opponents = {"O3": "opponents/O3_community_tetsutani_adaptive.py",
                 "O14": "opponents/O14_ladder_adversary_extreme_28sheep_yarn.py"}
    v28 = load("dist/main_v28.py", "v28v")
    total_t = total_m = total_a = 0
    for oname, opp in opponents.items():
        for seed in (42, 687352103):
            for seat in (0, 1):
                from kaggle_environments import make as mk
                env = mk("kaggriculture", configuration={"episodeSteps": 720, "seed": seed},
                         debug=False)
                env.run([v28.agent, opp] if seat == 0 else [opp, v28.agent])
                t, m, a, ex = validate_game(env, MARKET_PARAMS)
                total_t += t
                total_m += m
                total_a += a
                print(f"vs {oname} seed{seed} seat{seat}: 精确 {t} | ambiguous {a} | mismatch {m}")
                for e in ex[:5]:
                    print("   ", e)
    verdict = "PASS — 模拟器精确" if total_m == 0 else "FAIL — 需修模拟器"
    print(f"\n总计 精确 {total_t} / ambiguous {total_a} / mismatch {total_m} ({verdict})")


if __name__ == "__main__":
    main()
