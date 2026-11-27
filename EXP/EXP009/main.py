"""Kaggriculture v6 agent: wave-zone scheduler + strategy library + lookahead sim.

v6 = v5 + execution-layer rewrite (the breakthrough):
  - Wave-zone scheduler: tasks split into 3 waves (wave1 water/feed/urgent
    harvest -> wave2 harvest/plant/collect -> wave3 dig/care). Within each
    wave, tasks are clustered to the nearest unit (load-balanced) and ordered
    by nearest-neighbor walking path. Units follow their queue, so walking is
    minimal and critical tasks always run first. This fixed late harvesting
    (melon cash arrived 3-4 days late) and under-collection of milk/wool/fert.
  - Melons ALL planted day0-2 (ripe day10-12 -> early cash), berry mass from
    day6 on NE (scale adapts to unlocked berry shops), herd 8 cows day5+,
    late wheat.
  - Strategy library + season-level simulator (official price function, town
    demand, opponent flood, shed capacity, feed/escape, labor) picks the best
    strategy every day.

Results (local): vs v4 100% (40/40, +22.4k), vs v5 100% (80/80, +17.9k),
self-play mean 43k (v5: 31k). 180/180 vs builtins, mean ~56k.
"""
import math
from collections import defaultdict

CROPS = {
    "WHEAT":      {"seed": 10, "first": 2,  "maxday": 4,  "interval": 0, "max_yield": 6, "occ": 5,  "units": 4.0},
    "CARROT":     {"seed": 20, "first": 2,  "maxday": 3,  "interval": 0, "max_yield": 4, "occ": 4,  "units": 3.0},
    "TOMATO":     {"seed": 50, "first": 8,  "maxday": 11, "interval": 1, "max_yield": 4, "occ": 12, "units": 4.0},
    "STRAWBERRY": {"seed": 100, "first": 10, "maxday": 16, "interval": 2, "max_yield": 4, "occ": 17, "units": 4.0},
    "MELON":      {"seed": 80, "first": 10, "maxday": 12, "interval": 0, "max_yield": 6, "occ": 11, "units": 6.0},
}
ANIMALS = {
    "GOOSE": {"cost": 300, "build": "BUILD_COOP", "structure": "COOP", "product": "EGG", "interval": 1, "first": 4, "max_held": 4},
    "COW":   {"cost": 400, "build": "BUILD_PASTURE", "structure": "PASTURE", "product": "MILK", "interval": 2, "first": 8, "max_held": 6},
    "SHEEP": {"cost": 500, "build": "BUILD_PASTURE", "structure": "PASTURE", "product": "WOOL", "interval": 3, "first": 6, "max_held": 6},
}
PRODUCTS = ["WHEAT", "CARROT", "TOMATO", "STRAWBERRY", "MELON", "EGG", "MILK", "WOOL", "FERTILIZER"]
ANIMAL_ITEMS = ("GOOSE", "COW", "SHEEP")
I0 = 10000

MARKET = {
    "WHEAT":      {"base": 25,  "T": 400, "bf": "sqrt",   "bt": 0.80, "af": "log",    "at": 0.20},
    "CARROT":     {"base": 35,  "T": 450, "bf": "log",    "bt": 0.20, "af": "sqrt",   "at": 0.70},
    "TOMATO":     {"base": 60,  "T": 200, "bf": "linear", "bt": 0.40, "af": "sqrt",   "at": 0.60},
    "STRAWBERRY": {"base": 120, "T": 100, "bf": "sqrt",   "bt": 0.70, "af": "linear", "at": 1.60},
    "MELON":      {"base": 250, "T": 300, "bf": "log",    "bt": 0.20, "af": "sq",     "at": 3.60},
    "EGG":        {"base": 50,  "T": 332, "bf": "linear", "bt": 0.40, "af": "log",    "at": 0.20},
    "MILK":       {"base": 160, "T": 122, "bf": "sqrt",   "bt": 0.60, "af": "linear", "at": 1.60},
    "WOOL":       {"base": 200, "T": 105, "bf": "log",    "bt": 0.20, "af": "sq",     "at": 3.20},
    "FERTILIZER": {"base": 100, "T": 200, "bf": "linear", "bt": 0.40, "af": "linear", "at": 0.40},
}
SHOPS = {
    "BAKERY": {"EGG": 1, "WHEAT": 1},
    "PIZZA_SHOP": {"MILK": 1, "TOMATO": 1, "WHEAT": 1},
    "BRUNCH_SPOT": {"EGG": 1, "WHEAT": 1, "STRAWBERRY": 1},
    "YARN_STORE": {"WOOL": 2},
    "ICE_CREAM_SHOP": {"STRAWBERRY": 1, "MILK": 1, "WHEAT": 1},
    "PET_CAFE": {"CARROT": 2},
    "SMOOTHIE_SHOP": {"STRAWBERRY": 1, "MILK": 1},
    "FARMERS_MARKET": {"WHEAT": 1, "CARROT": 1, "TOMATO": 1, "STRAWBERRY": 1},
}
SHOP_LIST = list(SHOPS.keys())
LAND_PRICES = [1000, 2000, 4000]
FIB = [1, 1]
while len(FIB) < 40:
    FIB.append(FIB[-1] + FIB[-2])

TOTAL_DAYS = 30
TURNS_PER_DAY = 24
HALF = 5
SHED_CELLS = [(4, 4), (5, 4), (4, 5), (5, 5)]
SHED_SET = set(SHED_CELLS)
LABOR_PER_UNIT = 8
# Real-world execution discounts: one-shot crops execute reliably, ongoing
# crops need daily care that our queue often fails to deliver fully.
SIM_DISCOUNT = {
    "MELON": 0.80, "WHEAT": 0.75, "CARROT": 0.70,
    "STRAWBERRY": 0.55, "TOMATO": 0.45,
    "EGG": 0.65, "MILK": 0.70, "WOOL": 0.70, "FERTILIZER": 0.70,
}

