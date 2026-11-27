"""Kaggriculture v4 agent (2026-08-13).

v4 = v3 + 复盘 v3 官方对局(92827112 被 176,632 对手碾压)后的大修:
  - 瓜种超买限制(核心修复!):v3 买了 89-102 颗瓜种($7-8k 烂在库存,只能
    种 16 格);现在 _melon_quota:day<=5 上限 6,day6-13 上限 12,超出不买。
    释放的现金流让均值 33k -> 41.5k,自对弈 13k -> 25.5k。
  - 牛:9 -> 8 只,购买从 day8 提前到 day5(对手 day5-9 买到 8 头,牛奶
    day10+ 就持续流入;我们之前 day8 才开始)。
  - 草莓种子:day<=10 无条件囤(现金门槛 60),评分模型自行决定是否种植。
  - 麦:day20+ 批量买 40 颗种子转小麦(对手式后期)。
  - 草莓强制配额试了 3 版全部失败(9-19k):当前架构下瓜流+动物流最优,
    草莓靠模型自动选择;已记录,勿再硬配额。
"""
import math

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
LAND_PRICES = [1000, 2000, 4000]
FIB = [1, 1]
while len(FIB) < 40:
    FIB.append(FIB[-1] + FIB[-2])

TOTAL_DAYS = 30
TURNS_PER_DAY = 24
HALF = 5
SHED_CELLS = [(4, 4), (5, 4), (4, 5), (5, 5)]
SHED_SET = set(SHED_CELLS)

CROP_CAP = {"MELON": 12, "TOMATO": 14, "CARROT": 12, "WHEAT": 12, "STRAWBERRY": 36}
CROP_LATEST = {"WHEAT": 28, "CARROT": 25, "TOMATO": 16, "STRAWBERRY": 10, "MELON": 13}
CROP_EARLIEST = {"TOMATO": 9, "STRAWBERRY": 3}

TARGET_SHEEP = 4
TARGET_COW = 8


def _melon_quota(day):
    if day <= 5:
        return 6
    if day <= 13:
        return 12
    return 0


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


def _town_drain(shops, day):
    drain = {p: 1.0 for p in PRODUCTS if p != "FERTILIZER"}
    ticks = TURNS_PER_DAY / 4.0
    for s in shops or []:
        for p, q in SHOPS.get(str(s).strip().upper().replace(" ", "_").replace("-", "_"), {}).items():
            drain[p] = drain.get(p, 0.0) + ticks * q
    return drain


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


def _exp_price(product, inventory, net_units, drain_units):
    net = float(net_units) - float(drain_units)
    mid = int(inventory) + max(0.0, net) / 2.0
    return price(product, max(1, mid))


