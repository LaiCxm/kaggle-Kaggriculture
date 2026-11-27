import sys
import time
import importlib.util
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor

ROOT = Path('.').resolve()

def run_match(args):
    cand_path, opp_path, seed, a_seat = args
    from kaggle_environments import make

    spec_cand = importlib.util.spec_from_file_location('cand', str(cand_path))
    mod_cand = importlib.util.module_from_spec(spec_cand)
    spec_cand.loader.exec_module(mod_cand)

    spec_opp = importlib.util.spec_from_file_location('opp', str(opp_path))
    mod_opp = importlib.util.module_from_spec(spec_opp)
    spec_opp.loader.exec_module(mod_opp)

    agents = [mod_cand.agent, mod_opp.agent] if a_seat == 0 else [mod_opp.agent, mod_cand.agent]
    env = make('kaggriculture', configuration={'seed': seed, 'episodeSteps': 720})
    env.run(agents)

    r_cand = env.state[a_seat].reward
    r_opp = env.state[1 - a_seat].reward
    return seed, a_seat, r_cand, r_opp

if __name__ == '__main__':
    seeds = [
        42, 100, 687352103, 12345, 99999, 
        2024, 777, 8888, 31415, 271828,
        11111, 22222, 33333, 44444, 55555,
        66666, 77777, 88888, 99999, 10101,
        12121, 13131, 14141, 15151, 16161,
        17171, 18181, 19191, 20202, 21212
    ]

    cand_target = sys.argv[1] if len(sys.argv) > 1 else 'dist/main_r1.py'
    r1_path = ROOT / cand_target
    v24_path = ROOT / 'dist' / 'main_v24.py'
    v28_path = ROOT / 'dist' / 'main_v28.py'

    print('=' * 80)
    print(f'          HEAD-TO-HEAD: {cand_target} vs V24 (PARENT) & vs V28 (30 SEEDS)         ')
    print('=' * 80)

    with ProcessPoolExecutor(max_workers=6) as executor:
        for opp_label, opp_path in [('V24 (Clean Parent)', v24_path), ('V28 (Reigning Champ)', v28_path)]:
            tasks = []
            for s in seeds:
                for seat in (0, 1):
                    tasks.append((r1_path, opp_path, s, seat))

            results = list(executor.map(run_match, tasks))

            w, t, l = 0, 0, 0
            net_margin = 0
            for s, seat, r_r1, r_opp in results:
                diff = r_r1 - r_opp
                net_margin += diff
                if diff > 0:
                    w += 1
                elif diff == 0:
                    t += 1
                else:
                    l += 1

            avg_m = net_margin / len(results)
            wr = (w / len(results)) * 100
            print(f"R1 vs {opp_label:24s} | {w:2d}W {t:2d}T {l:2d}L ({wr:5.1f}%) | Avg Margin: {avg_m:+8.1f} | Net Margin: {net_margin:+9.0f}", flush=True)
