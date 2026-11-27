"""fetch_ladder.py — 拉取 Kaggriculture 天梯对局并生成归因摘要(每周/每次提交后例行)。

用法:
  python tools/fetch_ladder.py --sub V28:56400000 --sub V28B:56400001
  python tools/fetch_ladder.py --sub V28:56400000 --download-replays   # 败局+平局+微弱胜局录像

输出:
  output/ladder/<name>_episodes.json   全量对局元数据
  output/ladder/<name>_losses.json     败局子集
  stdout                               W/T/L、场均分差、败因对手 TOP、最新 rating
"""
import argparse
import json
import subprocess
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "ladder"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sub", action="append", required=True,
                    help="name:submission_id,可重复")
    ap.add_argument("--download-replays", action="store_true",
                    help="下载败局+全部平局+20场最小分差胜局的录像到 output/ladder/replays/")
    ap.add_argument("--weak-win-sample", type=int, default=20)
    args = ap.parse_args()

    sys.stdout.reconfigure(encoding="utf-8")
    import kaggle  # noqa: F401  (认证副作用)
    api = kaggle.api
    api.authenticate()

    OUT.mkdir(parents=True, exist_ok=True)
    report_lines = []

    for spec in args.sub:
        name, _, sub_id = spec.partition(":")
        sub_id = int(sub_id)
        print(f"=== [{name}] submission {sub_id} ===")
        eps = api.competition_list_episodes(sub_id)
        episodes, losses = [], []
        wins = ties = errors = 0
        opp_loss_counter, opp_loss_margins = Counter(), defaultdict(list)
        latest_score = None

        for ep in eps:
            agents = getattr(ep, "agents", []) or []
            if len(agents) < 2:
                continue
            mine = next((a for a in agents if getattr(a, "submission_id", None) == sub_id), None)
            opp = next((a for a in agents if getattr(a, "submission_id", None) != sub_id), None)
            if not mine or not opp:
                continue
            if getattr(mine, "status", "UNKNOWN") == "ERROR":
                errors += 1
                continue
            my_r, opp_r = getattr(mine, "reward", None), getattr(opp, "reward", None)
            if my_r is None or opp_r is None:
                continue
            my_r, opp_r = int(my_r), int(opp_r)
            diff = my_r - opp_r
            info = {
                "sub_name": name, "sub_id": sub_id, "episode_id": ep.id,
                "create_time": str(ep.create_time), "seat": getattr(mine, "index", 0),
                "my_reward": my_r, "opp_reward": opp_r, "diff": diff,
                "my_score": getattr(mine, "score", None),
                "opp_score": getattr(opp, "score", None),
                "opp_team": str(getattr(opp, "team_name", "Unknown") or "Unknown"),
                "opp_sub_id": getattr(opp, "submission_id", None),
                "result": "WIN" if diff > 0 else ("LOSS" if diff < 0 else "TIE"),
            }
            episodes.append(info)
            if info["result"] == "WIN":
                wins += 1
                latest_score = info["my_score"]
            elif info["result"] == "LOSS":
                ties += 0
                losses.append(info)
                opp_loss_counter[info["opp_team"]] += 1
                opp_loss_margins[info["opp_team"]].append(diff)
            else:
                ties += 1
        if latest_score is None and episodes:
            latest_score = episodes[-1]["my_score"]

        valid = len(episodes)
        wr = wins / max(1, valid) * 100
        print(f"有效对局 {valid} (ERROR {errors}) | 胜 {wins} 平 {ties} 负 {len(losses)} "
              f"(胜率 {wr:.1f}%) | 最新 rating(score): {latest_score}")
        if losses:
            print("击败我方次数 TOP:")
            for team, cnt in opp_loss_counter.most_common(8):
                avg = sum(opp_loss_margins[team]) / len(opp_loss_margins[team])
                print(f"  {team:<40} x{cnt:<3} 场均落后 {avg:,.0f}")

        (OUT / f"{name}_episodes.json").write_text(
            json.dumps(episodes, ensure_ascii=False, indent=2), encoding="utf-8")
        (OUT / f"{name}_losses.json").write_text(
            json.dumps(losses, ensure_ascii=False, indent=2), encoding="utf-8")
        report_lines.append(
            f"| {name} ({sub_id}) | {valid} | {wins} | {ties} | {len(losses)} | "
            f"{wr:.1f}% | {latest_score} |")
        print(f"已保存 {OUT}/{name}_episodes.json 与 {name}_losses.json\n")

        if args.download_replays:
            replay_dir = OUT / "replays"
            replay_dir.mkdir(exist_ok=True)
            targets = {e["episode_id"] for e in losses} | {e["episode_id"] for e in episodes
                                                           if e["result"] == "TIE"}
            weak_wins = sorted((e for e in episodes if e["result"] == "WIN"),
                               key=lambda x: x["diff"])[:args.weak_win_sample]
            targets |= {e["episode_id"] for e in weak_wins}

            def dl(ep_id):
                tgt = replay_dir / f"episode-{ep_id}-replay.json"
                if tgt.exists() and tgt.stat().st_size > 1000:
                    return ep_id, True
                try:
                    subprocess.run(["kaggle", "competitions", "replay", str(ep_id), "-p",
                                    str(replay_dir)], capture_output=True, timeout=180)
                    return ep_id, tgt.exists() and tgt.stat().st_size > 1000
                except Exception:
                    return ep_id, False

            t0 = time.time()
            ok = 0
            with ThreadPoolExecutor(max_workers=8) as ex:
                for _, done in as_completed({ex.submit(dl, e): e for e in targets}):
                    ok += bool(done)
            print(f"录像下载: {ok}/{len(targets)} 成功 ({time.time()-t0:.0f}s) -> {replay_dir}")

    if report_lines:
        print("\n| 版本(sub) | 场次 | 胜 | 平 | 负 | 胜率 | 最新rating |")
        print("|---|---|---|---|---|---|---|")
        print("\n".join(report_lines))
        print("\n(回填 EXP/EXP_SUMMARY.md 时引用上表;rating 是唯一裁判,600.0 是初始值不是 LB)")


if __name__ == "__main__":
    main()