def plan_portfolio(free_count, n_units, money, market_inv, shops, day, my_pipe, opp_flood, tile_counts):
    picks = []
    if day >= TOTAL_DAYS - 2 or free_count <= 0:
        return picks
    drain_day = _town_drain(shops, day)
    days_left = TOTAL_DAYS - day
    budget = n_units * TURNS_PER_DAY * 0.55
    committed = 0.0
    spend = 0.0
    counts = {}
    planned = {p: my_pipe.get(p, 0.0) + opp_flood.get(p, 0.0) for p in PRODUCTS}
    for _ in range(min(free_count, 120)):
        best, best_score = None, 0.0
        for c, s in CROPS.items():
            if days_left <= s["first"] + 1:
                continue
            if day > CROP_LATEST.get(c, 30) or day < CROP_EARLIEST.get(c, 0):
                continue
            cap = CROP_CAP.get(c, 10 ** 9)
            if c == "WHEAT" and day >= 22:
                cap = 54
            if tile_counts.get(c, 0) >= cap:
                continue
            if s["interval"] == 0:
                units = s["units"]
                horizon = min(days_left, s["maxday"] + 2)
            else:
                horizon = min(days_left, 14)
                units = min(s["max_yield"], max(0, (horizon - s["first"]) // s["interval"] + 1))
            rate = units / max(1, horizon)
            total_units = planned.get(c, 0.0) + units
            drain = drain_day.get(c, 0.0) * horizon
            p = _exp_price(c, market_inv.get(c, I0), total_units, drain)
            rev = rate * p - s["seed"] / float(s["occ"])
            apd = 1.0 + 2.0 / float(s["occ"])
            score = rev / apd * (0.9 ** counts.get(c, 0))
            if score > best_score:
                best, best_score = ("PLANT", c, apd, s["seed"]), score
        if best is None or best_score <= 0 or committed + best[2] > budget:
            break
        kind, name, apd, cost = best
        picks.append((kind, name))
        counts[name] = counts.get(name, 0) + 1
        spend += cost
        committed += apd
        s = CROPS[name]
        planned[name] = planned.get(name, 0.0) + s["units"]
    return picks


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
                        pr += 2
                    tasks["water"].append(((x, y), pr))
                if t.get("yield_units", 0) > 0 and age >= s["first"]:
                    if s["interval"] == 0 and age > s["maxday"]:
                        tasks["harvest_urgent"].append((x, y))
                    else:
                        tasks["harvest"].append(((x, y), 78))
                if t.get("fertilized_until_day", -1) < day and age <= s["maxday"] + 1 \
                        and s["interval"] == 0 and t.get("yield_units", 0) == 0 \
                        and c == "WHEAT":
                    tasks["fertilize"].append(((x, y), 60))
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


STICKY = {}
PICKS_CACHE = {}
QUEUES = {}
POOL = {}


def _build_queues(player, positions, tasks):
    key = "v2q:%d" % player
    QUEUES[key] = {i: [] for i in range(len(positions))}
    for cell, pr, op in sorted(tasks, key=lambda t: -t[1]):
        best_u, best_d = None, 10 ** 9
        for i in range(len(positions)):
            d = manhattan(positions[i], cell) + 2 * len(QUEUES[key][i])
            if d < best_d:
                best_u, best_d = i, d
        QUEUES[key][best_u].append([cell, op])
    POOL[key] = []


def _refill_queues(player, positions, tasks):
    key = "v2q:%d" % player
    have = set()
    for qq in QUEUES[key].values():
        for t in qq:
            have.add((tuple(t[0]), tuple(t[1])))
    for cell, pr, op in sorted(tasks, key=lambda t: -t[1]):
        if (tuple(cell), tuple(op)) in have:
            continue
        best_u, best_d = None, 10 ** 9
        for i in range(len(positions)):
            d = manhattan(positions[i], cell) + 2 * len(QUEUES[key][i])
            if d < best_d:
                best_u, best_d = i, d
        if best_u is not None:
            QUEUES[key][best_u].append([cell, op])
            have.add((tuple(cell), tuple(op)))


def assign_tasks(positions, tasks, key):
    prev = STICKY.get(key) or {}
    ordered = sorted(tasks, key=lambda t: -t[1])
    free = set(range(len(positions)))
    out = {}
    for cell, pr, _op in ordered:
        if not free:
            break
        best_u, best_d = None, 10 ** 9
        for u in free:
            d = manhattan(positions[u], cell)
            if prev.get(u) == tuple(cell):
                d -= 6
            if d < best_d:
                best_u, best_d = u, d
        free.discard(best_u)
        out[best_u] = (cell, pr, _op)
    STICKY[key] = {u: tuple(c) for u, (c, _p, _o) in out.items()}
    return out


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
    if op == "FERTILIZE":
        if int(inv.get("FERTILIZER", 0)) > 0:
            if pos == cell:
                return ["FERTILIZE"]
            m = _step_toward(pos, cell)
            return [m] if m else ["FERTILIZE"]
        if pos in SHED_SET:
            n = int((private.get("shed") or {}).get("FERTILIZER", 0))
            return ["PICKUP", "FERTILIZER", min(n, 5)] if n > 0 else ["PASS"]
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


def _animal_counts(me, private):
    cows = 0
    sheep = 0
    geese = 0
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


def _market_orders(obs, me, private, day, hour, market_inv, money):
    shed = _shed_dict(private)
    seeds = private.get("seeds") or {}
    animals = _count_animals(me, private)
    cows, sheep, geese = _animal_counts(me, private)
    hires = int(me.get("hires_today", 0))
    free_cells = _free_cells(me)
    quadrants = me.get("unlocked_quadrants") or ["NW"]

    orders = []
    wheat_buffer = min(50, animals + 4)
    for p in ["FERTILIZER", "WOOL", "MILK", "STRAWBERRY", "MELON", "EGG", "TOMATO", "CARROT", "WHEAT"]:
        n = int(shed.get(p, 0))
        if p == "WHEAT":
            n = max(0, n - wheat_buffer)
        if n > 0:
            orders.append(["SELL", p, n])
    money_l = money

    if day >= 1 and hour <= 1 and int(shed.get("WHEAT", 0)) < animals and animals > 0:
        need = min(11, animals - int(shed.get("WHEAT", 0)))
        for batch in (need, 5, 2, 1):
            c = buy_cost("WHEAT", market_inv.get("WHEAT", I0), batch)
            if len(orders) < 10 and money_l >= c:
                orders.append(["BUY_PRODUCT", "WHEAT", batch])
                money_l -= c
                break

    if hour <= 1:
        target = 4 if day == 0 else (14 if day >= 10 else 6)
        if len(me.get("hands") or []) < target:
            while hires < target and len(orders) < 10:
                c = FIB[min(hires, len(FIB) - 1)]
                if money_l > c + 30:
                    orders.append(["HIRE"])
                    money_l -= c
                    hires += 1
                else:
                    break

    if day == 0 and hour == 0:
        blitz = [["BUY_PRODUCT", "WHEAT", 11], ["BUY_ANIMAL", "COW", 1],
                 ["BUY_ANIMAL", "SHEEP", 4], ["BUY_SEED", "WHEAT", 5],
                 ["BUY_SEED", "MELON", 5]]
        for o in blitz:
            if len(orders) >= 10:
                break
            orders.append(o)

    if day >= 1 and len(orders) < 10:
        melon_tiles = 0
        for row in me.get("tiles") or []:
            for t in row:
                if isinstance(t, dict) and t.get("kind") == "PLANT" and t.get("crop") == "MELON":
                    melon_tiles += 1
        melon_gap = _melon_quota(day) - melon_tiles
        if day <= 10 and int(seeds.get("STRAWBERRY", 0)) < 15 and money_l > 60:
            orders.append(["BUY_SEED", "STRAWBERRY", min(6, len(free_cells))])
        elif day <= 13 and melon_gap > 0 and int(seeds.get("MELON", 0)) < melon_gap \
                and money_l > 80:
            orders.append(["BUY_SEED", "MELON", min(melon_gap, 7, len(free_cells))])
        elif int(seeds.get("WHEAT", 0)) < 6 and money_l > 80:
            orders.append(["BUY_SEED", "WHEAT", min(6, len(free_cells))])
        elif day >= 20 and int(seeds.get("WHEAT", 0)) < 25 and money_l > 300:
            orders.append(["BUY_SEED", "WHEAT", min(40, len(free_cells))])

    if day >= 5 and hour <= 2 and day < TOTAL_DAYS - 5 and len(orders) < 10 \
            and len(me.get("hands") or []) >= 5:
        bought = 0
        if cows < TARGET_COW and money_l > ANIMALS["COW"]["cost"] + 400:
            orders.append(["BUY_ANIMAL", "COW", 1])
            bought += 1
        if sheep < TARGET_SHEEP and money_l > ANIMALS["SHEEP"]["cost"] + 400:
            orders.append(["BUY_ANIMAL", "SHEEP", 1])
            bought += 1
        if bought and sum(shed.values()) >= 80:
            orders = [o for o in orders if o[0] != "BUY_ANIMAL"]

    if len(quadrants) < 3 and day < TOTAL_DAYS - 8 and len(orders) < 10:
        lc = _land_cost(me)
        if len(free_cells) < 6 and money_l > lc + 300:
            orders.append(["BUY_LAND"])

    return orders[:10]


def build_tasks(me, private, picks, free_cells, day, seeds, player):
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
        tasks.append((cell, pr, ["HARVEST"]))
    for cell in sc["harvest_animal"]:
        tasks.append((cell, 92, ["HARVEST"]))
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
    for kind, name in picks:
        if not free_cells:
            break
        cell = free_cells[0]
        free_cells = free_cells[1:]
        if cell in weeds:
            tasks.append((cell, 100, ["DIG"]))
            continue
        if kind == "PLANT" and int(seeds.get(name, 0)) > 0:
            tasks.append((cell, 96, ["PLANT", name]))
    for cell, pr in sc["collect"]:
        tasks.append((cell, pr, ["COLLECT_FERTILIZER"]))
    if day < TOTAL_DAYS - 2:
        for cell in sc["weeds"]:
            tasks.append((cell, 62, ["DIG"]))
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
        opp = obs["farms"][1 - player]
        private = obs.get("private") or {}
        step = int(obs.get("step", 0))
        day = int(obs.get("day", 0))
        hour = int(obs.get("hour", 0))
        market_inv = (obs.get("market") or {}).get("inventory") or {}
        shops = (obs.get("town") or {}).get("unlocked_shops") or []
        money = me.get("money", 0)
        seeds = private.get("seeds") or {}

        if step == 0:
            STICKY.clear()
            PICKS_CACHE.clear()
            QUEUES.clear()
            POOL.clear()

        if step >= 716:
            return _terminate(obs, me, private)

        free_cells = _free_cells(me)
        n_units = 1 + len(me.get("hands") or [])
        cache_key = (player, day)
        if cache_key not in PICKS_CACHE:
            my_pipe = _flood(me, day)
            opp_flood = _flood(opp, day)
            tile_counts = {}
            for row in me.get("tiles") or []:
                for t in row:
                    if isinstance(t, dict) and t.get("kind") == "PLANT":
                        c = t.get("crop")
                        tile_counts[c] = tile_counts.get(c, 0) + 1
            PICKS_CACHE[cache_key] = plan_portfolio(len(free_cells), n_units, money,
                                                    market_inv, shops, day,
                                                    my_pipe, opp_flood, tile_counts)
        picks = PICKS_CACHE[cache_key]
        orders = _market_orders(obs, me, private, day, hour, market_inv, money)
        tasks = build_tasks(me, private, picks, free_cells, day, seeds, player)

        positions = [tuple(me.get("farmer") or (HALF - 1, HALF - 1))]
        positions += [tuple(h) for h in (me.get("hands") or [])]
        qkey = "v2q:%d" % player
        if hour <= 1 or qkey not in QUEUES or len(QUEUES[qkey]) != len(positions):
            _build_queues(player, positions, tasks)
        else:
            _refill_queues(player, positions, tasks)

        ops_out = [None] * len(positions)
        invs = private.get("inventories") or [{}]
        q = QUEUES[qkey]
        for i in range(len(positions)):
            inv = invs[i] if i < len(invs) else {}
            carried = sum(int(v) for k, v in inv.items() if k in PRODUCTS)
            if carried >= 30:
                if positions[i] in SHED_SET:
                    ops_out[i] = ["DROP"]
                    continue
                m = _step_toward(positions[i], _shed_nearest(positions[i]))
                ops_out[i] = [m] if m else ["DROP"]
                continue
            if not q[i]:
                ops_out[i] = ["PASS"]
                continue
            cell, op = q[i][0]
            if isinstance(me.get("tiles")[cell[1]][cell[0]], dict) and op[0] == "PLANT":
                q[i].pop(0)
                ops_out[i] = ["PASS"]
                continue
            act = _unit_op(positions[i], (cell, op), private, i)
            if positions[i] == tuple(cell):
                q[i].pop(0)
            ops_out[i] = act
        return _align({"farmer": ops_out[0], "hands": ops_out[1:], "market": orders}, obs, me)
    except Exception:
        return {"farmer": ["PASS"], "hands": [], "market": []}
