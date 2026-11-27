"""Kaggriculture v1 agent: deterministic economy planner.

Design (2026-08-13, first version):
  - Day-0 blitz: melon + wheat seeds, 2 cows + 2 sheep, feed wheat, hire crew.
  - Daily: hire cheap hands, build pasture/coop, place animals, grow crops.
  - Portfolio planner picks crops/animals by expected price (town drain +
    own pipeline + opponent flood projected on market inventory), with
    per-crop tile caps so nothing overproduces against town demand.
  - Selling: reserve-price policy, glut-risk ordering, terminal liquidation.
  - Field ops: greedy task scheduler with assignment stickiness.

Self-contained: only stdlib. Entry point: agent(obs).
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
GLUT_RISK = {"MELON": 3.6, "WOOL": 3.2, "STRAWBERRY": 2.0, "MILK": 2.0,
             "EGG": 1.5, "TOMATO": 1.3, "CARROT": 1.0, "WHEAT": 1.0, "FERTILIZER": 1.0}
RESERVE_FRAC = {"WHEAT": 0.72, "CARROT": 0.70, "TOMATO": 0.70, "EGG": 0.72,
                "STRAWBERRY": 0.80, "MELON": 0.80, "MILK": 0.80, "WOOL": 0.80,
                "FERTILIZER": 0.55}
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

CROP_CAP = {"MELON": 6, "TOMATO": 14, "CARROT": 12, "WHEAT": 16, "STRAWBERRY": 24}
CROP_LATEST = {"WHEAT": 26, "CARROT": 25, "TOMATO": 16, "STRAWBERRY": 12, "MELON": 14}
CROP_EARLIEST = {"TOMATO": 9, "STRAWBERRY": 12}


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


def units_sellable_above(product, inventory, reserve):
    if reserve <= 1:
        return 10 ** 6
    n = 0
    while n < 5000:
        p = price(product, inventory)
        if p < reserve:
            break
        n += 1
        if p > 1:
            inventory += 1
    return n


def buy_cost(product, inventory, qty):
    cost = 0
    for _ in range(int(qty)):
        inventory -= 1
        cost += price(product, inventory)
    return cost


def _get(value, key, default=None):
    if isinstance(value, dict):
        return value.get(key, default)
    getter = getattr(value, "get", None)
    if callable(getter):
        return getter(key, default)
    return getattr(value, key, default)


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


def _my_pipeline(me, day):
    return _flood(me, day)


def _exp_price(product, inventory, net_units, drain_units):
    net = float(net_units) - float(drain_units)
    mid = int(inventory) + max(0.0, net) / 2.0
    return price(product, max(1, mid))


def plan_portfolio(free_count, n_units, money, market_inv, shops, day, my_pipe, opp_flood, tile_counts, melon_used,
                   n_pastures, n_coops):
    picks = []
    if day >= TOTAL_DAYS - 3 or free_count <= 0:
        return picks
    drain_day = _town_drain(shops, day)
    days_left = TOTAL_DAYS - day
    budget = n_units * TURNS_PER_DAY * 0.55
    committed = 0.0
    spend = 0.0
    counts = {}
    planned = {p: my_pipe.get(p, 0.0) + opp_flood.get(p, 0.0) for p in PRODUCTS}
    for _ in range(min(free_count, 80)):
        best, best_score = None, 0.0
        for c, s in CROPS.items():
            if days_left <= s["first"] + 1 or money - spend < s["seed"]:
                continue
            if day > CROP_LATEST.get(c, 30) or day < CROP_EARLIEST.get(c, 0):
                continue
            if c == "MELON" and melon_used >= 6:
                continue
            if tile_counts.get(c, 0) >= CROP_CAP.get(c, 10**9):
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
        for a, s in ANIMALS.items():
            if days_left <= s["first"] + 2 or money - spend < s["cost"]:
                continue
            if a in ("COW", "SHEEP") and n_pastures >= 4:
                continue
            if a == "GOOSE" and n_coops >= 2:
                continue
            pr = s["product"]
            rate = 1.0 / float(s["interval"])
            horizon = min(days_left, s["first"] + 12)
            total_units = planned.get(pr, 0.0) + rate * horizon
            drain = drain_day.get(pr, 0.0) * horizon
            p = _exp_price(pr, market_inv.get(pr, I0), total_units, drain)
            fert_p = _exp_price("FERTILIZER", market_inv.get("FERTILIZER", I0),
                                planned.get("FERTILIZER", 0.0) + horizon, 0.0)
            wheat_p = price("WHEAT", market_inv.get("WHEAT", I0))
            rev = rate * p + fert_p - wheat_p - s["cost"] / float(days_left)
            apd = 1.0 + rate + 1.0 + 0.5
            score = rev / apd * (0.9 ** counts.get(pr, 0))
            if score > best_score:
                best, best_score = ("ANIMAL", a, apd, s["cost"]), score
        if best is None or best_score <= 0 or committed + best[2] > budget:
            break
        kind, name, apd, cost = best
        picks.append((kind, name))
        counts[name if kind == "PLANT" else ANIMALS[name]["product"]] = \
            counts.get(name if kind == "PLANT" else ANIMALS[name]["product"], 0) + 1
        spend += cost
        committed += apd
        if kind == "PLANT":
            s = CROPS[name]
            planned[name] = planned.get(name, 0.0) + s["units"]
        else:
            planned[ANIMALS[name]["product"]] = planned.get(ANIMALS[name]["product"], 0.0) + days_left / float(ANIMALS[name]["interval"])
            planned["FERTILIZER"] = planned.get("FERTILIZER", 0.0) + days_left
    return picks


def reserve_price(product, day):
    base = MARKET[product]["base"]
    frac = RESERVE_FRAC.get(product, 0.7)
    if day >= TOTAL_DAYS - 1:
        return 1
    if day >= TOTAL_DAYS - 3:
        frac *= 0.5
    return max(1, int(math.floor(frac * base)))


def plan_sells(shed, market_inv, day, feed_reserve=0, shed_cap=100):
    load = sum(v for k, v in shed.items() if k not in ANIMAL_ITEMS)
    pressure = 1.0
    if load > 0.9 * shed_cap:
        pressure = 0.3
    elif load > 0.75 * shed_cap:
        pressure = 0.6
    orders = []
    for p in ["MELON", "WOOL", "MILK", "STRAWBERRY", "TOMATO", "EGG", "CARROT", "WHEAT", "FERTILIZER"]:
        avail = int(shed.get(p, 0))
        if p == "WHEAT":
            avail = max(0, avail - feed_reserve)
        if avail <= 0 or p not in MARKET:
            continue
        res = max(1, int(reserve_price(p, day) * pressure))
        inv = int(market_inv.get(p, I0))
        n = min(avail, units_sellable_above(p, inv, res))
        if n <= 0:
            continue
        if p in ("MELON", "WOOL", "MILK", "STRAWBERRY") and n < 2 and avail >= 2 and day < TOTAL_DAYS - 3 and pressure == 1.0:
            continue
        orders.append(["SELL", p, n])
        if len(orders) >= 10:
            break
    return orders


def scan(me, day, private, seeds):
    tasks = {"water": [], "feed": [], "harvest_urgent": [], "harvest": [],
             "harvest_animal": [], "collect": [], "care": [], "weeds": [],
             "fertilize": [], "place": [], "build": []}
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
                        tasks["collect"].append(((x, y), 60))
                    if t.get("fed_today") and not t.get("cared_today"):
                        tasks["care"].append((x, y))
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
MELON_USED = {}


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
    op_list = list(task[2])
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


def _market_orders(obs, me, private, day, hour, market_inv, money):
    shed = _shed_dict(private)
    seeds = private.get("seeds") or {}
    invs = private.get("inventories") or [{}]
    placed = 0
    for row in me.get("tiles") or []:
        for t in row:
            if isinstance(t, dict) and t.get("animal"):
                placed += 1
    animals = _count_animals(me, private)
    hires = int(me.get("hires_today", 0))
    free_cells = _free_cells(me)
    orders = plan_sells(shed, market_inv, day, feed_reserve=placed)
    money_l = money
    for o in orders:
        if o[0] == "SELL":
            money_l += sell_revenue(o[1], market_inv.get(o[1], I0), o[2])

    if placed and day >= 2 and int(shed.get("WHEAT", 0)) < placed and day < TOTAL_DAYS - 1:
        for batch in (10, 5, 2):
            c = buy_cost("WHEAT", market_inv.get("WHEAT", I0), batch)
            if batch <= placed - int(shed.get("WHEAT", 0)) and len(orders) < 10 and money_l > c + 300:
                orders.append(["BUY_PRODUCT", "WHEAT", batch])
                break

    if hour <= 1:
        target_hands = 5 if day == 0 else 8
        if len(me.get("hands") or []) < target_hands:
            while hires < target_hands and len(orders) < 10:
                c = FIB[min(hires, len(FIB) - 1)]
                if money_l > c + 60:
                    orders.append(["HIRE"])
                    hires += 1
                else:
                    break

    if day == 0 and hour == 0:
        for o in [["BUY_SEED", "MELON", 6], ["BUY_SEED", "WHEAT", 7],
                  ["BUY_ANIMAL", "COW", 2], ["BUY_ANIMAL", "SHEEP", 2]]:
            if len(orders) >= 10:
                break
            orders.append(o)

    if day > 0 and hour <= 2 and day < TOTAL_DAYS - 6 and animals < 6:
        owned_cows = 0
        owned_geese = 0
        for row in me.get("tiles") or []:
            for t in row:
                if isinstance(t, dict) and t.get("animal"):
                    if t["animal"] in ("COW", "SHEEP"):
                        owned_cows += 1
                    else:
                        owned_geese += 1
        for a in ("COW", "SHEEP"):
            owned_cows += int(shed.get(a, 0))
        owned_geese += int(shed.get("GOOSE", 0))
        for iv in invs:
            owned_cows += int((iv or {}).get("COW", 0)) + int((iv or {}).get("SHEEP", 0))
            owned_geese += int((iv or {}).get("GOOSE", 0))
        pastures = _count_structures(me, "PASTURE")
        coops = _count_structures(me, "COOP")
        bought = 0
        while pastures - owned_cows > 0 and bought < 1 and len(orders) < 10 and animals + bought < 6:
            milk_p = price("MILK", market_inv.get("MILK", I0)) * 0.5
            wool_p = price("WOOL", market_inv.get("WOOL", I0)) / 3.0
            a = "SHEEP" if wool_p > milk_p else "COW"
            c = ANIMALS[a]["cost"]
            if money_l > c + 800 and sum(shed.values()) < 80:
                orders.append(["BUY_ANIMAL", a, 1])
                money_l -= c
                owned_cows += 1
                bought += 1
            else:
                break
        while coops - owned_geese > 0 and bought < 1 and len(orders) < 10 and animals + bought < 6:
            c = ANIMALS["GOOSE"]["cost"]
            if money_l > c + 800 and sum(shed.values()) < 80:
                orders.append(["BUY_ANIMAL", "GOOSE", 1])
                money_l -= c
                owned_geese += 1
                bought += 1
            else:
                break
        while coops - owned_geese > 0 and bought < 2 and len(orders) < 10 and animals + bought < 10:
            c = ANIMALS["GOOSE"]["cost"]
            if money_l > c + 800 and sum(shed.values()) < 80:
                orders.append(["BUY_ANIMAL", "GOOSE", 1])
                money_l -= c
                owned_geese += 1
                bought += 1
            else:
                break

    if day > 0 and day < TOTAL_DAYS - 6 and free_cells and len(orders) < 10:
        if int(seeds.get("STRAWBERRY", 0)) < 3 and day >= 10 and money_l > 3 * 100 + 500:
            orders.append(["BUY_SEED", "STRAWBERRY", min(3, len(free_cells))])
        elif int(seeds.get("WHEAT", 0)) < 3 and money_l > 6 * 10 + 300:
            orders.append(["BUY_SEED", "WHEAT", min(6, len(free_cells))])

    if len(me.get("unlocked_quadrants") or ["NW"]) < 2 and day < TOTAL_DAYS - 8 and len(orders) < 10:
        lc = _land_cost(me)
        if len(free_cells) < 10 and money_l > lc + 800:
            orders.append(["BUY_LAND"])

    return orders[:10]


def _animal_for(structure):
    for a, s in ANIMALS.items():
        if s["structure"] == structure:
            return a
    return "COW"


def build_tasks(me, private, picks, free_cells, day, seeds, player):
    sc = scan(me, day, private, seeds)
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
    for cell, pr in sc["harvest_animal"]:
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
            tasks.append((cell, 90, ["PLACE", a]))
            avail[a] -= 1
    owned = {a: 0 for a in ANIMAL_ITEMS}
    shed = private.get("shed") or {}
    for a in ANIMAL_ITEMS:
        owned[a] += int(shed.get(a, 0))
    for iv in private.get("inventories") or []:
        for a in ANIMAL_ITEMS:
            owned[a] += int((iv or {}).get(a, 0))
    for row in me.get("tiles") or []:
        for t in row:
            if isinstance(t, dict) and t.get("animal"):
                owned[t["animal"]] += 1
    need_pasture = max(0, owned["COW"] + owned["SHEEP"] - _count_structures(me, "PASTURE"))
    need_coop = max(0, owned["GOOSE"] - _count_structures(me, "COOP"))
    for _ in range(min(need_pasture, len(free_cells))):
        tasks.append((free_cells[0], 95, ["BUILD_PASTURE"]))
        free_cells = free_cells[1:]
    for _ in range(min(need_coop, len(free_cells))):
        tasks.append((free_cells[0], 95, ["BUILD_COOP"]))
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
            tasks.append((cell, 88, ["PLANT", name]))
        elif kind == "ANIMAL":
            tasks.append((cell, 60, [ANIMALS[name]["build"]]))
    for cell, pr in sc["collect"]:
        tasks.append((cell, 76, ["COLLECT_FERTILIZER"]))
    n_fert = int(shed.get("FERTILIZER", 0))
    for iv in private.get("inventories") or []:
        n_fert += int((iv or {}).get("FERTILIZER", 0))
    ferts = sorted(sc["fertilize"], key=lambda t: -t[1])
    for cell, pr in ferts[:max(n_fert, 1)]:
        tasks.append((cell, pr, ["FERTILIZE"]))
    if day < TOTAL_DAYS - 2:
        for cell in sc["weeds"]:
            tasks.append((cell, 62, ["DIG"]))
    for cell, pr in sc["care"]:
        tasks.append((cell, 66, ["CARE"]))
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
    for p in ["MELON", "WOOL", "MILK", "STRAWBERRY", "TOMATO", "EGG", "CARROT", "WHEAT", "FERTILIZER"]:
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
            MELON_USED.clear()

        if step >= 716:
            return _terminate(obs, me, private)

        free_cells = _free_cells(me)
        n_units = 1 + len(me.get("hands") or [])
        my_pipe = _my_pipeline(me, day)
        opp_flood = _flood(opp, day)
        tile_counts = {}
        melon_tiles = 0
        for row in me.get("tiles") or []:
            for t in row:
                if isinstance(t, dict) and t.get("kind") == "PLANT":
                    c = t.get("crop")
                    tile_counts[c] = tile_counts.get(c, 0) + 1
                    if c == "MELON":
                        melon_tiles += 1
        MELON_USED[player] = max(MELON_USED.get(player, 0), melon_tiles)
        picks = plan_portfolio(len(free_cells), n_units, money, market_inv, shops, day,
                               my_pipe, opp_flood, tile_counts, MELON_USED.get(player, 0),
                               _count_structures(me, "PASTURE"), _count_structures(me, "COOP"))
        orders = _market_orders(obs, me, private, day, hour, market_inv, money)
        tasks = build_tasks(me, private, picks, free_cells, day, seeds, player)

        positions = [tuple(me.get("farmer") or (HALF - 1, HALF - 1))]
        positions += [tuple(h) for h in (me.get("hands") or [])]
        ops_out = [None] * len(positions)
        invs = private.get("inventories") or [{}]
        for i, pos in enumerate(positions):
            inv = invs[i] if i < len(invs) else {}
            carried = sum(int(v) for k, v in inv.items() if k in PRODUCTS)
            if carried >= 25:
                if pos in SHED_SET:
                    ops_out[i] = ["DROP"]
                else:
                    m = _step_toward(pos, _shed_nearest(pos))
                    ops_out[i] = [m] if m else ["DROP"]
        free_units = [i for i in range(len(positions)) if ops_out[i] is None]
        asgn = assign_tasks([positions[i] for i in free_units], tasks, "v1:%d" % player)
        for li, task in asgn.items():
            gi = free_units[li]
            ops_out[gi] = _unit_op(positions[gi], task, private, gi)
        for i in range(len(ops_out)):
            if ops_out[i] is None:
                ops_out[i] = ["PASS"]
        return _align({"farmer": ops_out[0], "hands": ops_out[1:], "market": orders}, obs, me)
    except Exception:
        return {"farmer": ["PASS"], "hands": [], "market": []}
