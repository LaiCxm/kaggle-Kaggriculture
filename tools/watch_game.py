"""watch_game.py — 本地观战工具:跑一局并输出文字版棋盘。

用法:
  python tools/watch_game.py [--seed 42] [--opponent starter] [--steps 96]
  python tools/watch_game.py --episode <replay.json>   # 回放(官方下载的)
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--opponent", default="starter", choices=["pass", "random", "starter"])
    ap.add_argument("--steps", type=int, default=96)
    ap.add_argument("--episode", default=None, help="官方 replay json 路径")
    args = ap.parse_args()

    if args.episode:
        from kaggle_environments import make
        data = json.load(open(args.episode, encoding="utf-8"))
        print("(回放需要官方可视化网页观看,本工具展示本地实时对局)")
        print("网页观看入口: kaggle.com → 比赛 → Episodes → 你的 submission → 打开回放")

    from tools.eval_agent import load_agent
    from kaggle_environments import make

    agent_fn = load_agent(ROOT / "EXP" / "EXP000" / "main.py")
    env = make("kaggriculture", configuration={"episodeSteps": args.steps, "seed": args.seed}, debug=False)
    env.run([agent_fn, args.opponent])
    print(env.render(mode="ansi"))
    final = env.steps[-1]
    print(f"结果: 我方 {final[0].reward} vs {args.opponent} {final[1].reward}")


if __name__ == "__main__":
    main()