CROP_LATEST = {"WHEAT": 28, "CARROT": 25, "TOMATO": 16, "STRAWBERRY": 12, "MELON": 14}
CROP_EARLIEST = {"TOMATO": 9, "STRAWBERRY": 3}


def _shape(func, x):
    x = max(0.0, x)
    if func == "linear":
        return x
    if func == "sq":
        return x * x
    if func == "sqrt":
        return math.sqrt(x)
    if func == "log":
        return math.log(1.0 + x)
    if func == "log10":
        return math.log10(1.0 + x)
    return x


def price(product, inventory):
    p = MARKET[product]
    base, T = p["base"], p["T"]
    if inventory < I0:
        f = p["bf"]
        price_ = base + (p["bt"] * base / _shape(f, T)) * _shape(f, I0 - inventory)
    else:
        f = p["af"]
        price_ = base - (p["at"] * base / _shape(f, T)) * _shape(f, inventory - I0)
    return max(1, int(round(price_)))


def sell_revenue(product, inventory, qty):
    rev = 0
    for _ in range(int(qty)):
        p = price(product, inventory)
        rev += p
        if p > 1:
            inventory += 1
    return rev


def buy_cost(product, inventory, qty):
    cost = 0
    for _ in range(int(qty)):
        inventory -= 1
        cost += price(product, inventory)
    return cost


def _count_animals(me, private):
    n = 0
    for row in me.get("tiles") or []:
        for t in row:
            if isinstance(t, dict) and t.get("animal"):
                n += 1
    shed = private.get("shed") or {}
    invs = private.get("inventories") or []
    for a in ANIMAL_ITEMS:
        n += int(shed.get(a, 0))
        for iv in invs:
            n += int((iv or {}).get(a, 0))
    return n


def _animal_counts(me, private):
    cows = sheep = geese = 0
    for row in me.get("tiles") or []:
        for t in row:
            if isinstance(t, dict) and t.get("animal"):
                if t["animal"] == "COW":
                    cows += 1
                elif t["animal"] == "SHEEP":
                    sheep += 1
                else:
                    geese += 1
    shed = private.get("shed") or {}
    invs = private.get("inventories") or []
    cows += int(shed.get("COW", 0)) + sum(int((iv or {}).get("COW", 0)) for iv in invs)
    sheep += int(shed.get("SHEEP", 0)) + sum(int((iv or {}).get("SHEEP", 0)) for iv in invs)
    geese += int(shed.get("GOOSE", 0)) + sum(int((iv or {}).get("GOOSE", 0)) for iv in invs)
    return cows, sheep, geese


def _count_structures(me, kind):
    n = 0
    for row in me.get("tiles") or []:
        for t in row:
            if isinstance(t, dict) and t.get("kind") == kind:
                n += 1
    return n


def _shed_dict(private):
    return {str(k): int(v or 0) for k, v in (private.get("shed") or {}).items()}


def _free_cells(me):
    tiles = me.get("tiles") or []
    cells = []
    for y in range(len(tiles)):
        for x in range(len(tiles[y])):
            if tiles[y][x] is None:
                cells.append((x, y))
    cells.sort(key=lambda c: abs(c[0] - HALF) + abs(c[1] - HALF))
    return cells


def _crop_remaining_units(t, day):
    c = t.get("crop")
    s = CROPS.get(c)
    if not s:
        return 0.0, c
    age = day - t.get("planted_day", day)
    if s["interval"] == 0:
        if age >= s["maxday"] + 1:
            return 0.0, c
        return float(s["units"]), c
    yields = s["max_yield"] - max(0, age - s["first"]) // s["interval"] - (1 if age >= s["first"] else 0)
    return max(0.0, float(yields)), c


def _flood(farm, day):
    out = {p: 0.0 for p in PRODUCTS}
    days_left = TOTAL_DAYS - day
    for row in farm.get("tiles") or []:
        for t in row:
            if not isinstance(t, dict):
                continue
            if t.get("kind") == "PLANT":
                u, c = _crop_remaining_units(t, day)
                out[c] = out.get(c, 0.0) + u
            elif t.get("animal"):
                a = ANIMALS[t["animal"]]
                out[a["product"]] = out.get(a["product"], 0.0) + max(0.0, days_left / float(a["interval"]))
                out["FERTILIZER"] = out.get("FERTILIZER", 0.0) + max(0.0, float(days_left))
    return out


def _town_drain(shops, day):
    drain = {p: 1.0 for p in PRODUCTS if p != "FERTILIZER"}
    ticks = TURNS_PER_DAY / 4.0
    for s in shops or []:
        for p, q in SHOPS.get(str(s).strip().upper().replace(" ", "_").replace("-", "_"), {}).items():
            drain[p] = drain.get(p, 0.0) + ticks * q
    return drain


def _avg_shop_drain():
    acc = defaultdict(float)
    ticks = TURNS_PER_DAY / 4.0
    for s in SHOP_LIST:
        for p, q in SHOPS[s].items():
            acc[p] += ticks * q
    return {p: acc[p] / len(SHOP_LIST) for p in acc}


# ============================================================================
# Day-level economy simulator
# ============================================================================

class Sim:
    __slots__ = ("money", "fields", "animals", "shed", "seeds", "market_inv",
                 "unlocked", "hands", "day")

    def __init__(self, state):
        self.money = state["money"]
        self.fields = [list(f) for f in state["fields"]]
        self.animals = dict(state["animals"])
        self.shed = dict(state["shed"])
        self.seeds = dict(state["seeds"])
        self.market_inv = dict(state["market_inv"])
        self.unlocked = state["unlocked"]
        self.hands = state["hands"]
        self.day = state["day"]


