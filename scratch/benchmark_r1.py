import sys
import time
import importlib.util
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor

ROOT = Path('.').resolve()

OPPONENTS = [
    ('O1 (Wheat Dump)', ROOT / 'opponents' / 'O1_ladder_adversary_wheat_dump.py'),
    ('O2 (Wheat Clamp)', ROOT / 'opponents' / 'O2_ladder_adversary_wheat_clamp.py'),
    ('O3 (Tetsutani)', ROOT / 'opponents' / 'O3_community_tetsutani_adaptive.py'),
    ('O4 (Thomas Router)', ROOT / 'opponents' / 'O4_community_thomas_macro_router.py'),
    ('O5 (Boatlee RC5)', ROOT / 'opponents' / 'O5_community_boatlee_rc5.py'),
    ('O6 (Prvsiyan Frontier)', ROOT / 'opponents' / 'O6_community_prvsiyan_frontier.py'),
    ('O7 (Yhay Shoppair)', ROOT / 'opponents' / 'O7_archetype_v20_yhay_shoppair.py'),
    ('O8 (Municef Animal)', ROOT / 'opponents' / 'O8_archetype_v19_municef_multianimal.py'),
    ('O9 (Mosaic Yarn)', ROOT / 'opponents' / 'O9_archetype_v17_mosaic_yarn.py'),
    ('O10 (Standard V14)', ROOT / 'opponents' / 'O10_historical_v14_standard.py'),
    ('O11 (Baseline V16)', ROOT / 'opponents' / 'O11_historical_v16_baseline.py'),
    ('O12 (Pump 50)', ROOT / 'opponents' / 'O12_ladder_adversary_wheat_pump50.py'),
    ('O12b (Extreme Pump 80)', ROOT / 'opponents' / 'O12b_ladder_adversary_extreme_pump80.py'),
    ('O13 (Midgame Dump)', ROOT / 'opponents' / 'O13_ladder_adversary_midgame_dump.py'),
    ('O14 (28-Sheep Yarn)', ROOT / 'opponents' / 'O14_ladder_adversary_extreme_28sheep_yarn.py'),
    ('O15 (Late Livestock Expansion)', ROOT / 'opponents' / 'O15_ladder_adversary_late_livestock_expansion.py')
]

SEEDS = [42, 100, 687352103]

def run_match(args):
    cand_path, opp_path, seed, a_seat = args
    from kaggle_environments import make

    spec_c = importlib.util.spec_from_file_location(f'cand_{seed}_{a_seat}', str(cand_path))
    mod_c = importlib.util.module_from_spec(spec_c)
    spec_c.loader.exec_module(mod_c)

    spec_o = importlib.util.spec_from_file_location(f'opp_{seed}_{a_seat}', str(opp_path))
    mod_o = importlib.util.module_from_spec(spec_o)
    spec_o.loader.exec_module(mod_o)

    agents = [mod_c.agent, mod_o.agent] if a_seat == 0 else [mod_o.agent, mod_c.agent]
    env = make('kaggriculture', configuration={'seed': seed, 'episodeSteps': 720})
    env.run(agents)

    r_cand = env.state[a_seat].reward
    r_opp = env.state[1 - a_seat].reward
    return r_cand, r_opp

if __name__ == '__main__':
    cand_target = sys.argv[1] if len(sys.argv) > 1 else 'dist/main_r1.py'
    r1_path = ROOT / cand_target
    
    print('=' * 80)
    print(f'           VALIDATION BENCHMARK: {cand_target} (16 OPPONENTS, O1~O15)          ')
    print('=' * 80)
    
    total_wins = 0
    total_ties = 0
    total_losses = 0
    total_net = 0
    t0 = time.time()
    
    with ProcessPoolExecutor(max_workers=6) as executor:
        for name, path in OPPONENTS:
            tasks = []
            for s in SEEDS:
                for seat in (0, 1):
                    tasks.append((r1_path, path, s, seat))
            
            t_start = time.time()
            results = list(executor.map(run_match, tasks))
            elapsed = time.time() - t_start
            
            w, t, l = 0, 0, 0
            net = 0
            for r_c, r_o in results:
                diff = r_c - r_o
                net += diff
                if diff > 0: w += 1
                elif diff == 0: t += 1
                else: l += 1
            
            total_wins += w
            total_ties += t
            total_losses += l
            total_net += net
            
            avg_m = net / len(results)
            status = '[PASS [WIN]]' if l == 0 else '[FAIL]'
            print(f"{status:12s} {name:32s} | {w}W {t}T {l}L | Avg Margin: {avg_m:+8.0f} | Net: {net:+8.0f} | Time: {elapsed:4.1f}s", flush=True)

    total_time = time.time() - t0
    wr = (total_wins / (total_wins + total_ties + total_losses)) * 100
    print('=' * 80)
    print(f"R1 BENCHMARK SUMMARY: {total_wins}W / {total_ties}T / {total_losses}L ({wr:.1f}%) | Net Margin: {total_net:+0.0f}")
    print(f"Total Time: {total_time:.1f}s")
    print('=' * 80)