def _land_capacity(unlocked):
    return 25 + 25 * unlocked


def simulate_plan(state, plan):
    """Run plan from state['day'] to season end; return final money."""
    sim = Sim(state)
    day = sim.day
    avg_drain = _avg_shop_drain()
    if day == 0:
        blitz = [("BUY_PRODUCT", "WHEAT", 11), ("HIRE", None, 1), ("HIRE", None, 1),
                 ("HIRE", None, 1), ("HIRE", None, 1), ("BUY_ANIMAL", "COW", 1),
                 ("BUY_ANIMAL", "SHEEP", 4), ("BUY_SEED", "WHEAT", 5),
                 ("BUY_SEED", "MELON", 5)]
        hires0 = 0
        for op, item, qty in blitz:
            if op == "HIRE":
                c = FIB[min(hires0, len(FIB) - 1)]
                if sim.money >= c:
                    sim.money -= c
                    sim.hands += 1
                    hires0 += 1
                continue
            if op == "BUY_PRODUCT":
                c = buy_cost("WHEAT", sim.market_inv["WHEAT"], qty)
                if sim.money >= c:
                    sim.money -= c
                    sim.shed["WHEAT"] = sim.shed.get("WHEAT", 0) + qty
            elif op == "BUY_ANIMAL":
                c = ANIMALS[item]["cost"] * qty
                if sim.money >= c:
                    sim.money -= c
                    sim.animals[item] = sim.animals.get(item, 0) + qty
            elif op == "BUY_SEED":
                c = CROPS[item]["seed"] * qty
                if sim.money >= c:
                    sim.money -= c
                    sim.seeds[item] = sim.seeds.get(item, 0) + qty
    for d in range(day, TOTAL_DAYS):
        drain = _town_drain(state["shops"], d)
        for p in drain:
            drain[p] += avg_drain.get(p, 0.0) * (TOTAL_DAYS - d) / max(1, TOTAL_DAYS - day)
        # labor: units * LABOR_PER_UNIT tasks/day
        labor = (1 + sim.hands) * LABOR_PER_UNIT
        used = 0.0
        harvest = defaultdict(float)
        # field production (assume perfect watering)
        for f in sim.fields:
            crop, pday = f
            if pday < 0:
                continue
            s = CROPS[crop]
            age = d - pday
            if s["interval"] == 0:
                if age == s["maxday"]:
                    harvest[crop] += s["units"]
                    f[1] = -1
                    used += 1
                elif age > s["maxday"] + 3:
                    f[1] = -1
            else:
                if age >= s["first"] and (age - s["first"]) % s["interval"] == 0 \
                        and (age - s["first"]) // s["interval"] < s["max_yield"]:
                    harvest[crop] += 1
                    used += 1
        # animals (fed + cared, assume feed available)
        n_animals = sum(sim.animals.values())
        for a, n in sim.animals.items():
            spec = ANIMALS[a]
            harvest[spec["product"]] += n / spec["interval"]
            harvest["FERTILIZER"] += n
            used += n * 2.5
        # harvest -> shed first (cap 100, overflow lost like the real game)
        for p, qty in list(harvest.items()):
            room = 100 - sum(sim.shed.values())
            take = min(qty, max(0, room))
            if take > 0:
                sim.shed[p] = sim.shed.get(p, 0) + take
        # sell everything in shed
        for p in list(sim.shed.keys()):
            qty = sim.shed[p]
            if qty <= 0 or p not in sim.market_inv:
                continue
            sim.money += sell_revenue(p, sim.market_inv[p], qty) * SIM_DISCOUNT.get(p, 0.7)
            if price(p, sim.market_inv[p]) > 1:
                sim.market_inv[p] += qty
            sim.shed[p] = sim.shed.get(p, 0) - qty
            if sim.shed[p] <= 0:
                del sim.shed[p]
        # town + opponent drain
        for p in sim.market_inv:
            sim.market_inv[p] = max(0, sim.market_inv[p] - drain.get(p, 0.0) - state["opp_daily"].get(p, 0.0))
        # feed cost per animal per day; if unaffordable, animals escape
        if n_animals > 0:
            feed_cost = n_animals * price("WHEAT", sim.market_inv["WHEAT"])
            if sim.money >= feed_cost:
                sim.money -= feed_cost
            else:
                lost = max(1, n_animals // 3)
                for a in ("COW", "SHEEP", "GOOSE"):
                    if sim.animals.get(a, 0) > 0:
                        drop = min(sim.animals[a], lost)
                        sim.animals[a] -= drop
                        lost -= drop
                        if lost <= 0:
                            break
                sim.money = max(0.0, sim.money - feed_cost * 0.3)
        # hire toward target
        if sim.hands < plan["hire"]:
            while sim.hands < plan["hire"]:
                c = FIB[min(sim.hands, len(FIB) - 1)]
                if sim.money >= c:
                    sim.money -= c
                    sim.hands += 1
                else:
                    break
            labor = (1 + sim.hands) * LABOR_PER_UNIT
        # buy animals toward target
        for a, key in (("COW", "cow"), ("SHEEP", "sheep"), ("GOOSE", "goose")):
            if sim.animals.get(a, 0) < plan[key]:
                c = ANIMALS[a]["cost"]
                if sim.money >= c + 200:
                    sim.money -= c
                    sim.animals[a] = sim.animals.get(a, 0) + 1
                    used += 1.5
        # buy land
        cap = _land_capacity(sim.unlocked)
        tiles = len([f for f in sim.fields if f[1] >= 0]) + sum(sim.animals.values())
        if sim.unlocked < plan["land"] and tiles > cap - 8:
            c = LAND_PRICES[sim.unlocked]
            if sim.money >= c + 200:
                sim.money -= c
                sim.unlocked += 1
                cap = _land_capacity(sim.unlocked)
        # plant per quota
        free = cap - tiles
        if free > 0:
            for crop, quota in plan["plant"].items():
                if quota <= 0 or free <= 0:
                    continue
                s = CROPS[crop]
                if d > CROP_LATEST.get(crop, 30) or d < CROP_EARLIEST.get(crop, 0):
                    continue
                if s["first"] + 1 >= TOTAL_DAYS - d:
                    continue
                n = min(quota, free, max(0, int(sim.seeds.get(crop, 0))))
                if n <= 0:
                    continue
                # labor gate: planting competes with watering/harvesting
                room = max(0, labor - used)
                n = min(n, int(room))
                if n <= 0:
                    continue
                sim.fields.append([crop, d])
                sim.seeds[crop] -= n
                free -= n
                used += n
        # buy seeds for tomorrow per quota
        for crop, quota in plan["plant"].items():
            if quota <= 0:
                continue
            need = quota - sim.seeds.get(crop, 0)
            if need > 0 and sim.money >= need * CROPS[crop]["seed"]:
                sim.money -= need * CROPS[crop]["seed"]
                sim.seeds[crop] = sim.seeds.get(crop, 0) + need
        # buy cheap wheat seeds when cheap
        if sim.seeds.get("WHEAT", 0) < 6 and sim.money >= 60:
            sim.money -= 60
            sim.seeds["WHEAT"] = sim.seeds.get("WHEAT", 0) + 6
    # terminal: sell leftover shed
    for p, qty in sim.shed.items():
        if qty > 0 and p in sim.market_inv:
            sim.money += sell_revenue(p, sim.market_inv[p], qty)
    return sim.money


# ============================================================================
# Plan enumeration
# ============================================================================

def base_quota(tile_counts, day, n_units):
    """Generate a daily planting quota from the scoring model (v4 style)."""
    quota = {}
    free = 30 - sum(tile_counts.values())
    if day >= TOTAL_DAYS - 2 or free <= 0:
        return quota
    my_pipe = {}
    for c in CROPS:
        my_pipe[c] = tile_counts.get(c, 0) * CROPS[c]["units"]
    days_left = TOTAL_DAYS - day
    candidates = []
    for c, s in CROPS.items():
        if day > CROP_LATEST.get(c, 30) or day < CROP_EARLIEST.get(c, 0):
            continue
        if days_left <= s["first"] + 1:
            continue
        if s["interval"] == 0:
            rate = s["units"] / max(1, min(days_left, s["maxday"] + 2))
        else:
            horizon = min(days_left, 14)
            units = min(s["max_yield"], max(0, (horizon - s["first"]) // s["interval"] + 1))
            rate = units / max(1, horizon)
        candidates.append((rate, c))
    candidates.sort(reverse=True)
    quota = {c: 0 for c in CROPS}
    remaining = min(free, 6)
    for rate, c in candidates:
        if remaining <= 0:
            break
        n = min(remaining, 2)
        quota[c] += n
        remaining -= n
    return quota


# ============================================================================
# Season strategies: full-season templates, simulator picks one, executor runs it
# ============================================================================

def _quota(melon=0, wheat=0, berry=0, carrot=0, tomato=0):
    return {"MELON": melon, "WHEAT": wheat, "STRAWBERRY": berry, "CARROT": carrot,
            "TOMATO": tomato}


def _hire_curve(day, peak=14):
    if day == 0:
        return 4
    if day < 7:
        return 6
    if day < 10:
        return 8
    if day < 16:
        return peak
    return 10


def strat_melon(day, shops, opp_daily=None):
    """v4-proven melon flow: melon waves + 8 cows + late wheat."""
    if day <= 5:
        plant = _quota(melon=2, wheat=1)
    elif day <= 13:
        plant = _quota(melon=2, wheat=1)
    elif day <= 21:
        plant = _quota(melon=1, wheat=2)
    else:
        plant = _quota(wheat=3)
    return {"plant": plant, "cow": 8, "sheep": 4, "goose": 0,
            "hire": _hire_curve(day), "land": 2}


def strat_berry(day, shops, opp_daily=None):
    """176k-episode flow: melon wave + strawberry ramp + 8 cows + late wheat."""
    if day <= 5:
        plant = _quota(melon=1, wheat=1, berry=1)
    elif day <= 12:
        plant = _quota(melon=1, wheat=1, berry=3)
    elif day <= 21:
        plant = _quota(melon=1, wheat=2, berry=1)
    else:
        plant = _quota(wheat=3)
    return {"plant": plant, "cow": 8, "sheep": 4, "goose": 0,
            "hire": _hire_curve(day), "land": 2}


def strat_wheat(day, shops, opp_daily=None):
    """Wheat-heavy flow: quick turnover, absorbs glut, fewer animals."""
    if day <= 8:
        plant = _quota(melon=1, wheat=2)
    elif day <= 21:
        plant = _quota(wheat=3)
    else:
        plant = _quota(wheat=4)
    return {"plant": plant, "cow": 4, "sheep": 4, "goose": 0,
            "hire": _hire_curve(day, peak=10), "land": 1}


def strat_balanced(day):
    """Middle ground: melon + wheat + berries, moderate herd."""
    if day <= 5:
        plant = _quota(melon=1, wheat=1, berry=1)
    elif day <= 13:
        plant = _quota(melon=1, wheat=1, berry=2)
    elif day <= 21:
        plant = _quota(melon=1, wheat=2, berry=1)
    else:
        plant = _quota(wheat=3)
    return {"plant": plant, "cow": 6, "sheep": 4, "goose": 0,
            "hire": _hire_curve(day, peak=12), "land": 2}


BERRY_SHOPS = ("BRUNCH_SPOT", "ICE_CREAM_SHOP", "SMOOTHIE_SHOP", "FARMERS_MARKET")


def strat_quattro(day, shops, opp_daily=None):
    """Top-template (95-116k champion, 2026-08-16): melon 20 (capital engine,
    planted day0-2 + day6-8 wave), strawberry 34 (main mid), wheat 33 (late
    mass, sells 1100+), herd 10 cows / 4 sheep."""
    if day <= 2:
        plant = _quota(melon=6, wheat=2)
    elif day <= 5:
        plant = _quota(wheat=1, berry=2)
    elif day <= 8:
        plant = _quota(melon=2, berry=2)
    elif day <= 9:
        plant = _quota(berry=4)
    elif day <= 12:
        plant = _quota(wheat=2, berry=6)
    elif day <= 15:
        plant = _quota(wheat=3, berry=4)
    elif day <= 19:
        plant = _quota(wheat=3, berry=2)
    else:
        plant = _quota(wheat=4)
    return {"plant": plant, "cow": 10, "sheep": 4, "goose": 0,
            "hire": _hire_curve(day), "land": 2}


STRATEGIES = [strat_quattro]
STRAT_NAMES = ["top"]


def decide(obs, me, private, day):
    """Pick the best season strategy for today via lookahead simulation."""
    key = (obs["player"], day)
    if key in DECISION_CACHE:
        return DECISION_CACHE[key]
    state = build_state(obs, me, private, day)
    best, best_score = None, -1e18
    for s, name in zip(STRATEGIES, STRAT_NAMES):
        score = simulate_plan(state, s(day, state["shops"], state.get("opp_daily")))
        if score > best_score:
            best, best_score = name, score
    DECISION_CACHE[key] = (best, best_score)
    return best, best_score


# ============================================================================
# Observation helpers / state snapshot
# ============================================================================

def build_state(obs, me, private, day):
    fields = []
    for row in me.get("tiles") or []:
        for t in row:
            if isinstance(t, dict) and t.get("kind") == "PLANT":
                fields.append([t["crop"], t.get("planted_day", day)])
    cows, sheep, geese = _animal_counts(me, private)
    market_inv = (obs.get("market") or {}).get("inventory") or {}
    shed = _shed_dict(private)
    seeds = {k: int(v) for k, v in (private.get("seeds") or {}).items()}
    opp = obs["farms"][1 - obs["player"]]
    opp_flood = _flood(opp, day)
    opp_daily = {}
    for p, v in opp_flood.items():
        if v > 0:
            opp_daily[p] = v / max(1, TOTAL_DAYS - day)
    return {
        "money": me.get("money", 0),
        "fields": fields,
        "animals": {"COW": cows, "SHEEP": sheep, "GOOSE": geese},
        "shed": shed,
        "seeds": seeds,
        "market_inv": {p: market_inv.get(p, I0) for p in PRODUCTS},
        "unlocked": len(me.get("unlocked_quadrants") or ["NW"]) - 1,
        "hands": len(me.get("hands") or []),
        "day": day,
        "shops": (obs.get("town") or {}).get("unlocked_shops") or [],
        "opp_daily": opp_daily,
    }


DECISION_CACHE = {}


# ============================================================================
# Execution: tasks, queues, market orders
# ============================================================================

def scan(me, day, private):
    tasks = {"water": [], "feed": [], "harvest_urgent": [], "harvest": [],
             "harvest_animal": [], "collect": [], "care": [], "weeds": [],
             "fertilize": [], "place": []}
    for y, row in enumerate(me.get("tiles") or []):
        for x, t in enumerate(row):
            if not isinstance(t, dict):
                continue
            k = t.get("kind")
            if k == "PLANT":
                c = t.get("crop")
                s = CROPS.get(c)
                if not s:
                    continue
                age = day - t.get("planted_day", day)
                if not t.get("watered_today") and age < TOTAL_DAYS:
                    pr = 130 if t.get("consecutive_unwatered", 0) >= 1 else 124
                    if s["interval"] == 0 and s["maxday"] // 2 <= age <= s["maxday"]:
                        pr += 8
                    tasks["water"].append(((x, y), pr))
                if t.get("yield_units", 0) > 0 and age >= s["first"]:
                    if s["interval"] == 0:
                        if age >= s["maxday"]:
                            tasks["harvest_urgent"].append((x, y))
                        elif age >= s["maxday"] - 1:
                            tasks["harvest"].append(((x, y), 110))
                        else:
                            tasks["harvest"].append(((x, y), 78))
                    else:
                        tasks["harvest"].append(((x, y), 78))
            elif k == "WEED":
                tasks["weeds"].append((x, y))
            elif k in ("COOP", "PASTURE"):
                if t.get("animal"):
                    if not t.get("fed_today"):
                        pr = 118 if t.get("consecutive_unfed", 0) >= 1 else 116
                        tasks["feed"].append(((x, y), pr))
                    if t.get("yield_units", 0) >= ANIMALS[t["animal"]]["max_held"]:
                        tasks["harvest_urgent"].append((x, y))
                    elif t.get("yield_units", 0) > 0:
                        tasks["harvest_animal"].append((x, y))
                    if t.get("fertilizer_available"):
                        tasks["collect"].append(((x, y), 76))
                    if t.get("fed_today") and not t.get("cared_today"):
                        tasks["care"].append(((x, y), 66))
                else:
                    tasks["place"].append(((x, y), t.get("kind")))
    return tasks


def _step_toward(pos, target):
    x, y = pos
    tx, ty = target
    dx, dy = tx - x, ty - y
    if dx == 0 and dy == 0:
        return None
    if abs(dx) >= abs(dy):
        return "EAST" if dx > 0 else "WEST"
    return "SOUTH" if dy > 0 else "NORTH"


def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


QUEUES = {}
ROUTES = {}
CELL_TASKS = {}


def _zone_order(unit_pos, tasks):
    """Order tasks by nearest-neighbor walk from the unit position."""
    ordered = []
    remaining = list(tasks)
    cur = unit_pos
    while remaining:
        idx = min(range(len(remaining)), key=lambda i: manhattan(cur, remaining[i][0]))
        t = remaining.pop(idx)
        ordered.append(t)
        cur = t[0]
    return ordered


def _build_routes(player, positions, tasks):
    """Route-table executor: merge all tasks by cell, assign each cell to the
    nearest unit (load-balanced, high-priority cells first), order each unit's
    cells into a nearest-neighbor walking route. A unit walks its route once
    and executes every task on a cell when it passes through (no wave
    round-trips, no return trips)."""
    key = "r%d" % player
    cell_tasks = {}
    for cell, pr, op in tasks:
        cell_tasks.setdefault(tuple(cell), []).append((pr, op))
    for c, lst in cell_tasks.items():
        lst.sort(key=lambda t: -t[0])
    assign = {i: [] for i in range(len(positions))}
    for cell in sorted(cell_tasks.keys(), key=lambda c: -max(pr for pr, _ in cell_tasks[c])):
        best_u, best_d = None, 10 ** 9
        for i in range(len(positions)):
            d = manhattan(positions[i], cell) + 2 * len(assign[i])
            if d < best_d:
                best_u, best_d = i, d
        assign[best_u].append(cell)
    routes = {}
    for i in range(len(positions)):
        ordered = _zone_order(positions[i], [(c, 0, None) for c in assign[i]])
        routes[i] = [c for c, _p, _o in ordered]
    ROUTES[key] = routes
    CELL_TASKS[key] = cell_tasks


def _refill_routes(player, positions, tasks):
    key = "r%d" % player
    if key not in ROUTES:
        _build_routes(player, positions, tasks)
        return
    have = set()
    for cells in ROUTES[key].values():
        for c in cells:
            have.add(tuple(c))
    for cell, pr, op in tasks:
        if tuple(cell) in have:
            continue
        best_u, best_d = None, 10 ** 9
        for i in range(len(positions)):
            d = manhattan(positions[i], cell) + 2 * len(ROUTES[key][i])
            if d < best_d:
                best_u, best_d = i, d
        ROUTES[key][best_u].append(tuple(cell))
        CELL_TASKS[key].setdefault(tuple(cell), []).append((pr, op))
        CELL_TASKS[key][tuple(cell)].sort(key=lambda t: -t[0])


def _shed_nearest(pos):
    return min(SHED_CELLS, key=lambda c: manhattan(pos, c))


def _unit_op(pos, task, private, unit_idx):
    invs = private.get("inventories") or []
    inv = invs[unit_idx] if unit_idx < len(invs) else {}
    cell = tuple(task[0])
    op_list = list(task[2]) if len(task) > 2 else list(task[1])
    op = op_list[0]
    if op == "FEED":
        if int(inv.get("WHEAT", 0)) > 0:
            if pos == cell:
                return ["FEED"]
            m = _step_toward(pos, cell)
            return [m] if m else ["FEED"]
        if pos in SHED_SET:
            n = int((private.get("shed") or {}).get("WHEAT", 0))
            return ["PICKUP", "WHEAT", 1] if n > 0 else ["PASS"]
        m = _step_toward(pos, _shed_nearest(pos))
        return [m] if m else ["PASS"]
    if op == "PLACE":
        animal = op_list[1]
        if int(inv.get(animal, 0)) > 0:
            if pos == cell:
                return ["PLACE", animal]
            m = _step_toward(pos, cell)
            return [m] if m else ["PLACE", animal]
        if pos in SHED_SET:
            n = int((private.get("shed") or {}).get(animal, 0))
            return ["PICKUP", animal, 1] if n > 0 else ["PASS"]
        m = _step_toward(pos, _shed_nearest(pos))
        return [m] if m else ["PASS"]
    if pos == cell:
        return op_list
    m = _step_toward(pos, cell)
    return [m] if m else op_list


def _land_cost(me):
    n = len(me.get("unlocked_quadrants") or ["NW"]) - 1
    return LAND_PRICES[n] if n < len(LAND_PRICES) else 999999


def market_orders(obs, me, private, day, hour, plan):
    shed = _shed_dict(private)
    seeds = private.get("seeds") or {}
    animals = _count_animals(me, private)
    cows, sheep, geese = _animal_counts(me, private)
    free_cells = _free_cells(me)
    orders = []
    sells = []
    opp = obs["farms"][1 - obs["player"]]
    opp_flood = _flood(opp, day)
    for p in ["FERTILIZER", "WOOL", "MILK", "STRAWBERRY", "MELON", "EGG", "TOMATO", "CARROT", "WHEAT"]:
        n = int(shed.get(p, 0))
        if p == "WHEAT":
            n = max(0, n - animals - 4)
        if n > 0:
            sells.append(["SELL", p, n])
    sells.sort(key=lambda o: (opp_flood.get(o[1], 0.0), o[1] == "MELON"), reverse=True)
    orders = sells
    money_l = money = me.get("money", 0)
    market_inv = (obs.get("market") or {}).get("inventory") or {}
    for o in orders:
        if o[0] == "SELL" and len(o) > 2:
            money_l += sell_revenue(o[1], market_inv.get(o[1], I0), o[2])

    if day >= 1 and hour <= 1 and int(shed.get("WHEAT", 0)) < animals and animals > 0:
        need = min(11, animals - int(shed.get("WHEAT", 0)))
        for batch in (need, 5, 2, 1):
            c = buy_cost("WHEAT", (obs.get("market") or {}).get("inventory", {}).get("WHEAT", I0), batch)
            if len(orders) < 10 and money >= c:
                orders.append(["BUY_PRODUCT", "WHEAT", batch])
                money -= c
                break

    if hour <= 1 and day < TOTAL_DAYS - 1:
        target = plan["hire"] if day >= 1 else 4
        hires = int(me.get("hires_today", 0))
        while hires < target and len(orders) < 10:
            c = FIB[min(hires, len(FIB) - 1)]
            reserve = 200 if day >= 16 else 0
            if money >= c + reserve:
                orders.append(["HIRE"])
                money -= c
                hires += 1
            else:
                break

    if day == 0 and hour == 0:
        for o in [["BUY_PRODUCT", "WHEAT", 10], ["BUY_ANIMAL", "COW", 3],
                  ["BUY_ANIMAL", "SHEEP", 2], ["BUY_SEED", "WHEAT", 5],
                  ["BUY_SEED", "MELON", 6], ["BUY_SEED", "STRAWBERRY", 3]]:
            if len(orders) >= 10:
                break
            orders.append(o)

    if day >= 0 and len(orders) < 10:
        for crop, quota in sorted(plan["plant"].items(), key=lambda kv: -kv[1]):
            if quota <= 0 or day > CROP_LATEST.get(crop, 30) or day < CROP_EARLIEST.get(crop, 0):
                continue
            buf = 8 if crop == "STRAWBERRY" else 4
            cap = 12 if crop == "STRAWBERRY" else 8
            if int(seeds.get(crop, 0)) < quota + buf:
                need = quota + buf - int(seeds.get(crop, 0))
                afford = max(0, int((money_l - 50) / CROPS[crop]["seed"]))
                n = min(need, afford, cap)
                if n > 0:
                    orders.append(["BUY_SEED", crop, n])
                    money -= n * CROPS[crop]["seed"]
                    money_l -= n * CROPS[crop]["seed"]
                    break
        if day >= 18 and int(seeds.get("WHEAT", 0)) < 25 and money_l > 200:
            n = min(25 - int(seeds.get("WHEAT", 0)), max(0, int((money_l - 200) / 10)), 15)
            if n > 0:
                orders.append(["BUY_SEED", "WHEAT", n])
                money -= n * 10
                money_l -= n * 10

    if day >= 1 and hour <= 2 and day < TOTAL_DAYS - 5 and len(orders) < 10:
        bought = 0
        if cows < plan["cow"] and money > ANIMALS["COW"]["cost"] + 300:
            orders.append(["BUY_ANIMAL", "COW", 1])
            bought += 1
        if sheep < plan["sheep"] and money > ANIMALS["SHEEP"]["cost"] + 300:
            orders.append(["BUY_ANIMAL", "SHEEP", 1])
            bought += 1

    if len(me.get("unlocked_quadrants") or ["NW"]) < 1 + plan["land"] and day < TOTAL_DAYS - 8 \
            and len(orders) < 10:
        lc = _land_cost(me)
        if len(free_cells) < 16 and money > lc + 100:
            orders.append(["BUY_LAND"])

    return orders[:10]


def build_tasks(me, private, plan, day, seeds, player, free_cells):
    sc = scan(me, day, private)
    tasks = []
    for cell, pr in sc["water"]:
        tasks.append((cell, pr, ["WATER"]))
    wheat_total = int((private.get("shed") or {}).get("WHEAT", 0))
    for iv in private.get("inventories") or []:
        wheat_total += int((iv or {}).get("WHEAT", 0))
    for cell, pr in sc["feed"]:
        if wheat_total > 0:
            tasks.append((cell, pr, ["FEED"]))
            wheat_total -= 1
    for cell in sc["harvest_urgent"]:
        tasks.append((cell, 112, ["HARVEST"]))
    for cell, pr in sc["harvest"]:
        tasks.append((cell, max(pr, 86) if pr >= 78 else pr, ["HARVEST"]))
    for cell in sc["harvest_animal"]:
        tasks.append((cell, 104, ["HARVEST"]))
    shed = private.get("shed") or {}
    avail = {a: int(shed.get(a, 0)) for a in ANIMAL_ITEMS}
    for iv in private.get("inventories") or []:
        for a in ANIMAL_ITEMS:
            avail[a] += int((iv or {}).get(a, 0))
    for cell, kind in sc["place"]:
        if kind == "PASTURE":
            a = "COW" if avail.get("COW", 0) > 0 else "SHEEP"
        else:
            a = "GOOSE"
        if avail.get(a, 0) > 0:
            tasks.append((cell, 88, ["PLACE", a]))
            avail[a] -= 1
    cows, sheep, geese = _animal_counts(me, private)
    need_pasture = max(0, cows + sheep - _count_structures(me, "PASTURE"))
    need_coop = max(0, geese - _count_structures(me, "COOP"))
    for _ in range(min(need_pasture, len(free_cells))):
        tasks.append((free_cells[0], 92, ["BUILD_PASTURE"]))
        free_cells = free_cells[1:]
    for _ in range(min(need_coop, len(free_cells))):
        tasks.append((free_cells[0], 92, ["BUILD_COOP"]))
        free_cells = free_cells[1:]
    weeds = {cell for cell in sc["weeds"]}
    for crop, quota in plan["plant"].items():
        if quota <= 0 or day > CROP_LATEST.get(crop, 30) or day < CROP_EARLIEST.get(crop, 0):
            continue
        if int(seeds.get(crop, 0)) <= 0:
            continue
        for _ in range(min(quota, len(free_cells))):
            cell = free_cells[0]
            free_cells = free_cells[1:]
            if cell in weeds:
                tasks.append((cell, 103, ["DIG"]))
                continue
            tasks.append((cell, 102, ["PLANT", crop]))
    for cell, pr in sc["collect"]:
        tasks.append((cell, pr, ["COLLECT_FERTILIZER"]))
    if day < TOTAL_DAYS - 2:
        for cell in sc["weeds"]:
            tasks.append((cell, 88, ["DIG"]))
    for cell, pr in sc["care"]:
        tasks.append((cell, pr, ["CARE"]))
    return tasks


def _align(action, obs, me):
    expected = len(me.get("hands") or [])
    hands = list(action.get("hands") or [])
    hands.extend([["PASS"] for _ in range(max(0, expected - len(hands)))])
    return {
        "farmer": list(action.get("farmer") or ["PASS"]),
        "hands": hands[:expected],
        "market": list(action.get("market") or [])[:10],
    }


def _terminate(obs, me, private):
    shed = _shed_dict(private)
    invs = private.get("inventories") or []
    positions = [tuple(me.get("farmer") or (HALF - 1, HALF - 1))]
    positions += [tuple(h) for h in (me.get("hands") or [])]
    field_actions = [["PASS"]] * len(positions)
    for i, inv in enumerate(invs[:len(positions)]):
        carried = sum(int(v) for k, v in inv.items() if k in PRODUCTS)
        if carried and positions[i] in SHED_SET:
            field_actions[i] = ["DROP"]
    market = []
    for p in ["FERTILIZER", "WOOL", "MILK", "STRAWBERRY", "MELON", "EGG", "TOMATO", "CARROT", "WHEAT"]:
        n = int(shed.get(p, 0))
        if n > 0:
            market.append(["SELL", p, n])
            if len(market) >= 10:
                break
    return _align({"farmer": field_actions[0], "hands": field_actions[1:], "market": market}, obs, me)


def agent(obs, config=None):
    try:
        player = obs["player"]
        me = obs["farms"][player]
        private = obs.get("private") or {}
        step = int(obs.get("step", 0))
        day = int(obs.get("day", 0))
        hour = int(obs.get("hour", 0))
        seeds = private.get("seeds") or {}
        shops = (obs.get("town") or {}).get("unlocked_shops") or []

        if step == 0:
            DECISION_CACHE.clear()
            QUEUES.clear()
            ROUTES.clear()
            CELL_TASKS.clear()

        if step >= 716:
            return _terminate(obs, me, private)

        name, _score = decide(obs, me, private, day)
        opp_daily = {}
        for _p, _v in _flood(obs["farms"][1 - player], day).items():
            if _v > 0:
                opp_daily[_p] = _v / max(1, TOTAL_DAYS - day)
        plan = STRATEGIES[STRAT_NAMES.index(name)](day, shops, opp_daily)
        orders = market_orders(obs, me, private, day, hour, plan)
        free_cells = _free_cells(me)
        tasks = build_tasks(me, private, plan, day, seeds, player, free_cells)

        positions = [tuple(me.get("farmer") or (HALF - 1, HALF - 1))]
        positions += [tuple(h) for h in (me.get("hands") or [])]
        rkey = "r%d" % player
        if hour <= 1 or rkey not in ROUTES or len(ROUTES[rkey]) != len(positions):
            _build_routes(player, positions, tasks)
        else:
            _refill_routes(player, positions, tasks)

        ops_out = [None] * len(positions)
        invs = private.get("inventories") or [{}]
        routes = ROUTES.get(rkey, {})
        cell_tasks = CELL_TASKS.get(rkey, {})
        for i in range(len(positions)):
            pos = positions[i]
            inv = invs[i] if i < len(invs) else {}
            carried = sum(int(v) for k, v in inv.items() if k in PRODUCTS)
            if carried >= 30:
                if pos in SHED_SET:
                    ops_out[i] = ["DROP"]
                    continue
                m = _step_toward(pos, _shed_nearest(pos))
                ops_out[i] = [m] if m else ["DROP"]
                continue
            route = routes.get(i, [])
            while route and not cell_tasks.get(tuple(route[0])):
                route.pop(0)
            if pos in SHED_SET:
                need = None
                for cell in route[:4]:
                    for _pr, op in cell_tasks.get(tuple(cell), []):
                        if op[0] == "PLACE" and int(inv.get(op[1], 0)) == 0 \
                                and int((private.get("shed") or {}).get(op[1], 0)) > 0:
                            need = op[1]
                            break
                        if op[0] == "FEED" and int(inv.get("WHEAT", 0)) == 0 \
                                and int((private.get("shed") or {}).get("WHEAT", 0)) > 0:
                            need = "WHEAT"
                            break
                    if need:
                        break
                if need:
                    ops_out[i] = ["PICKUP", need, 1]
                    continue
            if not route:
                ops_out[i] = ["PASS"]
                continue
            nxt = tuple(route[0])
            if pos == nxt:
                here = cell_tasks.get(pos)
                if here:
                    _pr, op = here[0]
                    act = _unit_op(pos, (pos, op), private, i)
                    if act[0] not in ("PICKUP", "PASS", "NORTH", "SOUTH", "EAST", "WEST"):
                        here.pop(0)
                        if not here:
                            cell_tasks.pop(pos, None)
                            route.pop(0)
                    ops_out[i] = act
                else:
                    route.pop(0)
                    ops_out[i] = ["PASS"]
                continue
            m = _step_toward(pos, nxt)
            ops_out[i] = [m] if m else ["PASS"]
        return _align({"farmer": ops_out[0], "hands": ops_out[1:], "market": orders}, obs, me)
    except Exception:
        return {"farmer": ["PASS"], "hands": [], "market": []}
