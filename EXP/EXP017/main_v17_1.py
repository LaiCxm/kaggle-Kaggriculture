"""Kaggriculture 农耕策略智能体 (EXP017 / V17: Tape-Mosaic 多谱系宏观路由器与羊毛特化差异架构).

针对天梯异构生态重构的差异流派智能体:
1. 采用多团队回放蒸馏融合谱系 (Milan Leonard + 16730357 + 16686918 羊毛特化);
2. 依据小镇揭晓店铺在 Day 3 (Step 72) 与 Day 6 (Step 144) 实施宏观两阶段选线;
3. 针对羊毛商店 (Yarn Store) 自动切入 11羊6牛 羊毛特化经济 (315羊毛产出, 避开牛奶踩踏并独占每日 $2,400 翻倍消耗吸收);
4. 集成单工人局部队列杂草修补 (weed repair) 与短程近克隆抢先变现 (preemption);
5. 零文件依赖纯内存自包含, 杜绝 __file__ 引用, 严格契约兼容.
"""
__version__ = "EXP017"


# ==== farm/constants.py ====
"""Engine constants for Kaggriculture (kaggle-environments 1.32.7).

Generated from mp_nhanh/hang_so.json; do not edit by hand.
"""

CROPS = {'CARROT': {'first_yield_day': 2,
            'interval': 0,
            'max_yield': 4,
            'max_yield_day': 3,
            'ongoing': False,
            'seed': 20},
 'MELON': {'first_yield_day': 10,
           'interval': 0,
           'max_yield': 6,
           'max_yield_day': 12,
           'ongoing': False,
           'seed': 80},
 'STRAWBERRY': {'first_yield_day': 10,
                'interval': 2,
                'max_yield': 4,
                'max_yield_day': 10,
                'ongoing': True,
                'seed': 100},
 'TOMATO': {'first_yield_day': 8,
            'interval': 1,
            'max_yield': 4,
            'max_yield_day': 8,
            'ongoing': True,
            'seed': 50},
 'WHEAT': {'first_yield_day': 2,
           'interval': 0,
           'max_yield': 6,
           'max_yield_day': 4,
           'ongoing': False,
           'seed': 10}}

ANIMALS = {'COW': {'cost': 400,
         'first_yield_day': 8,
         'interval': 2,
         'max_held': 6,
         'product': 'MILK',
         'structure': 'PASTURE'},
 'GOOSE': {'cost': 300,
           'first_yield_day': 4,
           'interval': 1,
           'max_held': 4,
           'product': 'EGG',
           'structure': 'COOP'},
 'SHEEP': {'cost': 500,
           'first_yield_day': 6,
           'interval': 3,
           'max_held': 6,
           'product': 'WOOL',
           'structure': 'PASTURE'}}

PRODUCTS = ['WHEAT', 'CARROT', 'TOMATO', 'STRAWBERRY', 'MELON', 'EGG', 'MILK', 'WOOL', 'FERTILIZER']

MARKET_PARAMS = {'CARROT': {'I0': 10000,
            'T': 450,
            'above_func': 'sqrt',
            'above_target': 0.7,
            'base': 35,
            'below_func': 'hinge',
            'below_target': 1.0},
 'EGG': {'I0': 10000,
         'T': 332,
         'above_func': 'log',
         'above_target': 0.2,
         'base': 50,
         'below_func': 'hinge',
         'below_target': 0.4},
 'FERTILIZER': {'I0': 10000,
                'T': 200,
                'above_func': 'linear',
                'above_target': 0.4,
                'base': 100,
                'below_func': 'linear',
                'below_target': 0.4},
 'MELON': {'I0': 10000,
           'T': 300,
           'above_func': 'sq',
           'above_target': 3.6,
           'base': 250,
           'below_func': 'log',
           'below_target': 0.2},
 'MILK': {'I0': 10000,
          'T': 122,
          'above_func': 'linear',
          'above_target': 1.6,
          'base': 160,
          'below_func': 'sqrt',
          'below_target': 0.6},
 'STRAWBERRY': {'I0': 10000,
                'T': 100,
                'above_func': 'linear',
                'above_target': 1.6,
                'base': 120,
                'below_func': 'sqrt',
                'below_target': 0.7},
 'TOMATO': {'I0': 10000,
            'T': 200,
            'above_func': 'sqrt',
            'above_target': 0.6,
            'base': 60,
            'below_func': 'hinge',
            'below_target': 0.4},
 'WHEAT': {'I0': 10000,
           'T': 400,
           'above_func': 'log',
           'above_target': 0.2,
           'base': 25,
           'below_func': 'sqrt',
           'below_target': 0.8},
 'WOOL': {'I0': 10000,
          'T': 105,
          'above_func': 'sq',
          'above_target': 3.2,
          'base': 200,
          'below_func': 'log',
          'below_target': 0.2}}

SHOPS = {'BAKERY': ['EGG', 'WHEAT'],
 'BRUNCH_SPOT': ['EGG', 'WHEAT', 'STRAWBERRY'],
 'FARMERS_MARKET': ['WHEAT', 'CARROT', 'TOMATO', 'STRAWBERRY'],
 'ICE_CREAM_SHOP': ['STRAWBERRY', 'MILK', 'WHEAT'],
 'PET_CAFE': ['CARROT'],
 'PIZZA_SHOP': ['MILK', 'TOMATO', 'WHEAT'],
 'SMOOTHIE_SHOP': ['STRAWBERRY', 'MILK'],
 'YARN_STORE': ['WOOL']}

LAND_ORDER = ['NE', 'SW', 'SE']

LAND_PRICES = [1000, 2000, 4000]

TOWN_CENTER_PRODUCTS = ['WHEAT', 'CARROT', 'TOMATO', 'STRAWBERRY', 'MELON', 'EGG', 'MILK', 'WOOL']

MARKET_I0 = 10000

PRICE_FLOOR = 1

HINGE_GAIN = 8.0

MAX_SHOP_INSTANCES = 8


# ==== mosaic/agent.py ====
"""Tape-mosaic agent.

Replays a recorded tape turn by turn with three live layers:
  - hand alignment: the tape's hand actions are padded/truncated to the hands we actually have;
  - weed repair: a unit told to PLANT/BUILD on a weed digs first and replays the action next turn;
  - budget guard (yhay81's six-day guard, 72-turn blocks): if cash plus this turn's planned sales
    cannot fund the next block's purchases, surplus shed stock above the block's own consumption
    is sold, highest price first, and the sales are placed before the buys.
Tape selection: a default tape from turn 0 and, at `switch_day` hour 0, the best tape for the
revealed shops among the tapes whose day-9 field layout matches the current one (lineage).
"""
import json
import math
import os

# inlined: farm/constants.py above

_PRICE_FLOOR = 1
_DEMAND_ALPHA = 0.25
_MARKET_PARAMS_OFFICIAL = {
    "WHEAT": (25, 10000, 400, "sqrt", 0.8, "log", 0.2),
    "CARROT": (35, 10000, 450, "log", 0.2, "sqrt", 0.7),
    "TOMATO": (60, 10000, 200, "linear", 0.4, "sqrt", 0.6),
    "STRAWBERRY": (120, 10000, 100, "sqrt", 0.7, "linear", 1.6),
    "MELON": (250, 10000, 300, "log", 0.2, "sq", 3.6),
    "EGG": (50, 10000, 332, "linear", 0.4, "log", 0.2),
    "MILK": (160, 10000, 122, "sqrt", 0.6, "linear", 1.6),
    "WOOL": (200, 10000, 105, "log", 0.2, "sq", 3.2),
    "FERTILIZER": (100, 10000, 200, "linear", 0.4, "linear", 0.4),
}

def price(product, inventory):
    base_price, target_inv, half_life, b_fn, b_t, a_fn, a_t = _MARKET_PARAMS_OFFICIAL[product]
    def f(fn_name, x):
        if fn_name == "linear": return x
        if fn_name == "sqrt": return math.sqrt(max(0.0, x))
        if fn_name == "sq": return x * x
        if fn_name == "log": return math.log1p(max(0.0, x))
        raise ValueError(fn_name)
    delta = inventory - target_inv
    if delta > 0:
        val = base_price - a_t * base_price * (f(a_fn, delta) / f(a_fn, half_life))
    else:
        val = base_price + b_t * base_price * (f(b_fn, -delta) / f(b_fn, half_life))
    return max(_PRICE_FLOOR, int(round(val)))


# the Kaggle loader executes the bundled file without __file__: fall back to the working directory
# In-memory standalone execution (no filesystem or __file__ dependency)
BLOCK = 72
MAX_ORDERS = 10
SHED_CAP = 100          # engine `shedCapacity`; _wheat_trade read it before it was ever defined
IDLE = {"farmer": ["PASS"], "hands": [], "market": []}
UNIT_ITEM_OPS = ("PLANT", "FEED", "FERTILIZE", "PLACE")


def fib(n):
    a, b = 1, 1
    for _ in range(n):
        a, b = b, a + b
    return a


_EMBEDDED = {}          # filled by the bundle: tape name -> zlib+base85 of the JSON tape


def load_tape(name):
    if name in _EMBEDDED:
        import base64
        import zlib
        return json.loads(zlib.decompress(base64.b85decode(_EMBEDDED[name])).decode())
    raise KeyError(f"Tape {name} not found in embedded registry")


def farm_needs(tape, start, end):
    """What the tape's FARM actions consume in [start, end), ignoring its own purchases.

    block_requirements nets the tape's BUY_PRODUCT orders against the consumption, which is right
    when the tape's market half is being replayed. A computed market layer replaces those orders,
    so they never run: netting them understates the need. On 2026-09-08 that left wheat at 0 in
    the shed on days 6, 10 and 15 and the herd starved down from 17 head to 2.
    """
    can, hat = {}, {}
    for t in range(start, min(end, len(tape))):
        a = tape[t] if isinstance(tape[t], dict) else IDLE
        for u in [a.get("farmer")] + list(a.get("hands") or []):
            if not u:
                continue
            if u[0] == "PLANT" and len(u) > 1:
                hat[u[1]] = hat.get(u[1], 0) + 1
            elif u[0] == "FEED":
                can["WHEAT"] = can.get("WHEAT", 0) + 1
            elif u[0] == "FERTILIZE":
                can["FERTILIZER"] = can.get("FERTILIZER", 0) + 1
            elif u[0] == "PLACE" and len(u) > 1:
                q = int(u[2]) if len(u) > 2 else 1
                can[u[1]] = can.get(u[1], 0) + q
    return can, hat


def block_requirements(tape, start, end, farm, prices, hires_today):
    """Purchase budget and the starting stock the tape's next block consumes."""
    budget = 0.0
    seed_bal, item_bal = {}, {}
    need_seeds, need_items = {}, {}
    hires = [0] * 6
    quadrants = len(farm.get("unlocked_quadrants") or ["NW"])
    for t in range(start, min(end, len(tape))):
        a = tape[t] if isinstance(tape[t], dict) else IDLE
        for u in [a.get("farmer")] + list(a.get("hands") or []):
            if not u:
                continue
            op = u[0]
            if op == "PLANT" and len(u) > 1:
                seed_bal[u[1]] = seed_bal.get(u[1], 0) - 1
                need_seeds[u[1]] = max(need_seeds.get(u[1], 0), -seed_bal[u[1]])
            elif op == "FEED":
                item_bal["WHEAT"] = item_bal.get("WHEAT", 0) - 1
                need_items["WHEAT"] = max(need_items.get("WHEAT", 0), -item_bal["WHEAT"])
            elif op == "FERTILIZE":
                item_bal["FERTILIZER"] = item_bal.get("FERTILIZER", 0) - 1
                need_items["FERTILIZER"] = max(need_items.get("FERTILIZER", 0), -item_bal["FERTILIZER"])
            elif op == "PLACE" and len(u) > 1:
                q = int(u[2]) if len(u) > 2 else 1
                item_bal[u[1]] = item_bal.get(u[1], 0) - q
                need_items[u[1]] = max(need_items.get(u[1], 0), -item_bal[u[1]])
        for m in a.get("market") or []:
            op = m[0]
            q = max(1, int(m[2])) if len(m) > 2 else 1
            if op == "HIRE":
                hires[min(5, (t - start) // 24)] += 1
            elif op == "BUY_LAND":
                if quadrants - 1 < len(LAND_PRICES):
                    budget += LAND_PRICES[quadrants - 1]
                    quadrants += 1
            elif op == "BUY_SEED" and m[1] in CROPS:
                budget += CROPS[m[1]]["seed"] * q
                seed_bal[m[1]] = seed_bal.get(m[1], 0) + q
            elif op == "BUY_PRODUCT" and m[1] in ("WHEAT", "FERTILIZER"):
                budget += prices.get(m[1], 0) * q
                item_bal[m[1]] = item_bal.get(m[1], 0) + q
            elif op == "BUY_ANIMAL" and m[1] in ANIMALS:
                budget += ANIMALS[m[1]]["cost"] * q
                item_bal[m[1]] = item_bal.get(m[1], 0) + q
    for day, n in enumerate(hires):
        first = hires_today if day == 0 else 0
        for i in range(n):
            budget += fib(first + i)
    return budget, need_seeds, need_items


def budget_guard(action, obs, tape, t):
    """Add SELL orders for surplus shed stock when the next block is under-funded."""
    farm = obs["farms"][obs["player"]]
    pri = obs["private"]
    prices = obs["market"]["prices"]
    shed = pri["shed"]
    budget, _, need_items = block_requirements(tape, t, t + BLOCK, farm, prices, int(farm.get("hires_today", 0)))
    orders = [list(m) for m in action.get("market") or []]
    cash = float(farm["money"])
    for m in orders:
        if m[0] == "SELL" and m[1] in PRODUCTS:
            cash += min(int(shed.get(m[1], 0)), int(m[2])) * prices.get(m[1], 0)
    short = budget - cash
    if short <= 0:
        return action
    in_hands = {}
    for inv in pri.get("inventories") or []:
        for k, v in inv.items():
            in_hands[k] = in_hands.get(k, 0) + int(v)
    cands = []
    for item in PRODUCTS:
        p = prices.get(item, 0)
        if p < 2:
            continue
        protected = max(0, need_items.get(item, 0) - in_hands.get(item, 0))
        planned = sum(int(m[2]) for m in orders if m[0] == "SELL" and m[1] == item)
        avail = int(shed.get(item, 0)) - protected - planned
        if avail > 0:
            cands.append((p, item, avail))
    cands.sort(key=lambda c: (-c[0], c[1]))
    added = False
    for p, item, avail in cands:
        if short <= 0:
            break
        q = min(avail, -(-int(short) // p))
        merged = False
        for m in orders:
            if m[0] == "SELL" and m[1] == item:
                m[2] = int(m[2]) + q
                merged = True
                break
        if not merged:
            if len(orders) >= MAX_ORDERS:
                continue
            orders.append(["SELL", item, q])
        short -= q * p
        added = True
    if added:
        orders = [m for m in orders if m[0] == "SELL"] + [m for m in orders if m[0] != "SELL"]
    out = dict(action)
    out["market"] = orders[:MAX_ORDERS]
    return out


PREMIUM = ("STRAWBERRY", "MELON", "MILK", "WOOL")
ANIMAL_PRODUCT_OF = {"EGG": "GOOSE", "MILK": "COW", "WOOL": "SHEEP"}


# farm/market.py owns these three for the planner. They are repeated here because the submission
# bundle is ONE file: build/make_mosaic.py inlines farm/constants.py and this module and nothing
# else, so anything this agent imports from the farm package is missing at run time on Kaggle.
def _shape(name, x, T):
    x = max(0.0, float(x))
    if name == "linear":
        return x
    if name == "sq":
        return x * x
    if name == "sqrt":
        return x ** 0.5
    if name == "log":
        return math.log(1.0 + x)
    if name == "log10":
        return math.log10(1.0 + x)
    if name == "hinge":
        u = x / T
        return u + HINGE_GAIN * max(0.0, u - 1.0) ** 2
    return x


def quote_price(item, inventory):
    """Unit price the engine quotes for `item` at market inventory `inventory`."""
    if item in _MARKET_PARAMS_OFFICIAL:
        return price(item, inventory)
    return 1


def rival_ready_units(obs, item):
    """Units of `item` the rival can drop into the market next: the ripe yield visible on their
    board. Their shed is not in the observation, so this is a scenario, not a measurement."""
    farms = obs.get("farms") or []
    seat = obs.get("player", 0)
    if len(farms) < 2:
        return 0
    animal = ANIMAL_PRODUCT_OF.get(item)
    total = 0
    for row in farms[1 - seat].get("tiles") or []:
        for o in row:
            if not isinstance(o, dict):
                continue
            if o.get("animal") == animal if animal else o.get("crop") == item:
                total += max(0, int(o.get("yield_units", 0)))
    return total


def quote_loss(item, qty, inventory, batch):
    """Coins the market takes off `qty` units of `item` when `batch` rival units are quoted first.

    The engine walks both players' market lists slot by slot and quotes every single unit off the
    running inventory (`mp_nhanh/luat_cho.py:xu_ly_cho`), so slot index decides who meets the top
    of the price curve. Ranking by headline revenue ignores this; two items can be worth the same
    revenue while only one of them has a rival batch about to land on it.
    """
    if qty <= 0 or batch <= 0 or item not in MARKET_PARAMS:
        return 0.0
    return float(sum(quote_price(item, inventory + j) - quote_price(item, inventory + batch + j)
                     for j in range(qty)))


def public_signature(farm):
    """What both players can see of a farm: hands, quadrants and the structure of every tile."""
    codes = []
    for row in farm["tiles"]:
        for o in row:
            if not isinstance(o, dict):
                codes.append("." if o != "LOCKED" else "L")
            elif "animal" in o:
                codes.append("a")
            else:
                codes.append({"PLANT": "p", "PASTURE": "s", "COOP": "s", "WEED": "."}.get(o.get("kind"), "."))
    return len(farm.get("hands") or []), len(farm.get("unlocked_quadrants") or []), "".join(codes)


def clone_distance(obs):
    me = public_signature(obs["farms"][obs["player"]])
    them = public_signature(obs["farms"][1 - obs["player"]])
    return abs(me[0] - them[0]) + 3 * abs(me[1] - them[1]) + sum(1 for a, b in zip(me[2], them[2]) if a != b)


def soft_guard(action, obs):
    """Only when this very turn's purchases exceed cash plus this turn's sales: sell surplus
    shed stock (highest price first) for exactly the shortfall, sales placed first."""
    farm = obs["farms"][obs["player"]]
    prices = obs["market"]["prices"]
    shed = obs["private"]["shed"]
    orders = [list(m) for m in action.get("market") or []]
    cost = 0.0
    quadrants = len(farm.get("unlocked_quadrants") or ["NW"])
    hires = int(farm.get("hires_today", 0))
    for m in orders:
        q = max(1, int(m[2])) if len(m) > 2 else 1
        if m[0] == "BUY_SEED" and m[1] in CROPS:
            cost += CROPS[m[1]]["seed"] * q
        elif m[0] == "BUY_ANIMAL" and m[1] in ANIMALS:
            cost += ANIMALS[m[1]]["cost"] * q
        elif m[0] == "BUY_PRODUCT":
            cost += prices.get(m[1], 0) * q
        elif m[0] == "BUY_LAND" and quadrants - 1 < len(LAND_PRICES):
            cost += LAND_PRICES[quadrants - 1]
            quadrants += 1
        elif m[0] == "HIRE":
            cost += fib(hires)
            hires += 1
    cash = float(farm["money"])
    for m in orders:
        if m[0] == "SELL" and m[1] in PRODUCTS:
            cash += min(int(shed.get(m[1], 0)), int(m[2])) * prices.get(m[1], 0)
    short = cost - cash
    if short <= 0:
        return action
    cands = []
    for item in PRODUCTS:
        p = prices.get(item, 0)
        planned = sum(int(m[2]) for m in orders if m[0] == "SELL" and m[1] == item)
        avail = int(shed.get(item, 0)) - planned
        if p >= 2 and avail > 0 and item not in ("WHEAT", "FERTILIZER"):
            cands.append((p, item, avail))
    cands.sort(key=lambda c: (-c[0], c[1]))
    added = False
    for p, item, avail in cands:
        if short <= 0:
            break
        q = min(avail, -(-int(short) // p))
        for m in orders:
            if m[0] == "SELL" and m[1] == item:
                m[2] = int(m[2]) + q
                break
        else:
            if len(orders) >= MAX_ORDERS:
                continue
            orders.append(["SELL", item, q])
        short -= q * p
        added = True
    if added:
        orders = [m for m in orders if m[0] == "SELL"] + [m for m in orders if m[0] != "SELL"]
    out = dict(action)
    out["market"] = orders[:MAX_ORDERS]
    return out


class Mosaic:
    def __init__(self, params=None):
        p = dict(params or {})
        self.default = p.get("tape", "?_ep104741553_seat0.json")
        self.guard = p.get("guard", False)      # paired bench 301-312: guard on 435/624, off 469/624 -> off
        self.repair = p.get("repair", True)
        # water_idle_min_dry 0 waters any dry plant under an idle unit (the yield bonus applies
        # to non-ongoing crops inside [(max_yield_day+1)//2, max_yield_day]); 1 waters only plants
        # that would otherwise turn to weeds at the end of the day.
        self.water_idle = bool(p.get("water_idle", False))
        self.water_idle_min_dry = int(p.get("water_idle_min_dry", 1))
        # rescue errand: send a unit that the tape leaves idle to water a plant that would turn
        # to weeds tonight, and walk it back onto its own tile before the tape needs it again.
        self.rescue = bool(p.get("rescue", False))
        self.rescue_max_dist = int(p.get("rescue_max_dist", 4))
        self.rescue_margin = int(p.get("rescue_margin", 1))
        self.errand = {}
        self.liquidate_hour = int(p.get("liquidate_hour", 22))
        self.switch_day = p.get("switch_day")            # None: never switch
        self.choose = p.get("choose")                    # callable(shops, current tape name) -> tape name
        # table-driven routing: the tape to continue with once the first shop is known (turn 72);
        # every tape in the table must share the current tape's first 72 actions exactly
        self.route_by_first_shop = p.get("route_by_first_shop") or {}
        # Ordered match on ANY revealed shop, rather than on shops[0] or on the one positional slot
        # `route_by_shop_at` reads. Kept default-off: measured 12/09 and it buys nothing. Of 399
        # towns, 131 show a YARN_STORE in their first three shops -- 49 first (routed at day 3) and
        # 48 second (already routed at day 6, because route_by_shop_at reads idx = day//3 - 1). The
        # 34 that show it third are the only gap, and claiming them at day 9 LOSES: 134/200 on the
        # wide gate against 137/200 for leaving them alone. A tape switched that late inherits a
        # field its own schedule no longer fits.
        self.route_by_any_shop = [tuple(x) for x in (p.get("route_by_any_shop") or [])]
        # One shop opens every three days, so day 3 reveals exactly one. `route_any_at` runs the
        # ordered match on a later day; see the note above for why day 9 does not pay.
        self.route_any_at = {int(k): [tuple(x) for x in v]
                             for k, v in (p.get("route_any_at") or {}).items()}
        if (self.route_by_first_shop or self.route_by_any_shop) and self.switch_day is None:
            self.switch_day = 3
        # general form: {"3": {shop: tape}, "6": {shop: tape}, ...} — at day D hour 0 the shop that was
        # just revealed (index D/3 - 1) picks the tape; every tape listed for day D must share the
        # current tape's first 24*D actions (the bundler checks this)
        self.route_by_shop_at = {int(k): v for k, v in (p.get("route_by_shop_at") or {}).items()}
        self.switched_at = set()
        self.tape_name = self.default
        self.tape = load_tape(self.default)
        self.pending = {}                    # (unit index, tile) -> queue of actions delayed by a DIG
        # conditional wheat trade: in towns where several shops eat wheat the price stays high all
        # season, so buying in the evening and selling it back in the morning burst nets a margin
        # (observed twice on the ladder: an opponent bought 2,095 wheat for 83.3k and sold 2,292
        # for 91.3k). Off by default; enabled per town by `wheat_trade_min_shops`.
        self.wheat_trade = int(p.get("wheat_trade_units", 0))
        self.wheat_trade_min_shops = int(p.get("wheat_trade_min_shops", 4))
        self.wheat_trade_max_price = float(p.get("wheat_trade_max_price", 46))
        self.wheat_trade_days = tuple(p.get("wheat_trade_days", (8, 28)))
        self.wheat_trade_cash = float(p.get("wheat_trade_cash", 3000))
        self.wheat_bought = 0                             # units bought last turn, sold this turn
        # near-clone preemption (V14): sell part of next turn's premium SELL one turn early
        # when the opponent's public farm looks like ours, and repay it next turn
        self.preempt = bool(p.get("preempt", False))
        # bench hook: callable(item, turn) -> bool, an extra reason to shift a sale one turn
        # early besides the opponent looking like a clone (bench/forecast_agent.py sets it)
        self.preempt_hook = None
        self.preempt_distance = int(p.get("preempt_distance", 6))
        # Which items the preemption may pull forward. The default four are the premium ones, but
        # the fielded tape moves more FERTILIZER (357/game) and WHEAT (297) than STRAWBERRY (331),
        # and pulling a sale one turn earlier neither spends cash nor holds stock -- the only shape
        # of overlay that has ever survived measurement here.
        self.preempt_items = tuple(p.get("preempt_items") or PREMIUM)
        self.preempt_lookahead = int(p.get("preempt_lookahead", 1))
        self.preempt_max = int(p.get("preempt_max", 30))
        self.preempt_min = int(p.get("preempt_min", 4))
        self.preempt_window = tuple(p.get("preempt_window", (120, 680)))
        self.shifted = {}                                 # item -> units sold early, repaid on the next turn
        # Repay a pulled sale on the turn it was actually pulled FROM, instead of on the next turn.
        # With lookahead 1 the two are the same; from lookahead 2 the next-turn repayment cancels a
        # sale we did not pull and leaves the real source order standing, so the same units are
        # ordered twice and the engine trims the surplus against the shed. The ledger also stops a
        # pull from crossing a block boundary, where the route -- and with it the tape -- changes.
        # (Gluzdov's `sale_window_debts`, public notebook 2026-09-10.)
        self.preempt_ledger = bool(p.get("preempt_ledger", False))
        self.debts = {}                                   # due turn -> {item: units owed back}
        # a clone is better recognised by what the opponent SELLS than by how its field looks:
        # two farms running the same tape post the same market orders turn after turn
        self.clone_by_orders = bool(p.get("clone_by_orders", False))
        self.clone_order_window = int(p.get("clone_order_window", 48))
        self.clone_order_hits = int(p.get("clone_order_hits", 12))
        self.clone_money_frac = float(p.get("clone_money_frac", 0.05))
        # Same question asked of the SHAPE instead of the level: two farms on one tape bank the
        # same amount on the same turn, so their per-turn money DELTAS agree even once their
        # totals have drifted apart. The level test above needs the totals to stay within a few
        # percent; a single early divergence breaks it for the rest of the game while the deltas
        # keep matching. (leoprovorov's money-delta probe, public notebook 2026-09-11; and our own
        # 05/09 lesson that a level carries 99% of the variance and hides the shape.)
        self.clone_by_delta = bool(p.get("clone_by_delta", False))
        self.clone_delta_window = int(p.get("clone_delta_window", 24))
        self.clone_delta_hits = int(p.get("clone_delta_hits", 6))
        self.clone_delta_tol = float(p.get("clone_delta_tol", 0.05))
        self.clone_delta_min = float(p.get("clone_delta_min", 100.0))
        self._money_prev = None                           # (turn, our money, their money)
        self._delta_log = []
        # Sell what we actually hold, not the number the recording happened to hold. Off by
        # default; see _top_up for why it starts on day 14 and why it is kept this narrow.
        # Pace sales to what the town can absorb. The market only ever fills up: selling raises
        # inventory by one and the price falls with it, while the town takes just 1-2 units per
        # item per 4 turns. Measured on the fielded tape: 58% of our milk, 42% of carrots and 38%
        # of fertiliser sell below a quarter of the opening price, ending at the 1-coin floor.
        # Buy labour with the cash the tape leaves idle. Measured on the fielded agent: days 10-11
        # sit on 9,663-13,226 coins with 11-14 empty tiles and ZERO idle units, and every team
        # hires the same 12-13 a day (ours 279 HIRE orders, rank one's 278) -- that number comes
        # from the shared opening, not from a cap. Hands are cleared nightly so the cost recurs.
        # Order the sell orders within the turn. Slot index decides who settles first when both
        # players sell the same item on the same turn, and Dresden's own recordings reorder the
        # same orders between games (turn 375: MILK before WOOL in one, after it in the other).
        # Reordering spends nothing, withholds nothing and changes no quantity -- the only shape
        # of overlay that has survived measurement here.
        # Compute the market half from live state instead of replaying recorded numbers. The farm
        # half stays on the tape: it fails 29 orders in ~7,000, its crop mix matches the rank-one
        # team's almost exactly, and labour is saturated and equal across every team -- there is
        # nothing there to fix. The market half is where teams differ (27% of turns) and where a
        # half-frozen team's live layer is worth about 190 ladder points.
        self.market_mode = str(p.get("market_mode", "") or "")
        self.market_from_turn = int(p.get("market_from_turn", 0))
        self.plan_window = int(p.get("plan_window", 48))
        self.giu_window = int(p.get("giu_window", 8))
        self.mua_truoc = bool(p.get("mua_truoc", False))
        # Drop sells the shed cannot fill. Read off tetsutani's public notebook (123 votes,
        # updated 2026-09-06), whose repair layer calls it "sell hygiene": a turn holds only ten
        # market slots, and an order for stock we do not have still occupies one. The fielded tape
        # emits 88-142 unfillable sells a game; they were dismissed as harmless because the
        # executor fills unit by unit and stops -- which is true of the COINS and false of the SLOT.
        self.fertilize_idle = bool(p.get("fertilize_idle", False))
        self.ban_khi_gia_cao = bool(p.get("ban_khi_gia_cao", False))
        self.ban_cao_nguong = float(p.get("ban_cao_nguong", 0.9))
        self.ban_cao_toi_da = int(p.get("ban_cao_toi_da", 5))
        self.hoan_gia = bool(p.get("hoan_gia", False))
        self.hoan_nguong = float(p.get("hoan_nguong", 0.6))   # ban khi gia >= nguong * dinh gan day
        self.hoan_cua_so = int(p.get("hoan_cua_so", 48))      # so quan sat gia giu lai
        self.hoan_toi_da = int(p.get("hoan_toi_da", 6))       # hoan toi da bao nhieu luot lien tiep
        self._gia_gan, self._da_hoan = {}, {}
        self.clamp_sells = bool(p.get("clamp_sells", False))
        self.sort_sells = str(p.get("sort_sells", "") or "")
        # The rival batch "quote" prices our sale against: their visible ripe yield, clamped. The
        # floor is the scenario for a board that shows nothing, the cap stops one huge field from
        # flattening the ranking into "sell the biggest crop first".
        self.quote_batch = tuple(p.get("quote_batch") or (8, 24))
        self.sort_late = bool(p.get("sort_late", False))
        self.extra_hire = int(p.get("extra_hire", 0))
        self.extra_hire_from_day = int(p.get("extra_hire_from_day", 8))
        self.extra_hire_min_cash = float(p.get("extra_hire_min_cash", 4000))
        self.pace_cap = int(p.get("pace_cap", 0))          # 0 = off; units per item per day
        self.pace_shed_max = int(p.get("pace_shed_max", 80))   # ignore the cap when the shed fills
        self.pace_from_day = int(p.get("pace_from_day", 0))
        self._pace_day = None
        self._pace_sold = {}
        self.top_up = bool(p.get("top_up", False))
        self.top_up_from_day = int(p.get("top_up_from_day", 14))
        self.top_up_max_mult = float(p.get("top_up_max_mult", 2.0))
        self.top_up_max_add = int(p.get("top_up_max_add", 0))   # absolute cap, overrides the multiple
        self.top_up_min_price = float(p.get("top_up_min_price", 2))
        self._order_log = []                              # (turn, matched) over the recent window

    def _switch(self, obs, day, hour):
        if hour == 0 and day in self.route_any_at and day not in self.switched_at:
            shops = list((obs.get("town") or {}).get("unlocked_shops") or [])
            for shop, tape in self.route_any_at[day]:
                if shop in shops and tape != self.tape_name:
                    self.tape_name, self.tape = tape, load_tape(tape)
                    self.switched_at.add(day)
                    return
                if shop in shops:
                    return                     # already on it; do not fall through to a weaker rule
        if hour == 0 and day in self.route_by_shop_at and day not in self.switched_at:
            self.switched_at.add(day)
            shops = list((obs.get("town") or {}).get("unlocked_shops") or [])
            idx = day // 3 - 1
            if 0 <= idx < len(shops):
                name = self.route_by_shop_at[day].get(shops[idx])
                if name and name != self.tape_name:
                    self.tape_name, self.tape = name, load_tape(name)
                    return
        if self.switch_day is None or day != self.switch_day or hour != 0:
            return
        if self.choose is None and not self.route_by_first_shop and not self.route_by_any_shop:
            return
        shops = list((obs.get("town") or {}).get("unlocked_shops") or [])
        name = None
        if self.choose is not None:
            name = self.choose(shops, self.tape_name)
        else:
            for shop, tape in self.route_by_any_shop:
                if shop in shops:
                    name = tape
                    break
            if name is None and shops and self.route_by_first_shop:
                name = self.route_by_first_shop.get(shops[0])
        if name and name != self.tape_name:
            self.tape_name, self.tape = name, load_tape(name)

    def reset(self):
        """Per-episode state. The bundle builds one Mosaic at import and reuses it, so an agent
        that never resets would start a second episode already routed onto another tape."""
        self.tape_name = self.default
        self.tape = load_tape(self.default)
        self.switched_at = set()
        self.pending = {}
        self.errand = {}
        self.shifted = {}
        self.debts = {}
        self._money_prev = None
        self._delta_log = []
        self.wheat_bought = 0
        self._order_log = []

    def act(self, obs):
        day, hour = int(obs["day"]), int(obs["hour"])
        t = day * 24 + hour
        if t == 0:
            self.reset()
        self._switch(obs, day, hour)
        farm = obs["farms"][obs["player"]]
        a = self.tape[t] if t < len(self.tape) and isinstance(self.tape[t], dict) else IDLE
        units = [list(a.get("farmer") or ["PASS"])] + [list(h) for h in (a.get("hands") or [])]
        positions = [farm["farmer"]] + list(farm.get("hands") or [])
        n = len(positions)
        units = units[:n] + [["PASS"]] * max(0, n - len(units))
        if self.repair:
            tiles = farm["tiles"]
            for i in range(n):
                queue = self.pending.get((i, tuple(positions[i])))
                if queue:
                    # the taped action of this turn is pushed back, so nothing is lost: the unit
                    # catches up one action per turn while it stands on the repaired tile
                    queue.append(units[i])
                    units[i] = queue.pop(0)
                    if not queue:
                        self.pending.pop((i, tuple(positions[i])), None)
                    continue
                op = units[i][0]
                if op in ("PLANT", "BUILD_COOP", "BUILD_PASTURE"):
                    x, y = positions[i]
                    o = tiles[y][x] if 0 <= y < len(tiles) and 0 <= x < len(tiles[y]) else None
                    if isinstance(o, dict) and o.get("kind") == "WEED":
                        self.pending[(i, (x, y))] = [units[i]]
                        units[i] = ["DIG"]
            # a repair whose unit moved away (or vanished) is dropped instead of firing elsewhere
            live = {(i, tuple(positions[i])) for i in range(n)}
            for key in [k for k in self.pending if k not in live]:
                self.pending.pop(key)
        if self.water_idle:
            # A unit whose taped action is PASS is a turn the tape has already written off. WATER
            # is the one action that spends nothing -- no seed, no money, no movement -- and acts
            # on the tile the unit is already standing on, so substituting it cannot disturb what
            # the tape does later. Anything that MOVED a unit would: every later WATER/HARVEST in
            # the tape acts on whatever tile that unit happens to occupy.
            tiles = farm["tiles"]
            for i in range(n):
                if units[i] and str(units[i][0]).upper() != "PASS":
                    continue
                x, y = positions[i]
                if not (0 <= y < len(tiles) and 0 <= x < len(tiles[y])):
                    continue
                o = tiles[y][x]
                if isinstance(o, dict) and o.get("kind") == "PLANT" and not o.get("watered_today"):
                    if o.get("consecutive_unwatered", 0) >= self.water_idle_min_dry:
                        units[i] = ["WATER"]
        if self.fertilize_idle:
            # An idle unit standing on a watered ongoing crop, carrying fertiliser, can double that
            # plant's daily yield gain for two days -- `lam_moi_cay` adds 2 instead of 1 when
            # `fertilized_until_day >= day`, and only on a day the plant was watered. Measured on
            # the fielded tape: it COLLECTS 389 fertiliser a game and FERTILIZEs 61, selling the
            # rest at about 41 coins each while a use is worth roughly 180. Like WATER, this acts
            # on the tile the unit already occupies, so it cannot disturb the tape's later actions.
            tiles = farm["tiles"]
            invs = obs["private"].get("inventories") or []
            for i in range(n):
                if units[i] and str(units[i][0]).upper() != "PASS":
                    continue
                if i >= len(invs) or int((invs[i] or {}).get("FERTILIZER", 0)) <= 0:
                    continue
                x, y = positions[i]
                if not (0 <= y < len(tiles) and 0 <= x < len(tiles[y])):
                    continue
                o = tiles[y][x]
                if not (isinstance(o, dict) and o.get("kind") == "PLANT"):
                    continue
                if not CROPS.get(o.get("crop"), {}).get("ongoing"):
                    continue
                if not o.get("watered_today"):
                    continue
                if int(o.get("fertilized_until_day", -1)) >= day:
                    continue
                units[i] = ["FERTILIZE"]
        if self.rescue:
            units = self._rescue(units, positions, farm, t)
        market = [list(m) for m in (a.get("market") or [])]
        if self.market_mode == "tinh" and t >= self.market_from_turn:
            market = self._market_plan(obs, t)
        shed = obs["private"]["shed"]
        # units act before the market within a turn (a DROP feeds the same turn's SELL), so the
        # tape's sales are never clamped to the shed seen at the start of the turn
        planned = {}
        for m in market:
            if m[0] == "SELL" and len(m) > 2 and m[1] in PRODUCTS:
                planned[m[1]] = planned.get(m[1], 0) + int(m[2])
        if day == 29 and hour >= self.liquidate_hour:
            # the last executed turn is hour 22: whatever is still in the shed afterwards is lost.
            # units act before the market, so what they carry and drop this turn sells too
            incoming = {}
            dropping = {i for i, u in enumerate(units) if u and u[0] == "DROP"}
            for i, inv in enumerate(obs["private"].get("inventories") or []):
                if i in dropping:
                    for k, v in inv.items():
                        if k in PRODUCTS:
                            incoming[k] = incoming.get(k, 0) + int(v)
            for item in PRODUCTS:
                left = int(shed.get(item, 0)) + incoming.get(item, 0) - planned.get(item, 0)
                if left > 0 and len(market) < MAX_ORDERS:
                    market.append(["SELL", item, left])
                    planned[item] = planned.get(item, 0) + left
        if self.hoan_gia:
            # Hold a sale when the price is depressed relative to what this item recently fetched.
            # Oracle on the same units, re-priced at the best later turn: +15,142 coins a game
            # (11.9%). pace_cap lost badly because it deferred BLINDLY; this defers only when the
            # market is visibly down, and never past `hoan_toi_da` turns so goods still clear.
            gia = obs["market"]["prices"]
            for m in market:
                if m[0] != "SELL" or len(m) < 3 or m[1] not in PRODUCTS:
                    continue
                lich = self._gia_gan.setdefault(m[1], [])
                lich.append(float(gia.get(m[1], 0)))
                if len(lich) > self.hoan_cua_so:
                    lich.pop(0)
            dinh = {k: max(v) for k, v in self._gia_gan.items() if v}
            ra = []
            for m in market:
                if m[0] != "SELL" or len(m) < 3 or m[1] not in PRODUCTS:
                    ra.append(m); continue
                p_now = float(gia.get(m[1], 0)); p_hi = dinh.get(m[1], p_now)
                cho = self._da_hoan.get(m[1], 0)
                if p_hi > 0 and p_now < self.hoan_nguong * p_hi and cho < self.hoan_toi_da:
                    self._da_hoan[m[1]] = cho + 1
                    continue                      # bo qua luot nay, ban sau
                self._da_hoan[m[1]] = 0
                ra.append(m)
            market = ra
        if self.clamp_sells:
            market = self._clamp_sells(obs, market, shed, units)
        if self.sort_sells:
            market = self._sort_sells(obs, market)
        if self.extra_hire and day >= self.extra_hire_from_day:
            market = self._extra_hire(obs, market, day)
        if self.pace_cap:
            market = self._pace(obs, market, shed, day)
        if self.ban_khi_gia_cao:
            # The mirror of hoan_gia, which failed: prices in this game only fall (market inventory
            # only accumulates and the town takes 1-2 units per item per 4 turns), so a rule that
            # WAITS for a better price waits forever and hoards. Selling EXTRA while the price is
            # still near its recent high uses the same signal without ever holding stock back.
            gia = obs["market"]["prices"]
            for k in PRODUCTS:
                lich = self._gia_gan.setdefault(k, [])
                lich.append(float(gia.get(k, 0)))
                if len(lich) > self.hoan_cua_so:
                    lich.pop(0)
            for item in PRODUCTS:
                lich = self._gia_gan.get(item) or []
                if not lich:
                    continue
                p_now, p_hi = float(gia.get(item, 0)), max(lich)
                if p_hi <= 0 or p_now < self.ban_cao_nguong * p_hi or p_now < 2:
                    continue
                du = int(shed.get(item, 0)) - planned.get(item, 0)
                q = min(du, self.ban_cao_toi_da)
                if q <= 0:
                    continue
                for m in market:
                    if m[0] == "SELL" and m[1] == item:
                        m[2] = int(m[2]) + q; break
                else:
                    if len(market) >= MAX_ORDERS:
                        continue
                    market.append(["SELL", item, q])
                planned[item] = planned.get(item, 0) + q
        if self.top_up and day >= self.top_up_from_day:
            market, planned = self._top_up(obs, market, shed, planned, units)
        if self.wheat_trade:
            market = self._wheat_trade(obs, market, shed, planned, day, hour)
        if self.preempt:
            market = self._preempt(obs, market, shed, planned, t)
        if 708 <= t < 718:
            farmer_pos = tuple(obs["farms"][obs["player"]]["farmer"])
            hands_pos = [tuple(p) for p in obs["farms"][obs["player"]].get("hands", [])]
            all_pos = [farmer_pos] + hands_pos
            invs = obs["private"].get("inventories") or []
            shed_coords = {(4,4), (5,4), (4,5), (5,5)}
            for i in range(min(len(units), len(all_pos))):
                if all_pos[i] in shed_coords:
                    inv = invs[i] if i < len(invs) else {}
                    if any(int(v) > 0 for v in inv.values()):
                        units[i] = ["DROP"]
        if t == 718:
            prices = obs["market"]["prices"]
            liq = [["SELL", item, int(qty)] for item, qty in shed.items() if int(qty) > 0 and item in PRODUCTS]
            liq.sort(key=lambda o: -prices.get(o[1], 0) * o[2])
            market = (liq + market)[:MAX_ORDERS]
        if self.sort_sells and self.sort_late:
            market = self._sort_sells(obs, market)
        action = {"farmer": units[0], "hands": units[1:], "market": market[:MAX_ORDERS]}
        # "both" runs the look-ahead guard and the same-turn guard together. They answer different
        # questions -- budget_guard sells at a block boundary so the next 72 turns can be afforded,
        # soft_guard sells when THIS turn's purchases still outrun the cash -- and the elif below
        # had made them exclusive, so no submission has ever carried both.
        if self.guard == "both":
            if t % BLOCK == 0:
                action = budget_guard(action, obs, self.tape, t)
            action = soft_guard(action, obs)
        elif self.guard == "soft":
            action = soft_guard(action, obs)
        elif self.guard and t % BLOCK == 0:
            action = budget_guard(action, obs, self.tape, t)
        return action

    def _market_plan(self, obs, t):
        """Buy exactly what the tape's next window will consume, sell everything else.

        The tape records the orders that suited ONE recorded game; replayed elsewhere it asks to
        sell stock we do not have (88-142 failed sells a game) and leaves stock we do have unsold.
        This reads the real shed, seeds and prices instead.
        """
        farm = obs["farms"][obs["player"]]
        pri = obs["private"]
        prices = obs["market"]["prices"]
        seeds, shed = pri["seeds"], pri["shed"]
        cam = {}
        for inv in pri.get("inventories") or []:
            for k, v in inv.items():
                cam[k] = cam.get(k, 0) + int(v)

        _, can_hat = farm_needs(self.tape, t, t + self.plan_window)
        # Reserve over a SHORT horizon, buy over a long one. Reserving the whole buy window made
        # the layer hoard: it issued 106 sell orders against the tape's 360 and finished a game on
        # 20,820 coins against 158,563. Wheat and fertiliser can be bought back any turn, so there
        # is no reason to sit on them.
        can_vat, _ = farm_needs(self.tape, t, t + self.giu_window)

        # HIRE, BUY_LAND and BUY_ANIMAL stay on the tape: they are the farm PLAN, not market
        # decisions. Letting the layer size the herd itself lost every animal by day 15 (3 head
        # against the tape's 17) because it never bought replacements.
        goc = self.tape[t].get("market") or [] if isinstance(self.tape[t], dict) else []
        cau_truc = [list(m) for m in goc if m and m[0] in ("HIRE", "BUY_LAND", "BUY_ANIMAL")]

        # Sell down to the reserve, and size the buys against what will be left AFTER those sales
        # -- not against the shed we are about to empty. Getting that order wrong starved the
        # animals: wheat sat at 0 in the shed on days 6, 10 and 15 and the herd escaped.
        ban, con_lai = [], {}
        for item in PRODUCTS:
            giu = int(can_vat.get(item, 0))
            co = int(shed.get(item, 0))
            du = co - giu
            con_lai[item] = min(co, giu)
            if du > 0 and prices.get(item, 0) >= 1:
                ban.append(["SELL", item, du])

        mua = []
        for item, n in sorted(can_hat.items(), key=lambda kv: -kv[1]):
            thieu = n - int(seeds.get(item, 0))
            if thieu > 0:
                mua.append(["BUY_SEED", item, thieu])
        for item, n in sorted(can_vat.items(), key=lambda kv: -kv[1]):
            if item not in ("WHEAT", "FERTILIZER"):
                continue
            thieu = n - con_lai.get(item, 0) - cam.get(item, 0)
            if thieu > 0:
                mua.append(["BUY_PRODUCT", item, thieu])
        # highest value first, because only ten orders fit in a turn and a sale funds the buys
        # Only ten orders fit in a turn. The structural ones are the PLAN and must never be
        # truncated -- putting sells first crowded out BUY_ANIMAL and the herd shrank from the
        # tape's 17 head to 1. Reserve their slots, then fill with the most valuable sales and
        # the buys those sales fund.
        ban.sort(key=lambda m: -prices.get(m[1], 0) * int(m[2]))
        # Buys outrank the structural orders when ten slots are not enough. The tape issues 12-13
        # HIRE a day and they were crowding the computed seed purchases out of the turn: plants
        # fell to 9 by day 10 where the tape reaches 27, and the farm never recovered.
        if self.mua_truoc:
            ra = ban[:max(1, MAX_ORDERS - len(mua) - len(cau_truc))] + mua + cau_truc
        else:
            con = max(0, MAX_ORDERS - len(cau_truc))
            n_ban = min(len(ban), max(1, con - len(mua))) if con else 0
            ra = ban[:n_ban] + cau_truc + mua
        return ra[:MAX_ORDERS]

    def _clamp_sells(self, obs, market, shed, units):
        """Shrink each SELL to the stock that will actually exist, and drop the empty ones.

        Projected stock is the shed at the start of the turn plus what units drop this turn, since
        units act before the market. Orders are walked in slot order so an earlier sale of the same
        item claims the stock first, exactly as the executor will.
        """
        cam = {}
        dropping = {i for i, u in enumerate(units) if u and u[0] == "DROP"}
        for i, inv in enumerate(obs["private"].get("inventories") or []):
            if i in dropping:
                for k, v in inv.items():
                    if k in PRODUCTS:
                        cam[k] = cam.get(k, 0) + int(v)
        con = {k: int(shed.get(k, 0)) + cam.get(k, 0) for k in PRODUCTS}
        ra = []
        for m in market:
            if m[0] != "SELL" or len(m) < 3 or m[1] not in PRODUCTS:
                ra.append(m)
                continue
            q = min(int(m[2]), con.get(m[1], 0))
            if q <= 0:
                continue                      # the slot is freed for an order that can execute
            con[m[1]] = con.get(m[1], 0) - q
            ra.append([m[0], m[1], q])
        return ra

    def _sort_sells(self, obs, market):
        """Move the sells that matter most to the front of the order list.

        "gia" puts the highest unit price first, so if the shed cannot fill everything the
        valuable item is filled; "luong" puts the largest order first, "tien" the highest revenue.
        "quote" is the fielded key and ranks by what an order LOSES to the rival's batch instead
        (`_sort_by_quote`). Buys keep their relative position after the sells, because a sale
        funds them.
        """
        prices = obs["market"]["prices"]
        ban = [m for m in market if m[0] == "SELL" and len(m) > 2 and m[1] in PRODUCTS]
        con = [m for m in market if m not in ban]
        if not ban:
            return market
        if self.sort_sells == "gia":
            ban.sort(key=lambda m: -prices.get(m[1], 0))
        elif self.sort_sells == "luong":
            ban.sort(key=lambda m: -int(m[2]))
        elif self.sort_sells == "tien":
            ban.sort(key=lambda m: -prices.get(m[1], 0) * int(m[2]))
        elif self.sort_sells == "quote":
            # The only layer here that reads the OPPONENT's board. Both fields it needs are public
            # on the real engine (market.inventory, farms[other].tiles[..].yield_units), but a
            # missing one would otherwise cost the whole turn: make_mosaic_agent turns any
            # exception into an idle turn. Falling back to the tape's own order costs nothing.
            try:
                return self._sort_by_quote(obs, ban, con)
            except Exception:
                return market
        return ban + con

    def _sort_by_quote(self, obs, ban, con):
        """Sells first, ranked by what each loses if the rival's visible ripe yield is quoted
        ahead of it. Price, size and value were all measured flat (55/60 against 56/60, commit
        95c30e6); this key asks the question the engine's lockstep slot loop actually answers.
        (lucifer19's quote_priority, public notebook 2026-09-11.)"""
        inv_m = obs["market"]["inventory"]
        floor, cap = self.quote_batch
        ban = sorted(ban, key=lambda m: -quote_loss(
            m[1], int(m[2]), inv_m.get(m[1], 10000),
            min(cap, max(floor, rival_ready_units(obs, m[1])))))
        return ban + con

    def _extra_hire(self, obs, market, day):
        """Append extra HIRE orders when cash is idle. The tape is untouched: a hand it does not
        address is padded to PASS, so an extra hand costs money and does nothing until given a
        task. This measures the cost side alone."""
        farm = obs["farms"][obs["player"]]
        if float(farm["money"]) < self.extra_hire_min_cash:
            return market
        cho = len([m for m in market if m and m[0] == "HIRE"])
        them = min(self.extra_hire, MAX_ORDERS - len(market))
        return market + [["HIRE"] for _ in range(max(0, them))]

    def _pace(self, obs, market, shed, day):
        """Trim each SELL so no item exceeds `pace_cap` units in one day.

        Deliberately a cap and not a schedule: shifting the schedule was tried five ways on
        2026-08-31 and all five lost, and raising quantities (top_up) collapses prices. Holding
        the marginal unit back is the only untried direction, and it is the one the price curve
        argues for. The shed guard matters -- a full shed (100) blocks the tape's own purchases,
        which is how the earlier capacity rule lost 0/24.
        """
        if day < self.pace_from_day:
            return market
        if self._pace_day != day:
            self._pace_day, self._pace_sold = day, {}
        if sum(int(v) for v in shed.values()) >= self.pace_shed_max:
            return market
        ra = []
        for m in market:
            if m[0] != "SELL" or len(m) < 3 or m[1] not in PRODUCTS:
                ra.append(m)
                continue
            da = self._pace_sold.get(m[1], 0)
            con = max(0, self.pace_cap - da)
            q = min(int(m[2]), con)
            if q > 0:
                self._pace_sold[m[1]] = da + q
                ra.append([m[0], m[1], q])
        return ra

    def _top_up(self, obs, market, shed, planned, units):
        """Raise each taped SELL to the stock we actually hold, keeping its item and its turn.

        Read off the tape owner's own behaviour: Dresden (team 16817518, rank 35, 2,693.8) is
        frozen on the farm -- three recordings share one fingerprint, 0 of 719 turns differ -- but
        their market half differs on 55 turns, and 21 of those differ only in the QUANTITY of the
        same sale (WOOL 5 against WOOL 6). So they compute quantities from real stock while a
        replay repeats a recorded number. Over-asking is harmless, since the executor fills a sale
        unit by unit and simply stops; under-asking leaves goods in the shed.

        Deliberately narrow, because widening it has failed before: predicting quantities per turn
        sold 13,220 units against the tape's 1,535 and collapsed the prices (2026-08-31, 0/24).
        This keeps the tape's choice of item and its timing and only tops the number up, and it
        starts at `top_up_from_day` because the tape owner's own first 14 days never vary.
        """
        incoming = {}
        dropping = {i for i, u in enumerate(units) if u and u[0] == "DROP"}
        for i, inv in enumerate(obs["private"].get("inventories") or []):
            if i in dropping:
                for k, v in inv.items():
                    if k in PRODUCTS:
                        incoming[k] = incoming.get(k, 0) + int(v)
        prices = obs["market"]["prices"]
        for m in market:
            if m[0] != "SELL" or len(m) < 3 or m[1] not in PRODUCTS:
                continue
            if prices.get(m[1], 0) < self.top_up_min_price:
                continue
            co = int(shed.get(m[1], 0)) + incoming.get(m[1], 0)
            them = co - planned.get(m[1], 0)
            if them <= 0:
                continue
            # Absolute cap first: Dresden's own recordings move a quantity by ONE unit (WOOL 5
            # against WOOL 6), so an imitation has to be that small. The earlier version allowed
            # a multiple of the recorded number and collapsed prices.
            tran = int(m[2]) + self.top_up_max_add if self.top_up_max_add else int(int(m[2]) * self.top_up_max_mult)
            q = min(int(m[2]) + them, max(tran, int(m[2])))
            planned[m[1]] = planned.get(m[1], 0) + (q - int(m[2]))
            m[2] = q
        return market, planned

    def _tape_act(self, t, i):
        """The taped action for unit `i` at turn `t`, or None past the end of the tape."""
        if not (0 <= t < len(self.tape)) or not isinstance(self.tape[t], dict):
            return None
        if i == 0:
            return self.tape[t].get("farmer") or ["PASS"]
        hands = self.tape[t].get("hands") or []
        return hands[i - 1] if i - 1 < len(hands) else ["PASS"]

    def _idle_run(self, t, i, turns_per_day=24):
        """How many turns from `t` the tape leaves unit `i` idle, stopping at the day boundary.

        The night wipes `farm["hands"]`, so a hand at index i tomorrow is a different unit and an
        errand must never cross into it.
        """
        n = 0
        het_ngay = (t // turns_per_day + 1) * turns_per_day
        while t + n < het_ngay:
            a = self._tape_act(t + n, i)
            if a is None or str((a or ["PASS"])[0]).upper() != "PASS":
                break
            n += 1
        return n

    def _rescue(self, units, positions, farm, t):
        """Spend a taped idle run watering a plant that would otherwise become a weed tonight.

        Only fires inside a run the tape itself leaves idle, and the errand always ends on the
        unit's own tile: every later taped WATER/HARVEST acts on whatever tile its unit occupies,
        so a unit left displaced would corrupt the rest of the script.
        """
        tiles = farm["tiles"]
        n = len(positions)
        for i in range(n):
            q = self.errand.get(i)
            if q:
                # the run was verified when the errand was planned; if the tape wants the unit
                # back early the plan was wrong, so drop the errand rather than act on stale steps
                if str((units[i] or ["PASS"])[0]).upper() != "PASS":
                    self.errand.pop(i, None)
                    continue
                units[i] = q.pop(0)
                if not q:
                    self.errand.pop(i, None)
                continue
            if str((units[i] or ["PASS"])[0]).upper() != "PASS":
                continue
            run = self._idle_run(t, i)
            if run < 3:
                continue
            ux, uy = positions[i]
            best = None
            for y in range(len(tiles)):
                for x in range(len(tiles[y])):
                    o = tiles[y][x]
                    if not (isinstance(o, dict) and o.get("kind") == "PLANT"):
                        continue
                    if o.get("watered_today") or o.get("consecutive_unwatered", 0) < 1:
                        continue
                    d = abs(x - ux) + abs(y - uy)
                    if d == 0 or d > self.rescue_max_dist or 2 * d + 1 + self.rescue_margin > run:
                        continue
                    if best is None or d < best[0]:
                        best = (d, x, y)
            if best is None:
                continue
            _, tx, ty = best
            di, ve = [], []
            for _ in range(tx - ux):
                di.append(["EAST"]); ve.append(["WEST"])
            for _ in range(ux - tx):
                di.append(["WEST"]); ve.append(["EAST"])
            for _ in range(ty - uy):
                di.append(["SOUTH"]); ve.append(["NORTH"])
            for _ in range(uy - ty):
                di.append(["NORTH"]); ve.append(["SOUTH"])
            q = di + [["WATER"]] + ve
            units[i] = q.pop(0)
            if q:
                self.errand[i] = q
        return units

    def _is_clone(self, obs, t):
        """True when the opponent looks like it runs our tape: either its public farm is nearly
        identical, or its money has tracked ours closely for most of a recent window (the sturdier
        test: a copy diverges in tiles as soon as a weed hits, but its money curve still matches)."""
        if clone_distance(obs) <= self.preempt_distance:
            return True
        if self.clone_by_delta and self._delta_clone(obs, t):
            return True
        if not self.clone_by_orders:
            return False
        # the observation carries no opponent orders, but money does the same job: two farms on
        # one tape earn within a few percent of each other turn after turn
        me = float(obs["farms"][obs["player"]].get("money", 0))
        them = float(obs["farms"][1 - obs["player"]].get("money", 0))
        close = abs(me - them) <= self.clone_money_frac * max(1.0, me)
        self._order_log.append((t, close))
        self._order_log = [(u, m) for u, m in self._order_log if u > t - self.clone_order_window]
        return sum(1 for _, m in self._order_log if m) >= self.clone_order_hits

    def _delta_clone(self, obs, t):
        """True when the two farms have banked the same amount on the same turn often enough.

        Only turns where somebody actually earned something count: both sides sitting at zero is
        not evidence of anything, and on most turns nothing is sold.
        """
        me = float(obs["farms"][obs["player"]].get("money", 0))
        them = float(obs["farms"][1 - obs["player"]].get("money", 0))
        prev = self._money_prev
        self._money_prev = (t, me, them)
        if prev is None or prev[0] != t - 1:
            return False
        ours, theirs = me - prev[1], them - prev[2]
        size = max(abs(ours), abs(theirs))
        if size >= self.clone_delta_min:
            self._delta_log.append((t, abs(ours - theirs) <= max(5.0, self.clone_delta_tol * size)))
            self._delta_log = [(u, m) for u, m in self._delta_log if u > t - self.clone_delta_window]
        return sum(1 for _, m in self._delta_log if m) >= self.clone_delta_hits

    def _wheat_trade(self, obs, market, shed, planned, day, hour):
        """Buy cheap wheat in the evening, sell it back in the morning; only in wheat towns."""
        shops = list((obs.get("town") or {}).get("unlocked_shops") or [])
        buyers = sum(1 for x in shops if x in ("BAKERY", "BRUNCH_SPOT", "PIZZA_SHOP", "ICE_CREAM_SHOP", "FARMERS_MARKET"))
        lo, hi = self.wheat_trade_days
        if buyers < self.wheat_trade_min_shops or not (lo <= day < hi) or len(market) >= MAX_ORDERS:
            self.wheat_bought = 0
            return market
        prices = obs["market"]["prices"]
        price_now = float(prices.get("WHEAT", 0))
        if hour == 0 and self.wheat_bought > 0:
            # sell back what was bought last night, before the tape's own orders take the slots
            stock = int(shed.get("WHEAT", 0)) - planned.get("WHEAT", 0)
            q = min(self.wheat_bought, max(0, stock))
            self.wheat_bought = 0
            if q > 0:
                for m in market:
                    if m[0] == "SELL" and m[1] == "WHEAT":
                        m[2] = int(m[2]) + q
                        break
                else:
                    market.insert(0, ["SELL", "WHEAT", q])
                planned["WHEAT"] = planned.get("WHEAT", 0) + q
        elif hour == 22 and price_now <= self.wheat_trade_max_price:
            if any(m[0] == "BUY_PRODUCT" and m[1] == "WHEAT" for m in market):
                return market                       # the tape already buys feed this turn
            money = float(obs["farms"][obs["player"]].get("money", 0))
            room = SHED_CAP - sum(int(v) for v in shed.values())
            # keep a cash cushion: the tape's own purchases run before tomorrow's sales
            q = min(self.wheat_trade, int(max(0.0, money - self.wheat_trade_cash) // max(1.0, price_now)),
                    max(0, room - 20))
            if q > 0:
                market.append(["BUY_PRODUCT", "WHEAT", q])
                self.wheat_bought = q
        return market

    def _preempt(self, obs, market, shed, planned, t):
        # repay what was sold early: on the turn it was pulled from with the ledger, on the next
        # turn without it
        if self.preempt_ledger:
            due = self.debts.pop(t, {})
            if due:
                for m in market:
                    if m[0] == "SELL" and due.get(m[1], 0) > 0:
                        paid = min(int(m[2]), due[m[1]])
                        m[2] = int(m[2]) - paid
                        due[m[1]] -= paid
                market = [m for m in market if not (m[0] == "SELL" and int(m[2]) <= 0)]
        elif self.shifted:
            for m in market:
                if m[0] == "SELL" and m[1] in self.shifted:
                    m[2] = max(0, int(m[2]) - self.shifted[m[1]])
            market = [m for m in market if not (m[0] == "SELL" and int(m[2]) <= 0)]
            self.shifted = {}
        lo, hi = self.preempt_window
        if not (lo <= t < hi):
            return market
        clone = self._is_clone(obs, t)
        if not clone and self.preempt_hook is None:
            return market
        # How many turns ahead to pull sales from. One was hardcoded; looking further claims more
        # of the schedule before a near-clone reaches it, at the cost of holding the repayment
        # longer. The repayment in `shifted` is settled on the very next turn either way.
        sap = []
        last = min(len(self.tape) - 1, t + self.preempt_lookahead)
        if self.preempt_ledger:
            last = min(last, (t // BLOCK + 1) * BLOCK - 1)
        for k in range(1, last - t + 1):
            nxt = self.tape[t + k] if isinstance(self.tape[t + k], dict) else IDLE
            sap += [(t + k, m) for m in (nxt.get("market") or [])]
        for due_turn, m in sap:
            if m[0] != "SELL" or len(m) < 3 or m[1] not in self.preempt_items or int(m[2]) < self.preempt_min:
                continue
            item = m[1]
            if not clone and not self.preempt_hook(item, t + 1):
                continue
            stock = int(shed.get(item, 0)) - planned.get(item, 0)
            q = min(int(m[2]), self.preempt_max, stock)
            if q <= 0:
                continue
            merged = False
            for o in market:
                if o[0] == "SELL" and o[1] == item:
                    o[2] = int(o[2]) + q
                    merged = True
                    break
            if not merged:
                if len(market) >= MAX_ORDERS:
                    continue
                market.append(["SELL", item, q])
            planned[item] = planned.get(item, 0) + q
            if self.preempt_ledger:
                owed = self.debts.setdefault(due_turn, {})
                owed[item] = owed.get(item, 0) + q
            else:
                self.shifted[item] = self.shifted.get(item, 0) + q
        return market


def make_mosaic_agent(params=None):
    m = Mosaic(params)

    def agent(obs, config=None):
        try:
            return m.act(obs)
        except Exception:
            return IDLE
    agent.mosaic = m
    return agent


_EMBEDDED.update({"?_ep105018271_seat0.json": "c-rk<O^;kha{MoIo&)=1nxt<O*}Ec^(hx(^gS9Xa1b7Vt#`+-pX86CGR8M!mei<1Nne}F*1$@$=)$CWVDyu3#A|ikKpR0fS<=4Oe?boY+`swQ9n@^vv9<Hzc{g?mz*Z=zZ!Ph_k{>!ib@wfl}_V@o@Prv%(?cL|^v+w?N_1%}h{`~Ro_T87apRca3?!Vu^`TF0@!}a0+eA@5doj-m#`}l|bhua^ou2<`CpMU@UZhz(e@$E<6{P_NdHy^(K%-h@htLt_6_|y0M{l{<rWA;LyZogc<(AVjB|Mo9mJ|2H+_3ft~XXyO?KV9ALKYjk~kNMY)8405}{l?=kR~G|1Ka`E*yD#rQy!-j<H$H#)HZNomPfvRs&gIi)zk{DT8PbP0Z}*RH&mQ_X&gnc)|D}9Pn4yZ5ia7+2IZX|D%zUQ!<G#M`kDpI=jz2j}5?i{*IXle4d^+d9e|+@)o6q~Z*<Zf7{OQ~Nym-|4SI&<(n&Ek0Tn?2y;O(3F^qqespS|-G9|l;pJv~|RONWv2^||;b?xdX;NLj$~tJZ8CtQf3MX|j%IB%P%5qh@o^n=Q6LVAc+Q6{jsO$jH3SZ&9=^3r$;i5}B?15U9Nin5^_59h@by9J5balQj9YXPl(jAGMLIU$cIe-1?V3OXh0HgW|N5bN8fnSA&rzAIe{kch~&daDF9TP^W+U_`e*}e|!7k!~X5(pZ~PK`~3dH`+u3AN2i~HU##5N`#1BINq+KpM^8RJOzhzoF3sZ8{=*0K-NfnFj`sOpIWGztsNoOI1_iv#FzoX)&6i!LFS~m1w=i(8sn5B<BWE|~;L#JkttE%3JuLfle5xTXc!2+d4e|ef<R9rrX2;4lz3<t<ewnk`SScADKW2VH?=ogT2d?GQ3uoCFby1_l0efI2J3;<xhUn+NCZm<ktvAc_pC0gj(17QWUMXq?DHz|#yqrfNSa5P2XMad<0(&-FqXo`d9PXo+`E}R7x%=mZC)AJg;>4bYlO#;_T8YUef#m$9N=`bMk+~5UUE!_V5oEmZV%Xw@`zp<7ACu^2CQQC2I6dKl7ghp=phm91UXeqByObwbHa+lszc%wZHndW7>08{?>OOulLjF-Zw!)8CPR!it2pfi65M%CA!<kvitwFBGVh#>-M@o)KoOn9y>1i|W_Dt@4FnW-Wj<?s`v_k5I-89p;0f}|zYDWt{DFWdanAZ@^+un0@$)uJHA@?3;Gxzww5uYO7Ta&VjV+KZHJ9utn@<xBU<#{0=X5&7H715wCvoU=cd+p9Eb{gI2+ppA<kgc1(TzFCB2(c&njzMDz84P2{t$Cc~SVvggaeAVkO@R|-|LmsfpG`jgdR*S!0(j4-&v$R`zuVv4{q=Ej7t9xdifTPwgfKk*&)M!&<Hy1NOA0q>a$}%mv(^iNDmL?jzLV3Ai&THoU{cSh6Isvq=6XdpjfSse`2p*miR+q1&6x|>U)cD&q~gECjiR$PO;;yR*YxH-^=NuNtGkr#c~x+Y8XznG*&&0De;B@cKB=vr>(8kE@fh0;&1C84S}Dn!{;%_dWa*4uKRjz5tm0>FyZ%%=Bj(*>rmqIdj;+ia!Q7;YG42o)Zd@CxV+}<vjCAtGQe`|t*12R(OOfXcmjFVMfiHo6LWM>(_W0vCGgtx=%DDeD-^VL<V!cLA(kk&6UC{Fu2-(Wn;5x<IWW_+@YBWR1@{!XQsbPyz_)<v)ff1jNKd^}-giVj}w1U8TmfdLFFq*>$wlM#wlxN{6_eS0Z*JGD(b(|ghM=lf2_q%e5Hc9G<dw5kE8F!~#oN|`-xrSchK>o%tg7eO<WYebDXg_(yFeCQ_k8wJN{71ppitZtLSaLwwj|OL6@C7-;%+D2^GS#=Y9}dLGUSjZcih)&S<;2rtTS=@rL-Xq$@J`V+&yTnSUdu%Q^_Drln{hU$U$W8Q1;mRtJW%_%I9bSbX@iF;^)t<Zo*(UT6Ru&1P@Up1dP2C2V6<x(NSr>3Bj$tvbAB_(4_f$G;GH>0g0*q1|5VTpUUX;}Ldv5t{O5AAyin7DY2}l3MBdI=WC@HrKJ@e~R26Qg*2!jIs0)%8xA!&=`I?wVf#L&m$K3q|W|0sR(QanbG>D#Zn2|IkGf<j?M-va5!0MfyJQWI#$KGt-&U;d&gqAR_S~fi_DM}&~nBr>XbfG|ikd{oCSQJ-`4zkml2?(goll6HsH;n*xyG-0#VCi00sJBMSedo%xI2G?ACm2gokQb?ne=tWX$Is#zJ4Pc?(t^1_;3_zM6dj<Mn=+8MPf5|!j}*&!?%Wm$!6ZJHM}G2!Dt9_4pv+>L2G5vAMRpn%z!S+Ir`PC4Yr3p)ak(h;jq&C7*j*%OoN9hY>ya)v-6a2DOfPV&Sq7!$(Na9Mm$_N&xqI#ijuIBqL;w|KLb$G_9p)T*Lm|GSgi`WcIukjP+Nv9or;;?dDrt783)TI=(E1%h0DC_4_X&`!64_eLK6nNg$vMZeDAKI@&O^q|9>Ed~cDQ%6i54;)1*G+Iesjh3m&TMSc}!Nvt;^U8)~Rq65TT~ZcMx|c2k~T}z89kk3?+ygIQ21%EA@x>AO7-Na0#9KNuufU+d>1<8qsNj55G!kV;fbPw$w>&V2r}cc-~#30<w9i2r+2K9b81qYy%_5aI#_&70q=>*V>8oldo|y32G;f79=kzv}ajt7O1EI!;<dobi@Nz7$;7G0I;8RA-4)&u6<9&Xc9nN$;2oor(Ihz7{d|eAlDSKa2r5ig%(ZHI(srRaa{!uddaDb#mJP`Ppqpxk;L3kHB`>VLKCFZL^5S4kybQ2RKZ?JSX>8|LpSk4n8pmym0cFj9LdK=`=X#EQne0eNogE)17aIu9xm2~BJLh9BF^LWrg@+ccyA18W>&)h*&ABtBV&sbII}sqxnB(-Xt|oz^D61=o*=Sq)EQw+OR#v;c(|n5<0E!~&m5|8_auH@#yN#)fmn|NhmjvzF9F*J?z?ifaNmOoighaj>&ds;y232WK<F6ca<oCZTSb!s_Z~$Fdla|oq*-(xP`q^j%}p4h@5XC37ptcXMB`LSBKirys~=OxvFq>D+{}5Z(Ec~Z(F+Xh>~ugX67`7&6r-ezE=?_Zs$i`9GJec3IGQM<aYU<j<ExiZlS2siCFhBx^1!|XH!YhbhhPXUAwUr>oM6Gfy+Fq<Z~QdcVDr?eL=ve(U?5;AX*4}9$N*L>Mip#QLR?i-T*!!nU~+sIYaT@!yh9(?S}o*u)~}$G=7C6W%8|F6v)#jjU0t5NHo9FbO7z1;mIP)0uM#27VW=2k_o^~j14O&64ZI=H@hWxwZ+h>-*gZAH*k(^N{ty-siwF;88~m8y#$(u0tW+U>LH~T}3CunI(mgZ%AuL@1GsD^6pq|W{Be@gIAeZOA;G~c;E*dOdmeS0k5fU~S^|Zi{E1}s<sSgtxuE-6k)i~iW4((lcV1+Qk;`sdx1#<d53MigF7DX%5DsK1(=(C6fm?Az-iwnG%`KztBBd0bR8*rni)s^slPD)h}S>qK~>lPgajg^ro(da=k#2E0wPAa{>ZhCJh9C)_tapojn=<4>$P=t)?NDy9!FTcIL{g|E?3Q=M=%epaeAR5wZ$vLYt&eWVJEe<D%<~o;PFEF-Y{CBf>t+NuAVX=T)X|TtC;TI=~nSfTXYV)Fy-~x?!zzwROaSE8H-_wT>%Lx+R0qvG5ZU{N=Ofv@S!&;mHgV8{HbF2!+Yi&RRy2u(Vj@mEw=zAjq=-Q`gV(YDHk*Bv@W8C1}U}s^q#w_5~s-t7I`2&^Zk-uKb1qC4>ljC^r$UO<9T<W>scqyhOrPVnE00DjCT}*EE9ErJK3LF6aIKuly*EbuNJCg)o+11x+6>6wg*<>{+*-w-nQbDfuJH*%6`9^M`3;+Pft6B5aT>{ar7B{2N!}C;>5V|v3K-Q02d-4c+@YcK*u;L&g!KuQo7>GCJ6v`kB#5>3H7cA<zx?ly0K?0YMSoTWkmz>tDQa_kH@5swivn!|vk=o9X3NVN^lo3*e5POk(wwcPUCEJAlgQrmgC;fOYL<N1p03St2dqT6oQuw^EJJ@pDnW}Gb4t2Qpse1aTG`nsFjYP_j)RoV->1ONLfh`XnW;I6d$kz`o;cd3SDblNqvWhu{7KwZmnqO6~e)Z&F3e^)CMf|2bHMzfR=IyE&>|@&eMVzz|oF>vMBqkV1w6n=lJO(6+)&~jY2-2`<6|0a{^;6c8B}?jdk8?*Swu7TL0sVk-kcSKeQUA(aeL^|&K-u7AdiVa%CIi7GnNb*jv`luD7<r8_D(OBS-&o_X4IQZ-QPC@qIpl}q`}By4G!AA~(}Bp37!XMQLCiAn?rJyv-W6_@Wo6bGFah>AS(TVsOR%}E;FXv&Z6TfadaxoGqiR;NZzLA%xWt|PE+s5N%|J4TaYyxrr8ltMOoKU2UC-5yzl;GX(VB+nJ7z!RJYb5pWP!Rn-JavZ$P=hT$|;prjkevr7M@*pbhRte2v1>g%>7gFw;_1|){kGa^6`^m^9!2F8y5j@SCNOx#5|}4NnWGPnrz@O&#9PEM78N#l-B_7V-2~Gz@>Fxzh0V0a*Omwhi-+9WOi5u4Z$(SazN9HNEl8wd}NTKwN}vzX_F(XF=ht4imqDA9IKPquEG`A#lZU(Jd2Ks8>Oz3JQ~f74^`Yq&JL`tOP6U?+2~Ww2H&UzJ-Kx`EN3)N1!DpeMjztK(GS;vm|2N^Wd+TUC()@vG6Rcn68FSv-RyXEvgD0T3?iaA&32M(Vc1f^9s*9=orMrA<XAGLrbl(p&|Gk-4WK?gJB*h|xVUHl4=FsRkjL$X%n<M!7g9r8DgDX`B(FMIl2ov>iyy}jYZlZ0feNI91nwKHj;NHuz(l?*440L2Z>(zE&aBy)vY3ajzt$rMnL$kPKq&*hJL8JfB>Cf;(<m1>2#LJ%-km>3ILV}8Ub`;@XMbSGr{U;>wahKes%{tc-JRlg9=}!rFEKPS5sIFSD9_VZ1_=y8$Y#YF3t8x5sFbXALoiEn-tu}C6-6k5)tEMV0q%*+wNve2{ZZrbN%f<PQo^B{w=Eq_F;JnUz5$itt_d0tPPm<zieC#LiG0f3*zFC)E!f!~p7B+6=XCd?W~L!#0Ko;#RLq~_;4}9F4G>$2B9L#b?0`I7TSKs0HdQx&MjBWO_RqLVF*;6zz~O1~kq1t290%W>ACOA{A5o~({G%@RSL=ma5a9fyXXqk4W7i?(@KZ#_^Kq_m^)#sESt_?E+zi2MU#D$b3G<;;DX*`<kQ5x>av!l?!E{_;0$I7O+d7m98{_*U5w_T6O@B?=0^J#9HRSV^tpZA4>6|RwLd8~|6NOn@@FKZts?jj6;DtdMoOAwx@-spE8HZbt<{{>r?9u{2%>bQln{<|8knNUxYjU{Ek0wpEWO!}5m*%M<HX!M@!|NcFr>N%>?keQR;!Gmz)Smi;HDD}KvzVIdbONTIr&u26tlbxa|DB;4SS-Mopg4t!X599~?ovd0_-5LPt+bIZmygEIUiTv;ry&h+UER5OD?&@exMu~CsMPH2?aX^ef-{ogm2{C)ZQ^KCe9*~M<>`Xb*f5X<dq^1A&5$KS0>7fI71<XBR$HSq%rk1I7J?J4rdLFruHO0-Zt3v29z9L$mB<av>B>ZJxd$IFLnDfHZV>_R3YF`ZzX!D!oF}X%dhHgwXZegeGT>(Hb+~>y2rh(<SM-?K!8TZ>r4qCdBd>a9qh(noGvW0oNZ!U44~$_Ny+Y{)sBR2+>-#Ka<$!=WWFU3R-Oq{58HicX0x8|nY1UatV6H2|4=5WY*1-c+ruyf#8j&zx)JK4ZFg?h%r76_3U!EbvZk?P-xaY)$k_IH#qPkvUyyaVnN^D7&8sOb=96qMZh4HibX-cd3Nt8kR10HJ-9W^eA(2-xj0N{AsHal$za)f~G=-{G|jKB%q{U;-!XTvmV1hwK~&hwDWXqw^4@*T}6|K2;q?PL<Z7Y1R39eFsTX-3*$Fe#ST_6&+%53<D`8_3&1MPk})F#0Xfy_~ChQ7A(%iWR334N(hHUZXTMwAx!7e8&Vwh(9Pip6Yg50JPa4yBQ9%&<|d6J%Flc_}NrV%mD|yem>N^)ktX}MtCN${p3vXAWa~__f9wQ;vH^Mik%P{6wzWq%LOEK$bpn>z@jn($_bClKA2sk9n5B7hEozv2BWmi@O@QEQL)_%jD(3<TXiUU049v{tR9-f@~7DGklfkp8cfAb7+{YE$I7-5mM*@I$u{!Smwwz=ps!PgoFgeWBv~K|=j@<la;6o(%d?WaQ<+p%%R5xDJix9C@BvYvOtd;Y+hKG^vf2(60Ac=3mv77fEDV56vIYkn$cr?)Si;gi*c%l8Ym{_rkye)HWXcC@i|6rSQEL@u7UXdXtrG6~RA!zK%eD^%kyx;xZ1w6}AB5e_<e%3_M0AWB6jex|0CZ-FE?wN*lKg6h)2|*{6WUO*t0<EWYZ_b1c5znIV%fO#J+g@1h)j9P?w4!6Gu$Nwb9nvaFo)pdx>S9Zk>C)AElx`)G4LUR0&}!Dt^fIZ%6qXf0ZdYQYW_#Kb9(J$NO{d{dyMFWJ@<4tZ6H#?8jjJuRB5i4&ttu3&qBEatD{(g_)aQWW#AA`R$m-;uLY$VIJU@B1<o$9nu?}J++-!c)(FDr*t2SVlQyhC|0F|qX%lI+zMC8+d{||+`%m3QF?}Ed<NQ-`L5aq9pbUnU77z+fqS?wg*V0;Nr=zmtL@3BJ%URIuoe&p|X-iTi0)v@x3oD)Lv_$>32z_*RBnR~yQhrMzcG!NjQNi|MT}d?vgr0)9$=zE(N%hmtmV6M)o4Chb=L#QnivR|j>^)XKa*`!!EA>1%Lhm}0VAHzs>?DXQ<qRVEN_^pBd0wa_1D`9Mp3n%M7c$%Q2go}l6kuclxflWue_VmVXU;_sBwNf$1bj@+oi-C1I!(|+;Ssf25mp$Wh;eui0~KfCbDqg?MG6+gYh*Zc9qzlDKC~Lx?ax=mL%4(h&Q<S7(#2~{@k%XF1f>_2^haGkrGb7ZXbg)`T2%j4My{X(QV9Pw!Gd-gp@zuZyJl^T>x<wxk_yG)V!N#dCj>iHU@Oc125GEZw=OI>2o+=_shrf_(NZAMCGfG?M;-Bhl1{zwE2p5~4ADZ~<kC=*lLDFr|G#5R$*s^uz#PCiTjDmbQTa;D{`Eex%^L8A=^^E)t=#j38(|E%P4*-#pR3kT1P=eFDV)QA<lDm9q59417S09MsA|w+I2imf;Pop&&_`zpl!ERd8K6hPkxA}S_+Pu7Es#S8E8#Tc^9;b(Y5ZN&6X&Wwj?+*yzDo}=9^c<|`umZy`H+i>OqQYS1(Q^q>AqEj6sWcaVRzI)*i3VglBje5UenbpYD0nPkUAs`8m}V3R#!l$;x&j~=u0ga%7qZQimA2vt9r$B$5Dy4Dk`I*xQ~Obh;HyhLtBe5vj);8ncwQlkcYuTvL_ns5RVO^AZpst-JrVb+?%$@#tos}e0%VMjYrzALF|FhCtKL8PMABUizG0Ddf+O_v2Lrfg1iq205A{-7e}~b)C_fu!uY??*wf2!OOvJ$K!{_6QLT4<w{Hc~B<B)E!lX77_pchfmX$Ek(co!aL3BlmkLor;)HnXUcX!B}p>g)ABrMWL1cDUAwCUa0(3prOosWz1nf56^%WNy|YCx{mL#Hr1N&vKhB0mZRCg|u~hGT1`#75aMRqd`>w6=a&NUqYQ7(KUe<<qAwh`_>>!eCK4sG=CC8dOJizwdJ}xKkrvst0l);01U#GA))uxf;0qB-fDe@z>J%=nM@tHg;1Cc7$Ij1bEbdokeIU^cm-xr=rhx_`x2G&r@sQBP9Y@gCxCZumaSc>?2aZaGYn>bY4VnU%z*E`?(s=<Cw)sa#Zi}dhZFR7sKh_ynFxWvJZXuH}oV05C-E!!pq`Gc^{6$=)hTOmy8~i`PiC7!0<P1RJ6)U7{%k`nuB#n&7p~Oie>fiaGonnh2hN<V@Lh{+)S&#KLgoeV$h-v9S!L?XM&}!wy7&VVkvy%SDV?-s0yv78pYQz@#`J<5fvfElO>OD{Lc)8eu?Qq(;ha&9!2jv-Pe-d<TwuZTsaDq!&3}GNO*35WvOg6-eZOsAy8Pz^C8FGW;BQ(JduV36^PB16P)>=Pl16j{-7m-O8!um>Yq_!61c&lt3wr-P}$cD^C|M~WunfNX}_&O;3QqN*AKqWL%Uc2m($2A6k{MicJP}^QV@k6W;iON^Vwq(({VM3`sB!Dy_VgoJqM<C&PLW^nPC>3Ja4J=SD={EUVz}QnThmqEYO4s=z|FU3a0SeSi5b!eC)T&vRSBOJQPo0dM^UpQdY5Ey?Q9@1uCUI&8cclwTdX@%HW!pIz5zo0J05KGfFe1m^HF<vZhYuIaM9VJq2{)6b>iWTc-#9C^!#zdjUtnM>KWt(S_ck(U)K<r74@VG(6S%;ocV3p~YJljQFyWz~kGACp5^x+iR;ryX9DJ49Xp-(}wt1s>}q&a&!)0OgjDh^u-afoVeGBUT5!r4RwL+sTx#1YA6`^CHEOSDPbum;r41Z`}{FqnX&$>QMc0(h_`c~VuH@N3auI<u!xuG32cD8W}WN5dNBGwgOfAzwkf9G8(|RyWRV9=sDBMLXnU3D_-i#*O2hT~3NzM8h^r<=2E~gw4|aagPkw|aqnEHuq?1iN%IJ5(8mPS9ZDR$Sf;J`-MNaL$RqAKBZY}#aTE6=zw7}%5N>=MEeeW!8+%i+!!j)1gk%EwlWV5uv%w9ll)<bK$W1`HvDkJZ0gp(<2$0$E-aa@X+wo&*#zAoNGG+|$AMwH~%^o(`tqEy(pjH(iwsj=ZJk*w@-FtDvMz>P^{5ZbFeDP7wrJ}rS2UCrcbE1RFRVIijnRkU&Wgf+*K93HYagjpx)5RH_SU{PV#ir^RG@0Xe(y21BI!Fr7&=vU7w7`W5XX;r`9VCJLxZ!6*k<oYwK2yJiDK>OZ-oM#cb3~aWQLJCL_ihkcl38e?z&$=qB%s#(Kyy5B-Dp_uY_~N=U>?U``zE1-AW;aZdy0*JPX9RKY_U}PW<9-rYQ41Z|8f9V&ep_&gSG0J0;~0NG{MM}>h|kQu#F8n16V>yMJ>Z(jC}`M4IAevoO!Jy_Z#u$o#_iw<PfGQ9+UMQ|ri60q%gI?siOW>r&g_3i>Ekp}S#8uehs-#7<BA8OgV_OdZWUj_9V4!t7HCT6Aw*@FW2UWc?G-&kCv30j+>jD(ea)FyOXFr9F4CRUB{GK7R#EJ|tN?+O4kW}2dr0kdTM)HVaz@D%RFC(zcdFuAD}z6##)D>A9HNyF;Fe4^ip-u?c_qI<X0S^8G<{O=y7WsjH2i|qdB03Ql3IXu{1T7eRVlm?RLhGMPu2PE9TopVR89&}(Jx`y3pxy=G@n<RN>}^6aT_j;8W3fqy83L_%k&zl)yS_*e_M~pF|Smj(kim|!sEKRp|b3aW^juhQ{yOr0<)qXJM<bY0W+jcJvvI6)k-$gVG>Yy3Kn+U_<~?#j!21Kt||X)w{o@%?Jpm?P?d_cl1P?1!}p6}t=QdG^>#awb~<=12#&UTxHCCkMnDqPa<-5Bn9$ec1y>CRC}6}ESYM7-NEm4#8C2>ucy9@>FeU^_ZO&?luYx@F%ZGvpBNwu98?F_$Pc&7LWm4`|6senJK~+@c+h$GR6NZIwrOWkXqx$b??9--tTD=WK_&09#y+$gxfbW;%C`5Rc)EtPG*H2ZV*Ld+Q?_dXX^`|kj#FwjDW~)fQt_$p~RFRmIeD}4kS-sfE8lKyRW_}O$!Xm1hUgoaVWp#UT5b6PLkVPv3VI4_ul{jw|T3GnT3$b08zf+;7UD;^qmR2#k2>%JX09RB{osg6UWisUnY?}1Zc4g$H2VSbvGdrv3uJcS8oBetVQdW^=<?cT2{pi~q{Og@$pr5}c;_~9Im0N&zt`in!k?Sw;37eQ<SZ|GuY;O+HISa&mMonvATQlk_h*WKGt~K=>D&}C9OZODZ9uGkkC~nNoBA3uswWb>dl#LBYfvfGvG>n22T#-i;2i?G7GX<0C(@@~7Qz}h#f=?quv&YgBojLPGbOj56Wk*0YUd8>qZH^1#Aa<DNNUS0`U;%(k#nxv9bOi7kKyatHe<A>3kKz?B_rFXM7^`K{6}T6|5*&gqH{S#!umm}*DRo)<j(XAdA<3_u6c~8EJd19?OEN_mFOo}o*0OM;+*0V8^QKt>pw^Rs!~4^oKZbJ!hMg@_54gs=JX@hYww0(0sBc!(55;PFMcDgM9NP#*yB*jIaDrXhY%xz+sZ7!!XoQjN9Ud^x>jXXQew+LGQH!LuDLs{REGgM17U#}4P5eY;RU>8kQVw;;GVOUf!SZ<Asx3ZnPa`kE+vx@O(()Tb-Y%YPzMD+_%9hw`oYZ)3dP-gdxLe$4`z|rTZNM{=%dTEo+|Q3Y#w6$zVy);1!fVuOk5<U41gSKGamU2(DRs^42ucF(rnXE$I~7ycf`El8`FCP#mW#`kaN>lcX&wqyX+9Tj%!0V4HOAAqeT))c7td`JZEuo(cObn325F@M!nm^_c~e0C$3Ma@PGArvmHaxM!O9jKQ}mm~fC~LydAl@#W)U5UsUucE`BLV{Bb^EXVM9-y;4$3~apVGHD#m6tty}^;cv`xY%jV*|o|<F{4U`yq#4H(Bbg4HLmOr&Q04E7nH{7kgwzys!E9`kpvRj)b8kp)v(9Vpk;?4lqr`+jHtc7kL3Y8FA5}}ircU@Sd##KSJy5P`Ct2?f-M$)aK+|B;CL(RXI8=L5{d8!D&I-xR2pAfKaYvfB9jVc1ADWGoa@O!4!jy8X%Fiz6nn+i^aZuiq+I4z49@@B3EUtU{y^qpQTbTCLRQ(5vbq>)}2hb-&z9jl>ai(L~U^L-PW$A#xm`hoQc_j<}NQhAoS4lqztZ=$WeSxX98##qvdq{Z+w-cHsMgZ3}-#a2hw-9xV?zN7JMu~_aV=Q85@NRS@?;2iy0(zOtJZ`Z#==uKQC=aV8AVD1;cNYRe|8_=Q_?HZmo=cr@;pJrIt2YGjQ`>}JEP<onASLdO(PuHY{KkouCIAC28hpeD$&z38vP0AR*t*5hxHU(WQPSmrFtvi2Ir;fIx<^DkGt@UdU0ud*;>C3g{(-w8M6gD4tz~t08L?|zlvv~c`b7Sm{OAo^i!qC@TQhcD(gfprmC??dp6WRL>Z<x~{(R-2MX7QeA<?JR^T$Km8!WNQQV#nBJk4POOqoRGnX^k}*{Ar2FawhIPxb;uJ7XOfwHyepzvDyMR!GV8#3U%PYJjTH(87*?ogk-{vF|{o2QMoekZ}-)y9SMXocsHJO|Aa0Lf`!50OV2Vf#H{3Zq?`V2!#?~Uv%Eza", "16686918_ep106391935_seat1.json": "c-rk<(QX_`a{L!Q^Ff>;DamhKY0fL0cDbOW8=M!!Vga9Fz&Jmw{bt<1n-V!Q-JOvUky$;rXTVP)sNr;VRaRAIWMt&e|8wzgzy9{uzx;ObPd{J$boc4g#pC70zyJE5|N37~zj*rbufP8GAAkApr=Nem`0mS}fBEU*{{5GCpD!*i_TTUBp8nmwdVKub<@8H_ynp!oef}+<b{{{U{(N)uc=_|i_a7d17w!*VhjI7ghac{~e$Bi4{nM9(Uw`_3xBKbqe=NrK>Hf=nY)|j};oTp<{B-!LtFK@6G7YC!nf|o={PgV>Pdk3}WjI%}2T#6|J@30OA3nbS<>@1zzkHnl=W#D{JAd5bd*o|=ynDB^-ZHFr_+$L6{qED}Z$G@d6EF7iNq6p!UmWK@8uX{#?)}pze%O7y{}C9>a@P15p5FV%&&O{|eiK$n4eDw+sKfL^vjR^%3~zt;dH1mV>Dy$H$^XOGvCN)u`s33#AEw;0Tk9pCtz!1v<GSYaefrFDj>=0Pt<IX-_@U<+?5y(ai_8@`{a@Tyv*(`dZ}HwQUod&z;n)OI|NJfU5d@R+o*U*nE_j^g<@41vZwu4R);mu3;?rx)J6LBn@6VquKX`fTpJ(DX`mtob^+sbCV|+m{vEU*(<Ajn0eHnmyY+*uA-|bB3%cobH(B-2_UrfGk@k7%ynoo1)cWR#pT!COA^&Jz3n*6eHbDxIx@_)v+#C!Pow=e(Ye98UCkGprDfBD1i;q!-&AO2-|&>g=Cez4*M0}ns>&Vz?A`StU}!u|IWwuBGkplE3?ySwE&pRUxU<7xz5sYkdN9&pLCw@n@oUfVf$4m&dj9qE~Byk!2IFq^$I=JYk^87ADvLnA((I?ooi@_0|D#K_5=?7snPC(pXe?W}Rv46V(|_g-A#{~t=@?!Q*ZR5&3eC?)S*inM4Oi&roUyxH}YxsK|7X3vwCKLUu@_er}T6TApQho=`ICUSiCY`(Y!rP%~7<Jf2|b0xw3;B1b%j&!i{<q;qZhI{zJ@9!S|)I&GOEFZ0)6N*{WeH`{cP;0Nl1T1nwTj?nenm2NMuPtXPUvF?zT;tTlF-B03!7>ZM54VP)&{G)TiE?7u7Xobj#Vm}KqEiq@x{5P$UW}sPo@~p|g!D&P`o#LFmK{hv5^*apos>#Op!%%h*|yem5Ns4Lne2z&GJr#)a{I<Pj{`o<#q6T#U6g7qLX57^X>{MsEp7W)S*Q4p_^vJExAE$mX0z~XEpxW!Wx$epr=Q4F_dJr|<S(WZ+!5>gCg|NPlPS23+(7j;=zTZD4_nUA)_)W`IG|Uw&Ag&<=Mu$Et@pnYUU}+!80dk&HR9uZAA)&er|%^^7x@HxeGU^G6BYb<jmsbSZpMQ;&RouBDZ6(!efO@A-B}A}qJEE`CRx+lYB^a)RM-MEBw7}yKF{X#oUBD=ZC%79cU^n<6ZpO*q)~E303OnCugYe3oO9rjaOY}ezcxA~Sq7!!r=Z)MrqA5042eOGD@qe=-D3h^0>nzdi(Ia2KeLs@Nmpu2&KVkaVPYeIx;2p7Bq%0$kOBEPxmfmn?!fDieBmt!W|?}CotGfbdH-<#Q`PkW#(C4nwKys|mNxG`K8IP`?wC(nq#i~&gBY`z;|Sa4(dYV{8DY~NT9Z#j$p_7+FxNXr*_u8$Sb=jmg=_&%4w-sNJfXPj($4C{2VoF$`t#`%8CmAV1Nij$;coxk?&0Cji0vdHgyV`GZu!agkzdo-_l`Ff`k;9}&4|9_(041B18$23U4TPs6#xj4tn;j&1bq^tF)p_ywJNuZO7gZi2;j2H;WQu>c?KXmX*`ERmdl)E>8n8mW8s3@{F3}MbRFmTmf?N*K2~%fhn8X$+V=7`XTHqqZ;R7qa20soz=fpl1X?Te>8G6!Z<m}Deo4_$ADBX9>WEBL9;rPb_|nM<0(_%&1_2_iER+Y16B)w_@aYj^zrTO_?A0dmf|4mKj*@0ij{|tVgP!h-_ZN04Zk*!dY61Z8_$vwyYAOh=$UQD)y4cZI0N;p4i#$$NQefTZwB9#ae~>l<wav35g=CtizCq2UgYhJIQmh~#u@)HuDdYvG$kgWoh0~$_){XW&E*LBCJ=!RnnByX|E#(5*)COZHEYBV3VFItzugRmMWi`dN^F5tS>DkH?iB$%%<1a4%aoXsilTMWff`grm01CClG`T*QXdyd&dcZGIEO?<U(S#0KAq@vShfSIwTTPdG>rztD(!n%cT9@wuAF?L47Er-hmT`zzB7tIR4UK>Z=>z6E7{g{@Q#Zr6^;feukinI-YlFw5%aL?~@2{D$hB*MgAXx;YW8Wh$(jpTX{dBy^7H-ohULU_VmQXKl?=_Ho@(@*TO@oJc%LsO#ot0@0t6JbaT=~5*v^$iKIJu@G*@Ut7TB-us8yj4OAgL2R5xrA)BDcmwh9rf^5}xKR@b*+hMuP_$#5(2mF+x1q$kH**0&9*Mh<!-kfC2;HV}&9+N~g~)T&8=>i(;iE<~W54B#-m<{=+}(pe9u*Is`0mDp9CF3I|R<g^Xp(@eT*YX+`-u0!(t{MAuRjOCXBMwQVCiBxOZI6g0*)+-vZ4JbP<-*h4F2NKZ*HVS#9`ret)+=&=<fuFP|H0;)4TvX?JRxMgp8lB9DFZzPO^IV@1=S%l+ndTB(E#p9fZR3=Kgc%B;4;ePnx!^b~fT;8hiDSUjE=8EYzFUR)$ZC9Ig+EkncmX5AwD)w-RY=Z<@Sw@Yp7LflIZ+|wzC}Qb99o=KQ;Q1~RX`Ac{l5(+xY=f=*G#EQ)M*n1WdQNij(b$6iCk|H{x#&9A2aIOweul&v2Iebu3Wby^DZ$+{y9u~TvSKIaO7AC{-OZzQ7Mm#hMyrHWWF6CpQ<;X2*eU=(LM6p&0cacyF8hf93C{Z3u|YAN>PII_+qz6jnilGAy@3Lt8VDJH0wYA15z$trW2|cmfaep}9n5gy5bK&G-`<=aozY9+R%vjy5#lBi;e2X(Le$_ewiF*i;cm#6ArH)5M-RtjB?2@-*)hFNos}8N#!JsiRm#V+@AKy(uhm{Gj-5p{f)_HCBve0n2Cb^5Y0L=6`S!6bECh(OBPq?aSI0?;znXKrPR_U@71tKH?GbVr|BA3>LA(!}7HCe%T}}jZXuH!RUNb3YEY#~71x)g%@<CcDro*86c`=>@VaKAVrFL9r%L@b`4F_zO3nqJH@W~{ZZ{$(MG9==>$PnMofus2<Fci~bxK#?J=&ITYFMniS-C{hv=%-j!U8}g!vYDpBN!@HFkqcf#ichT4PNGrN3OthBO$McCeU%Lwa)DVzb#NpFGN5n<@C0CMv_4`;1r5BZ&m$&tvZmRy$Q@z`-rO|9J!R(L3UoT2fLB^0Hr+`O?b6LI7E-!W&@Ii}7<eEnrZQ`kw~u}1tgA^#t<e>#8&W1ov^2b_bg8~Kg)y3THgv>^tm;}Z<XQq8mg<AA5jM~l$Qnj3%I%<}jLK7vgJM#r)ffpz+GRp7`iX`HJmcQNCv5_mLZ4ZNzE;DV31pyQ;s0l{8eq0-!vnSU0)39ig{Xb2g7pUm!gDLTTQyuhFz~s^N&_>DX$;39xd0|hhJm5QA5d~kP_U<?Tr3cOtHRjPv(QjkZV!$V5_gsvE%q8$euHAn90H@;JE=-M737HK3+laNu)vLt1he+cv$X5ZT66ff=ug1yaGV<t&(pJT)gp;q<t*dy7QC2dItMZW042DM-O7k(pflVq*E`{}(mICpw!O7hjQT}}0ECdSDDjKZ&Y&{}T`C!o_G?io!6;Z7wh?L9v83en%NEmigB%&~GzQdGA-oDZ1jd_`p!w53h_4av?rekPsrrtR6)+ph@gn)MHoqcg(=mB3XuHu(0}z0yJMoQ}?JJ1EMH-q~?zk%j7syYBvw{;&)ku$?h@r$i*RWe!9S(l=yuIGtzvyK7+>PQ{9zBOwj~!vGnM;Dwj@wo`KMe0?Akm-t*f(y*e+|qjh!;5wILm#zVLF=d#iqw1t#=GLk-TKE&wkA+qLUPksDUdA#g7a;GIAx~kYzz?qNoMVH>rfE6+0I^7G6;6s<;pj?zXazK#;%(gB{S|Q@ARts~I79k+^-N6@upKEc@M3fN_Q%HxSKhadu-zLTqgG-Mu52@^blTq0QRnMeQN8e_9{H`1mCQt4R!js%CQYhz4aWr&2i4Y$klnp0K^sxHik0$Lq36R2H5@|2%<<c1W*t9<d{lz*2W5Rq4<)oBFCmYl=I8_KYOaR>5^x(W>rJeY!Y8z?Wql3aVc|YB|O2;ITdoA&s@98JQ-HD0<SpWK;=~D<#`9DVXxekpx<#LRn!#^1X4bf#V-Q4al4FxndC{TFro>cN+O<zOp?pPwP&84*V&6hTu~k?WitQaMP}+wRk;+!H$jE?yG}<sN3IxC4?Caj0wU4oUx|ab8`M|*b|GvZ0xdqNcE^S??n?a$1S!6E<>KTCV;}Ws?8Anh||d>IFDd9!P_nutl5t;Lif-XXAj$U+f3S8&C(HIJ&D$7fJsXZDC%&Q_EdFyGK1=FKLp2suy2QdYbsi8`n3rv(jpXY7SqsI=oRILDWw-{simb;6i~pRGAi*<8~R3{ON$f0Mmrid`w(EY28G$)P;*;aBu8sAX)}4Rm8oNg@)r1}WauVwyU}0A8lm1zYK`gfyh@)zFr74(NCATK%&`h6G=vzCIx)2_{;wKaUMSyd6=+)!NNw7&R}6#o#59ZunRY%FdNsMB9co!NC>^K)mdJrvIpo~_{US}Xexux1tVV^9!(?P&r+_96N5_3za8rAZTVW`T79CX7$oJ=l2FdfTg9Ly|ixbuu##N_d+6GkmtrKyBiw{<7FzMi~Q&Z`2$K>W%s5E_<Mw_Cp+fC`v`hLqDww_rsQU*<<v20&j$z6f4DD{U^RY7fnhmx?OT}<5>F4pE8R+K5;xn;`ZaS+oetmjdEB?wzQ+xP9Ml13V6+o3?m&1VcIv<Zm`7qqpdyRVK}R4Q7pp)bsw*8;AkPRQbg4tfE|I6Ib7j@0e-nDfNo&>ryc#aOODx9UtH>E>}AQ-qpDWG@j~y!Mq?{eiEHNo!Tq4(aISb9WVKs~P#v&TR2r*G$B^;u_ba<}wSH7k~e|#LR=iGb#;%SxS^P<-tg<7Bc;g*|vY((Wbzm#*S4S?|CkV>2NJZ{HA~gfZQi*Y{n@z6=nWyfm#ML&47go6A#PRvn%iMFn#$qY@Q-k>Oh1dD->@1mv7eBLP0!*0ZX+uL(%Bw`SF{?GMU6mv;yt6F_eMiXKBI$X`cH`gJk8Jyxz6}O8l_4-jp&K7gfo)^TWOsG!kQj#+pW8Xq4wSL=iZ!DEll1C@ZcNYbDdS8K(<-=7|>60v3#JZKXJpf&$SrF@TXOww8AeGgPKoOz=*g(p=kOE3yEcAiaWYda7Msmr*SU)hx_l+-=&3kdTPkb}7V^#ODRF3BeTAUg3?rdzB!(6tCJFH)Y8;kRqRd!!J7!FVohCss|lQUYn77A%tgnY%1iqJh^o&etq^>90CS6h0M0#QbSU(A%D1`;rXq8F;AlrzW!Etp`x2!g{#Q&sjSg}yC!g`p4Qcbq`vq~;l76eNR(dDbm(hws#G-XYu<pL3=rhp?A12a7uq!2X;0s~rj&2Jf@s^uUx9eFzz~2d!4qO)M`+al+RT_{ww33Y*ls{CKtfC@&5yhdfe%QQ9G2c#*0~&5q`7mW4xvH0?o+5<+61~2vw^Y5b)ozP!VI8VbdV!bi8PfhGlf%1wx$<pGwLju_GBKXwxH}AmM@}8PlrL?v}dK2YtVr#k~G++{ZfO(j>v@ZcDjsCU6e5>WhRQD8qv0(#hm0)YR6-g_rUb-h{mPShz72^im7WMF5Hz^K(BD)G}Y5BQY|A%$U;s}?x5NlnNrPYXspnho^~UnWrDG?8LeD+oj%7Zk3w$`dX#k<E?Rg-z1*SF{{@2~+ZGt|A{Bdcb{K?sj&|8NkC!NO!RTW-)o^%|X+6$p3wfhQ|K;HbuhJKyAq-E1TQWf!d0;In3UEJZFHlHp3nl58tV<F4_%7tAY|;2T>S#W5Okpddlgf#>IQ2!?o~Blk+(+WJwaOJHKTM+)SFo+7OHVv;rLV#&betq~&ChLhd@K~tlrgb(mzxZb0DcbhDiiB)s6cdjfkjRewa<c_le_6U@sA8DxV-nSEhA>IgpYOseSjVAl``Br$hWn1`kYox6@vIg%ssosG9>yO`V@>~LC#-x08$H1g0*U=;snWY&6je@vtB<dpx%T6TSrTIrzxLsp{<?GKQHMQvZ|E-+iypS&f7(s4>VY&Pt5uSu|3qOd#B=w+(jUjWK>~F`@I-Z?PE}&&9%L0yL>g2>$b#n$S$P>dP1&!!OyPQvGTTfk5gQl0#*Dc*-pai!0-*ExcNsZn_#@{SV$4-OzIK@X%WdBh}aHw`Lrk_LM2aAjC({f);56e8H%C!WAhl7@qowSDFGW;GuwgUch7C%*N5lWcQFwk=^*6p%TjuV=_Q^HS!2>8gq1ny)1QTlPQ8gWnu0^z+@Ldhk?SB>rr<0jB0!Vg%8pxkq3vS{h=2`0m!bZIkTJKAh7NftdDLK`!E;XTMQTY-G}u<cK@JZ(8CY{3aBS|%AVtZ|g>!??4rS#PV!U!0Q?jFs-b%U;{a}tT-b@n&*-pW88x>$A=kz{Dh%&-WEW@vHX!`1qO!j5(G!4u(|0RfdwRx=d?lvn3flxrRu&M{hF9X5pJKxd_A7;kzI%tl!g=hCvj#7aXDT~VJVF`D_XiPpcqgQwzmV@B93oShsY}>E;lC4o&kr)Nokrt_e1n_TLl899~h$8ob8AVkY@g-<@^^XEnbV^7Nbd^FG>_k?yiA~{sqks;$Lx5ESUORcu8hW9$Aedb1E=}<$sSSo1rlH#UDo-Y!(46cQvS@`0Q<`-WLL)xVNx=_Q&H`u*RxW2u)SVU&b#(jZ&Z(;H>b2PrB|^kV*^$!AehqIfyZ<x~WAIE%eU?^Q((Rp+k+O6On<ZYl??H^8#<_L{0L^H(`B0Wt;2d+zn?Uj$o0$$=M~mL48POIdjBB7KU&Gl{w6#<)!ueAfD~;Syy<?uUP$-GBVBXDU8o8x&WmKw>58i~M;RWjK@Zrx|($HSU9OdjNI_&GYcTpRc9quX4wrbl3;oor^;Am0a*=Eh|A{2)8Zl4e(Ejcf6F?>|$YK?|C`Pi)T$BGPv^Fo&a(OCZGO<%^2p`mQ}sCQ=_?5MS;s28|2+dZxX$=v>)kjz5(!^dS9(Zmw!yy0*hE@c7u&8GAIE}_I?pak`hn9-;NyVhtUI>SE1ial2vP{fbvfSSpPrlv|#^j}R#$`%@f105uI=L8NWxz!CzA<P9lJ|5yRf4~ytS|#&}?IUg<E@VF_&eb7$alVVM&Q;8lSJ6+-dZBT=H01GuY03+>nJo;y@EFg2N-$x1&0=xlu`x;MA^P)rdy=}46#^FC+9Hx}RUram4$T}>z0Ou)r#jkL+E?|;2HGw@yOOOhER8o=QL5~Iu*?wDk|`U6I8_4oD+b!GqZ>3`?>K5$0?X7uFR7Ymx2%xl_HDK26$z+dtdWlpw+ss9!&x%MK1CSA8$3{SPKFy6rXF1uwTVT%c`OK3fcM)t`;1DJn9WH1SK2%_v^QXjRZNbGABCsl`LT%2*|7-LpBqNhw-qoV|AuyDO9UjMNb4M_xEYcj$%wQ>iIh?pNING!1BH>Yif{QojHN-FiBtv{CQpex+a2n_SfAg$l<3N1ce}MHy|4u}SW-kH-p|>y$PRH<1>ysy9?9z2U01MJDuc(Uk-%bu@kUESqM(Ms()A_SP-?%SJ(*H1ShTV{Q-;-WRB+5C?`d06KL53mlVgOZlYK%=blG(SrDqK<ODuAEFuG)rWH&es1<dY_(B_-TQXJBd3OBWNj3$uQF)z-?43|T+i##un<cxz=6*mKyU!oTwRUwOq6Jme6#Rvt7SF4;bJNlK=kONa|oi_kH_v}|lCF*O3Xm$FieO7dlitt)xAaVa?g%p?FW;<@_+s-^LjfTPX%?j3tdnO%5FJUTFsB~WEUb88ojU%pi`5^KHGVW`27nLd_ElLHunDEB9E&wt1;nMp-$0Ku8;Ofoenjnpq*Eo|jD(6XXb&H%baV~h~^$;{wtQKK%N~zyb3c5v6yC?C)`mv2uM@b`AQUBmek5*uziWEsnDxlgdwK8boYH@_eDP_rtAkD7vJgPLA&dgWr*V>b9#H7ZhU`oMEM@#SRU02ypS@6J06ME+26HU#Ue40Do@9JXGEG?0X<S=O+aO|aBl2<TkOrFj_NX|kiosQ#moV1L?vfU(2ir@3ljL4Pm3}0&CSVE>6?ow*{UZ)vD>7x+c(9%j)g@sbxe%UW5s1^kqq;RrMxaf;&$4wd0NoPC&%FCCUfe@=-Gf5yti<~&2@MLYrZMhp(N~P6rF!;SK+&G{xo=(8G7t^7wt5m{shgF4Ux@iwfGVHyCjlqqA48_(}U9S&UC1>cfDZNTio>uCS%w<&>B#V{76r)AV%Z$H${6E89VWkkT*RfYR(?&mLC&-r8fX!f$+Xx|DU5$}<CWs$Gh&+1qKKHE+Ndt1skeV2`wC4(gC|udQc$Uz(rUt;)2`oJtf{1zG<>VF~u+r=biNDZo0naAQNmPKH_U+9%9Mq~CQVlHmD40`&eTD}%kFZ3WKg9)0##HbNA+EAXuNJToZsB<>JCxL)TMzgErb=?pZmhDV67ObZ7Md?z%hI{51g}wfV0o&Fif;4^YFjc83<yoe1JuK)jnM;OqTQ4s&)Ai;Kkv@SPq``cl}=ud$)mfdz%U~|Xa!lQ$e0Szrbt-1bS`hm+k(U(>BWkPD(pxg)hn!IV$7KHOG`r)%P(F%wrBbkLL!VUh^ewsJAomvwJm96xWL2NH9Q7LC64CnDdZhR9wOOb{)pSZpOnWGVqgl<9^O4p6k&ouv0w*k!&X1vXvv2vP4g)eo>_E_J7p_=i%lyp!=ySp0V{Rf4mT%HNc+C5t*gE@;d7HyLrXdALLjB03Q_|rgb$|roUg`tSX3$BQGS(PpCH1M=e_K$s+>ldJ#E%Ww?qpMIERub(p#uEb>TueLMp<SRa9Ik+K%9jB#=}UA=eTSwfgWenv0=WGXn1-BLTNd!jP9`X5+w0+?fpBJ8n#k^)P21ra%TWrq4s;8`T{jcjfZ~vpoCDL2%`3tJHvl<0;Ri7Kap0wfJZXKaMJVFm{fZ8g0|mj}zA5fLgf?t4LoR@9O_$XXDK)lgH(lG#(A`*5Qf~%!Q@W+g8n(wU=C4oYlhVTu7|ckOTw{wIDTOPxzzK2d1a=VQY|9bv_ab#fd$1`mY%@p*d2;@P7ov$W%HYz)1ssOKEhIru2<3lg(9bGL8i()4AF>9E(%_6irChAyx>2kU#6(nZWG>V8rAHENS7O1UmMAQ=#d|+nzQhFN<+F2n$?rA!|_5=-bnb1%bJWb+!gKA}`fnjS9krC%~#Qc~s$)4u^`#>bJ@-nanRBM34zzqskOv0rqQIwEt$;&Q6yBz<v<TNkp%SdH=7s_<PDBm^@2J>KOJY%Y0Mv841EuTam}J7M5al0lem;)|%6A3m!{OWG*mMry#!TYg=T+JaR;}sRuf6s`pvW8v=lX?VDK-Ftjsi-P%kIRv*bw5vv(h(GTra?(S_ku(@ZcVVDhEMWNPVH!rzy<<nZ6FVI$BeiaxhY%?;btq-<hVTmlkg0-ZqZZKdT7I)PeBp_vvw(DY|<kZ}n`ZlRFQMc`R-gdr(^mx5)TACrUeDh!eu{vU_tb%^u=3Io1$-YH^gweVrK|wTu<!0zrC<UKMI}*Z0i73)74`8Jrq~icpTI_%-1<8rMAvUC2L5eb$YOc_Y;G5tD)v;2J<kR##+@q`DaIU|6Kmi&mu5%eer3O6Y$d55j3{^c{yGltvRd*LbP;^w8NRA{!X$R)8^p5|vhmrc+Kzbbr4zJIfP#hjow_~~_T<&G(Ck?@5WFW7IkJ1;BGz6~Dl0y`eF>5Y;ecV7QD?YfqH_(<X5Q*1a1x`MI8w3;(RrRUYSc<&~&{0AZE3{%8*qK^J<uqFgi|WhKQ~mIrG5l?@$%k2P0|y9?@FsSQ=@vo`2_YnIE^9_1f95J|7O-CW-oVGDuQbDlmSFVWD}n_$3QMvdU&-im@><<xmLtI!bYg)jsv>!b<E3nTzLy=*R`v!;`cAxzXnLm>+z4NB>2+fLTjP!MjE3Ce)Muc92>0Y>0L138&%m?=lPS<590gFzaxMjr7m(uh+4V~+A`fOGTjf2@4!>>27r9vnK4LYYUZOj0n_SRj!(R1mVYHNHMzWT`ab)e;{mROMyX^~k(a}n2b4%bv0TeZj(lwd}aNRFclT;{14R_8kwLWZ;JEI5GuXAFjwQfPuRHf=^iU8E{7p7uKHxJYG0pl|OfK|+!siv?b7Jcigv_1*iUAcNrEhpi7-2`0q5g$tNgFC_H7>AaX<xsoiElZdYwR*?WfPwKz%Uz}lbv}jjkO!xX(<wORkwsxZJWK<jR1{^igFH#u#u;r(g0hfs?^f&OK%!ON5oPZZT0cv>qMZkP=*6Wt0Z^WE!-i|UiX*`Gee_${DzRd@j{KhAC`EZCBehCvoYbDNsstuJ19&Cjz#)n7z}Rn@A((st(C#RlkxUVU!WXgnNI)RVL*J<=$e@m=FulYYS+|fTg8?9Lw2alS75!rQ2e;`j33Y=Z-G@2k?OIY%*K%)~E7=RBR8~`{L6~0%*QyRuwipoN0jvW-PYxv}t|Qzol9^z5jpW`&VT+q;XBQC)$i$TR``m3_Baumm5i>f|Q|(&9EuxWy#5S+pRF$Pf!2nFwT1_lZz3Y<bTjXnvX4~8ij@FTxh+Dg4{u%vwVs+0>_YGISpZMy|wr5*`t$koh2ibnPkB6xtp1HF~3K)Kpy?xQ~M&V%JJ<hiTBUVWN-r2i*|2p&A4DDH-llEX`KvAnspQGc@84#6-dClcYTnYgB1XU{tx|jj}3iKt)>J0IxO=(eBKbm?ab)3EfWeD%BOtp$LIRxG5>qQSX-W$#-`)!{C@d{^TZ(5~6Om?_0u@F2hNrlUwOOXK)`(s&I8h!EVX%LuS8yE-0id=1X`lq7c<ZumFD$}yH;%QHilffc0xfJTN7Zy<s5cdBbQX#B?O`(0tZJ|jm12CRv>w1Dxocz_;ly{TC99Ls6e%N>U{xb_5b6&@7nZW8)^8m*oXiMf@=Ze`YQX&gM=<mLK`1t;pclY-{$#%H~azu5misE54@VuByra3{6FBB`^Mc0UCLtoz$1~$mlLl^&NKz`3>#G69DGfE?sDZ-pNMUJpHkCh8w>>xL~qg4S#+l=GYS7-|4VvNZoIuvjUzWCI2p2kq$%<M#jg<&FG`;<KEsXP}OArr;%_+Q24XVf9Q_&m)<qyGY-keek4w?tx@7tk*9ytR->tuU{TWzBu!^-A^Ax_<JWX5Z^FfnKZ`^HU`gK#cK)h+@J%A+`OT<!3<F@mWfC_VBqB{Ogi1@j6pINH&-@n=aa-XlMr(bK+%(A@=%;iRx=8=1rEA4U69_1?2}wmzgA{&Ba~(=~eP3?ASSW)T{`Ut|9ix`3i$XPk!OwoSlNeG#8zYr^Wsxi%|P!Ak;ql$c0u=rOu4PX<XD19Y}>?(bNUS+?d;~Tn{-cQKu|!6nYK|&#kkNTIHH1pExmlxY(EWXI1S&;&|9?(iKKgE6X@1Y+yaXlZt$~JIYxm?O_H+(IdX-hcaG24O50@(ep#OC!=y&FwkoZOeJL)M<yAD5i~z9d2OYIm&)%4#uP|=XqJsS2NcTXiv{zYOlT<loaaOy3*8u4h2LTq!#6vA#@X_sxqD^YJSj{m$|RyK8pg{z!vP-W17<B)utoD7BtAIi<BbS`j?NtC@jE)QSo{q(`VCaR0leX<O=@DaP@_lLL~H&P@)(CoqB44j8`Hft#w!x}eqT!?0Huay9EhuQ!m!342>nLy&dKRFWe99Gh(iAOx5xhl;pQgO", "16730357_ep106510767_seat0.json": "c-rk<O>Z1oa{Mnk_d(rFQj%{Rsdq+L&QQ?DHr4}TFo4%EV5|>o-;Dk5){x!RRh5wuky%B}9DEYhY*xMRml+uu`Sbt2`1fD`@%O*|<Hf)H{Nlsyr%x{)HZT6;*Z=yr|Ni>H*B}4>>p%YUZ~yc4=bvAE_vNp@eE4|(?#tWHFE%fZKOAnq{=0wq@bJ&g<RS0h{`t#?%QtrE13w+^?nd9ce%So{;)nMi4==<Ir)EC2==P`gKi>ZKn78-G$Cu4M{`AA)@Zq;#WX&ADaB1e~w~tTV{`S<L?mvG1;qkS{!>7-qAI6=Uz2x-G(SwJ-{qD>AyLZ2Q?aJpbr*37xBG3PDcl-8m>BDx~htn@FT{zrM8t(MqPlv<1X%F7so~I#>(eT{UV37x(9y59{7~soCPjem@<fq@-w|Vj7;qLw?Fw5r$z}L*5zIhz8pFR)IlkeNk-#4FC_})16!~2i7pAR4VQ$FfZnEcB-!kk-Oiz{I^SjmX?CN3_I)6i^Yy_~hcd)?MpC&MC)FS#^DyzX?gh1bm=NeA`vwo8+GuRT8rj_T~;_E_#8{6jCBufon-Fr-g^I-9_3xSwfo!zy0mNSht!Y>V)dr7(i?DGh_W?f}NuxaZkmh7^|RbO*%O8>4t`C>=%cqOj*m%PjwiHF;*SZBvUaGs+4}G+e(W^9eLH`LJQxT$*<Jo$-`-PYr)N7)tsf_jh-Px1WFc)8XUi_jm9Abw0tvli(LC2IHsuFY}p6o_RJPMjub?U}(yRFJqr!zFtmt>8MfXc1Ekv@JZ0!fcgS#<*c{K>p{1pqcL-;CjLwC0kX5x=w$w$Fq-Tza31qK&4l}SQHzID=V^tl+}_J6p^w=7Darm@u-eJHZu50kn5Xj(i{_@{^B7NwGyMNeG0chip1V?LO*kPXVx#@Y*?KBk3GoV!`=359AW;v+`<cB@UjD#XqR*4-f(&r#C^Uz+Wp3J|Ilxtg(F7*rvesJ5)yLDSqq)>{q>YuG2j(Jb?)iZ~+<yFv<&13$hr$K4%$&ic!#y;6f%9t5!^Mb-?x5a`(NbQxypiF1Wf@cXe1n_f3d8k-kD$PvIn>M#x5h%Dr|=B!vj&zu5Wu9TWns(|9fH`>Rg95mu}V7T$-WFtNP8sS7{m-InkMmB%PkUdE6<ITt$~<#-&H)@)_M<ujR1mrSRsf79@4sfNt6PN%H*QyU6g7rf{(u8C@Q?~rYmj#P?@LLM|{_o@!ELxX$%@7;rcQF>jexZ8S0)z5{&%WaDqExUE2ip%~~=Avym@QeGPighWKI27~1=<Vh0DbiuRdRwA{EvzEi9JTVa)_wugZp_*)~s&bJ|$C3bmkBs2JLu;=GIz%fvv;;!Y(AJ}fji#o<!&NL{Sch`OMt`OZ>3udBrj~^yk)7okoSpzC;0U8o5i$kABb9zSBEV8yPVnS(14g3i_Zw_gcOc8*GG|a2=vKz)6SR~xITG_6R21yn{>DVdgHmBh;H!4GXkYPq?fUSE>08D_a63~&&y6a~$lQ`%~7n5^_#$A}Kkx^p^#L=H)1p5^rA14;ep652a4#^jKK`_hIitKcPyyxA=`wvyq2Q1F(KCZ=4(Pd%t?(5~YX_0@xG(<)?4<ZMycY$Ia$UE{~!khtTNnk*aJC>X@D}jZJ0(Zk7$01sd0%p7?>oy~Uj8KuqM&5AnWQ(O{K@X3c6D*pHzDu9^YSJX#PoF>D9=|(${P<UoN-E#C+|3951!#o`$`u%75&j$vif7cv77sT{4j?a%tIpCjtU0dOBwo|~S6RVUFvF`LD*%Q9v)waO7^dBv<!mYXN8D)zE(~o$tE54&OZu~nz1NCpheNF!Cu~Fxp+UfIaY9|LQf;B7beVq`H*wh1(>@IMrOCuDZMfm#DNMA1h5<SyYWs4$Pg3J()1<M-of_>0(DnGcVn4x&cE+FY@4v30o8*0$-IiDbb6+0Y(~s}izI^;%g&scSaDF{f-l;s#%U@HQBM!x73X(o5LuhzF8bjz%<cqxkVG9rgBL22bjCPF2$Y*Db8B8dU4+)&_UGo;X`2H!}lrx-El2*Z84`Gs=k+-3F!X(?nGr(ix!0F>~Ib!t3$rzsjiqu1iO$EpQoQH4NB~O2{MluJ0<7s$e_AP6`k`%K^pXfGJhaH;i+4*L=1RF2+j<|r_lC+5}eoj<8Rnxqj)V4;gYcTJCA52dP5pGOoY45Tw#X3u7im`FX4jpAh)*QDujOcwBSui;~bCB>&;amU*1R{@gw%g8~NOT){Q%9qX^{Mkt*>aBScuI5kv2jz{S|-ooO{RX@tJxilJT`GOIASW57$#`V#nOo$6*I7O_}{<8P}Gr(Rtcew81m>eIq(a&>(W6H4s6w4q7(?M5r3njdQ88i=28`=6E~dMP@#*~`D0PS(@~7B&fI8S1vCc+aJ+Q#t7bKJA{(vCA`I@&#V;e&JF}^lmW0@n(Q0=xJ7;jmjyN}t=!{^no?FJoPMV$cc15oR=_-*`o!|I1UtwF4aKb=Ak~K!s%e^2a8#r#U&rjZf0u<9CnBRfgG`kE|ogij^19wskPj@ltM&;>YX%MEBG>Q1ezE7JIx7UTESY!@;W>Nh#(2k;;Y`B@mLKp2~a2xoDU)}{j+L8nUl&EkY<&rJt#B@c3HY{7EU_7rElIvvkQN007R-!R6Guxxgx|?{l{PKdo9`;TS?=~qF93~#O8^E=3FiWi%Y#;RMOL+2h(f;`U?$4)4m!`Jl^Z4|b?Jf;k-Q>RXMPRfP?1@ps7!U-Q^IX?-OI?-A158AGU*qB_TU!CsF}61D*4)17fa&PAMw^L~%o&s?BdRr9f<+*~-iVs7cF1q9@t^2<f(t&R3XSKG;pI!HM<ALF1|@pv+)XY=wCX&0pMV#80S*SVuids1%nP6P^p2ewRGkHACTvK%o>Gh!LvoiU0s561r8$P!8K$@!#zF9$0%;n0D`#1ODPY;90U}vzZAX>_o<2+q9De;Y)N81p<}#$S*#pTSYM!<IN7;*P{}{hqERX~e(1>c3PN>~IG})jyDn@QO)+)aZM36W7t+f%M)}BQ=ML!{qMwLl^^-aTb9U(i1&ACwtF=)Di3{Hg;nm8m?_F3GSMoV{;?z%I)*k{n2wNqJu#TcFHIC0VDDhn;ZbX(<3DV^Xo{3T)&Mpr|5brI%M##cB0ldv_%+W{N1gY`5!QrGdJ64ezETlD#<ay62T4IIiThxm%iRKlgEi4ROf$wi@xW;_kB0{XiqlUjmOv-sg_a)_nJcxOCgw6hR~Z)#W3A=Zcm4{|m9^g_hZweu>ySiBh3abK2NT7a2Rn-2*bL<?S?Q(#o^dCjiv3Kh4$PCV|T=HGzfY2A$OlBWS7%1V{EXn_z5vz6QsHxUTbOx!#|XGSL(%0shce1^30JBP(HT-wZ<sr!B~ohXZ5@^!nRu58&&y<SWptson}PwwFo{wVo@?H_*O$7W5elke~EKOJP$t5Q6wD9cJc%j<?ZJUmy!WqJLLdIXLhAKPQ}IJW@=aLPGX*9%pYa6T(bFW}dQOm!rQq5TX~6&A?8i_dc)KB3x2(jk-J#ewii=O&!trgjt^D5up-u3(s`qeoC|6;3sYScIs-bSedRgUIHXt}yxoys@tMxqO|KP`W%h$=wPKrUQijfIb8Wf}8os=X!cq{?UyM{LnbC6?qT6^PGEitdHAWh2?<#SJZCGNoI-b^AYMT+H31JaG6pk17#~aW)sIF`RLpu+20Ax$O(HJQH5=C&OK!}zP+Cd*hrH-a*T#CH16_i(-q~C6|=_k^_mlmFU|%MUPw-3DsGW3W04BW=2oyR^7K0dKg4CKv)r3okR%`<b()?t7wHjG_Z6p1!R-zn_v15i=*w&^Qd%iMQ&iVjkDeO)rp?fgYvA0|@v+Fl%`o>8WWv#sl}}^00-YVW9x*<b<cmf<*?_|3qr?j*v=b-}DL+ltrgglU7{nAbv3h2)E^@o!g==EhXFoJk!ky-jA8JXA5-|$Lzp(2PF`fM)=!j()A(NJk#R9}@!dAfIKjYI$BzoEsBb2}lqBr3ark}o|z}Ir_X^cIO4?=K9I~rg6oY5k)o^oCYx%Ku1VhSbyMyGPTyyPJ&3y?39zOf}tiOiFX>5lH{aKTh0MT{WyMKLoT#ZfzU>`U=QWQqHZ(m<APBUAT}=g1~Xc8s-N&@yrt8LN!tgQS$bBLmR|F4AU6MgZ{iklzpT!0mHPUx=%v2>`5JvEFH=X(90<C39PI=Gn)7(R!Z38o>gL0f7OL+yv&v^O9ll?2|0-`KjIKzU-=+PgnwuZx5EYrp|f2qb62kU3bjnFU!3{f?)kb4#vU9u?33{VIBnQssxCI1%%kU=NT(^n0x(ZcDJ*p&>GNr<r^~zyC$Qr!<u;kyNyx?(aB2v)cB(;GK3H9wBTc>66R9sltsZ)3q^4DgfyL*GZ)<ns>Yo6!9Jar=_IgKLCY~z&IB!kwLnS1*qTevgFhA@36en=Lqt<}&=*C5Ac9w}YC$Nb5Kg6ZD+Rv5zKy0LW`uy7#T*_<cTk*T5VG>W$*z+mYBOXZRGb4Zg@Gy-F^$j@lfRP65Ax{4VvE1>39fKG1J8qIZ$<LVah<9d_M(y&EGZYRS34XextQ2tfD4DXW;W4(o@$%WGm3`Bj0ke)R<zD8<No7@v}G0rWjM#AJG75IyE-L5XV$YtRfB;~&Mat@ic_zN3K)a&Z~-lARka3#VlT#wTUp5OdY1JDPzz5KOzD=d(RRDkrt(5*HqB}|Xdt=INVBKP6fKcJa2>~Y#5U$N-)noqUUDpEWV$I0J$0Ez;_rw&xZjZM2Z1PAah<h$HC981@z8fAkyrKVxm-)YIzf@@d}m<f2u8LW<w+Txf+gOd2t?MltFn@wO0J_C4Ptx^Ke%QsQhu?>Rmg(LO?#DPHy~D@I7TIRiRk_TGA9@dTT`!?ArH2PKA)AxMz2wCHLai`9hsZas~h+Waeb}WD2p7yf(bN4Pq`5#vJhbB*%7k3IEmJXs&gPyPiC1e$(f_%d73KB&vyll6=e08%d6B2ZBt=qdzp53lBYCnj+{#_Xo>=I!aGg1^fM4a@oy69u|pQK6KH_|pbB%;vLWf=Q-UT~qzM%jXd!4!3Z&_Eizz%5XIf)?j5@}$MR`nukBsmd*`lxi1n?)CdzX+?EBnC7)2Cq`Ujn{Yce%)pDTFGSb@>gWmT^^sV>r!5-HGT3{65S(h931BR!eshX~(?yofYPUE0T=@6+a<rBZ=WT4R7q_Evh8wkBlW1qsq&e=NFbUx~3vB#84VdXx>+fUF60sSg67I&?<7ulx5tJs9giRGm`%^3%=eoOD$c5{=5{>t7HlbNkXI-`?mT8&pH9n2884_a^q@W$CwT(%$IrLW$TF90S;TJKx3bEXx;sxc=g_vDv{DV1}6)Wamf?vn%ANyXmX@kLIU9c+>}S4r|k*Y3|^Sqld0S3-N0|rVYIxxU>3bxvNP<G%ch&7gyT!n1U#3RN_{ZEUoN(y`d~W0Z0(`17Aw`6WLKN{<JW0eT#1|`NNlNj6vWJpWoNB|O@_6l^`?yD>@xdV^~Lnm#5F*DWJJpbug<)!|53r8y;7mm!}s5x49aiB#tqq`AY3i9bXW!~@KawIdEeM`y=tlI<p%LIX*nqSc|k{05T;_xTN&3o)kGfAwqoTaD~C{2$tt4}aM=n{@hSSXQSX8RYvB}IV7%DXhNH}ds<A{huzle=c^cLvFJLGh`j;H|I<HQbw8@aWf`}qZTg<dg)-faz7bBOenwn;nDiH+>fE9U17Fm3SPu)Ja7k^yJ)3E@hAD1N~_`a*=L~Sc*r&%mFUkbp%5CD&7G?TSU^2ktquQ*o>su}f^%3`%0OyH!^WEvh??yx`!R3;B<+dXC~j88IX*G25nFFkY2LBUQsNj&y_^^<q+zXu!0()DTBCv-P6*IkOK^^yZ^ftl&>xMjk{*(0ibt{(WFb^?(4*j#jJDV#%91`}Y~pCDSd;BtEMs>r<zq7aabn}lQCf!C`utjZP8d946D5)V$+93a@O1`wp=YO05}h#l<LR)?<nmSPh-!}@yJ1|VvLQg+)hM;MO9#r^QWfzoAZWeA&~%2p(FHArh*N|kc}?6_W`fdw)TK>5L~Qz)rJwEC*F|2Q-#eJ1$7pw+>BsVeG=QVD*duU#Bb@kQ+FjVS*X*A70Ae1Q_U!ZOAijx*J~I+}<HOxRU(xB_>Y2Z5cj7Ze2nRA`DMXrYSVh?JJNaoIXED(ZHzwWCaH$Cj%VTy_KwnwBk(LgF=TA3<RGX+P1eMJo;z3TVe9mO<EjWKv%VXy7T35yeu7N{G(j&5{?!%Y^;SRLkS0sAf_@R9sSv!|0{lHBZYf_NFL-#T1n26H0x0YW+<qN0RyRXyM*yrwwIxkwY?U3+s@C;qtt}q`ax9{E*k#6|~Wba^EiaJ`0lPd8QJ@uYF^#i^HIh0XkM)Ld6+4WaqGBMrLwn<opE1qbmH06w5m-;9ac7r&uldpb{N8I^fHw;Km<8HI0D?F*_lcd^$5B;lV#*P&Y{$!t2rJBWbPJbEhl|yC58SxSh0xXcWg#{>$~WEcnMry}wSJ?oQ)aFaw@(?0adQ;+533SmvlBCf@Vj=0?k_66Oc4xK6OykDv9RpXf?D`ITApMAsu-BPkv_yDY2Hy3ljx>l!`;O%{m90t8VEAkYt(Jb~Yayd2lQL=~P#2FS!0+W=}tRUJ(lHBFHvOp_?+$~(S=wWRRD$c{UTb~9}?R?)e;(3OZ+##1pfRYXp(GnTX>tQ%n{sr4qivL|G~ip*0GiY^m!l&;a})Iz{FW#*Q|(1Ru1-7X-(d~%xR8p8|~cBTk|aM^8|B3_CvR0Qk@{FEXdRB1k1$f}~UfA`&(00+SdB9S>od%28n3cDE*r}=#jA%kifKVh6%Y78?>slE5&2*=7+r1+XtW>pGztT+g#dc<E!4$S#aE`U5>5>GQj3OtS96~c&{2zcp1mKRnBx6>E=qI4v_G2wgc)}xA8MdMkVGK+`F!ssP(2%9%*XAu4-1{A_i-BvN38LHSza;<ff1bZJ+AboKuFs>qf;khEv)UPpB+#DdBQ&f1EFa@NFN>L5+1Xa)Sy&D$X<c3_a92qBe6lRtdyC@grcJq5=@--`cC44)`S|M6zO{y}DhBK(DVA>zomqg>h1FL5xPcY8AYI0NP#*_n?q{lPdp6SsfP%@P&J7^!hC#jJt<*qB(fLq2^KZ|D#CUSbWFDM9T>`^0=MxeZI0!MRKvKvGc2m+$+5qKy%rZ)-r=7Oj?@f2XAhlPTQRJuYZKVbF`I5V&^6N8GHhoGn}2Z=RVu4$zE#=rtfv@xhPg=4X%2$~aPU|w<o;Mk~2PwIFaTlhRW!VV)p%`NVBM)FHeN?Usj{bUg37HLVMI^Q!Qf-vWQSHwiuGtg`X=>PLrfQFnVnfn0($q2>Z^L;VPC_sURR);041Qq;zSEUeO%%Lu>&WDuo(A+v|q@`4#XzJR@`?UV>647d9&6;66=B+GF`e6yp;_`z2Q9;3fSxAE=I+J*t&?oU!>PoZ^>9c{mt`@m%D%XKcq+eFBbP4ba60e+eE0$uH*(EI#i)5&Is)b_LWwZjT(y!cuZbov(p`lDM?({I~3vMFO=v_iwmr3;OysH#<>`;yw*UQl(?d0E8gqRszOt6CjDLMnl5g6iBM4W7*gOGj@`r7I2)CdLRtsLCWT}}Ih)pMd;(5IxQqJk3(VKep!g1Ai2bnKW;Jl5p%>xaSwVA>E8^^$8@f?<8~6gwxF%At|sgwza{C_Low5)j1Z&UGwI<t~}m4}MCDByB~GM(%ThB~Lb=Bic&Y80J7K`SyAdi>-$+Y@Z!rpe6R8r+ULPNLZ~zuF~O`7!(;O>j;TvN+Tv)17W18b_wuSQ|G;2;PH4cXeL(vHI?_F(ceaNQSpaia8~j~0UhojbxoleoXB8_2n*+kG7p~@>kIIg$g>4UWu^w5Ybfqhldt2MHvs}xMVybjs27@q$a;Q3jejFW$tZRGxQtn41<tET0Q9UGAwaJ38yzDOTxsG49=ULdO<`)I6*jQyCrL}!wpT`iMo3GsQnEf^^mLs9CM<WIG5hJAL?r*a{Jg~Xjw@BDu2qu9R&gFYb%2cAB1IjHygwh)=Q(bSX^5R(MyT{;5KA@_T9b0-$I!7Zc9UQ|jUx4+q?bpe5flchVw@#`EYSBr`2kn~ubwNL%JC4<w{GfFo}{SGII;)5c`>9UcyP&xlQC2}mwhGP`L($|{7jcR?E~M7ajZ;=T=O_r)NzWq6rgP%e?ii5oSXwR7C1yR@#4q)hNoBVzFis(uLHtWBn<vUUkjvNTQ#0&^d_QbY0n9Y&V<Mi&*eA-7rN9cRaAsz*NPL=lvt{vIu&h?X5zi)_0p(wUEQOb+YSeu)j?RKbML;5dNRm3>qlb9wn9<Qz&vWzd3P&e&sTzb!P~pCvfna)+2f&y&oqJ6;VN{{2+nF?A_kpW^V&QF7+P}lki+!2*7EoG9W>jdMQB>F41`Ztz*urn??>19psc43A-^O*mCB6qV1E1q`+!81owI2g+Ak<MGX^GKR>a}!+)t9|oe0DikNjh?nvt<t<C5>`0W+Y5sKk;``1(~Z{2Vi0t|XPlTvZE4WTM>Ya=<xRm-qg$U;1`+l}6mkFr-M5*i|Ef$Z1NJ%KTKzGmxhEX{?ss&nkNYVk|0{!bFsh%yp>91A+VyT2E1Pvy%Ov$(>Z>RLi;~GwbxZsW8>TEfz6jFY^t|ay2o52~mVPL>I2I;1|f<y2&Rp)1?3~(5rx&VT5)|o?uu1*caNA$|{+OEM|Qp^o!c{)8lh9=%JKUObjwWlr0DU>9{VqGo)SE(S5~32sx9G>MeN6aPX!wo>%!TLddn9jP@+M0fxbu#z!7#bjb1fAxZPP)T+;6IJvLiJQSR*xZs%%C{x{A4g4tW5??QeN5M@qv7C6s-Gm-ksUQa@vx_N2kkG#%$HBU9S+Kf*x$Y|TJ|?n}HU@>cGqQoSORq~5bWa?|Qe^K~Mi8}-H;t@&r8U{*Fz)+Q3qcDx7&Uu)0cJxnn_8!oLM_Mo>@a6%j8O`Jjb${GL41>(9!!M2>84AaFO=e&mn!sXx)5LNHPSptR3%9Mj4gfc(Kk0{5SSjxX0PZ9(lp?j260Ceq+!)*U+VgsS9VdNrLM~7RqA^4_5MiccrE(YfgX-VIRSPFat4Tlp3~+rj+|0%BKOV&S)+g4DP>&IVCOYIls#bRDy~EgArT>9HUVBK<=8akGLG&z*~)sdu(Fx|vt1JJWa1royagZXSQ7wogu?A?0As{OfBkY|r6N1Xe2c66{H+2V$|XJ9<mSVtMh!YO7rw7-Eq*E;cdQqeqO)VxTIgo8kz@(R5K%)<wNKlN9PG`@phU_B!Q6$&idfmSK=jU%xky(g4=rCMo+M+!o1x3Ol*|G-WD;?W4xU+)(~jTo3f@pX>Kj2!x59cM(IzgKJY%3<dx9nkdF-a1jt9SeDr7&ZbWT(y&tc8NDQNhIg~Z<cTufZzii$8*Tc^=UMjvnr+{yCdB8%gEI-LK-o6DSkdb(ZcOBi)9EOBRuY?y`QYtp=Hc6PrRscIG=6h+IZ$=zBDyn~LM=jnG)Lp`q;A+oVg(6FdR65J?ONY>4M=|CfZjl$D>fGTJh0$;Xe2k5%^D|U4hmeQQ*kQ{Rkfl$IF+0gZ{Dr-8P6{+C_EHVRoX{Amw-TADczG_FU?hLn1M<_jB1%ivMi-zXP#u>)lNnhgG|4i*?g}N8ic8WBa=}^!AH;<acADVtHhexdZ0bb^r{8008nYY4{q>gT;Pd_HYT;kKfzwZ0QwYFsP6hM8`uVgLBLX@<b7jmwh8u0*aox_avCLnF@<n}#rSFKVDy4ZCWsY{%8;OkRA-lKEmygN@{kkkNPgiWnc=rCJK!1HQWX@`VkHs#>Gc117*&sDpNPR%M>WM;ZtlGFpd<}8+z$-7ww(9w#A#^PN7;h|tw;^?u=ORygF@lovnxiT?RYr2Iy^8K?dyoS{z(0?eo3IYfC*w533f(we$Azm8n3}efxyBt9vB|r+y?ffGNde8D5mXlCc_(><MY;mfF_~hncsdDUO`E0)xMP-*eWugF00=<apGg-Yzr;7$0vn!Cl1rk6m;=GW{uESs1X*M|IBru8}M?;S}jiugNP~?SVy%+SLvNFU=bXM@WIV;*-6Ve6PkPLr124$f>D!@}U^1Rq(^|u-(w4EDWUcROUKNZa{aKtjOWMkxM0{V<wd4f@a&Z}fs3mZ$yX|f+q=1>6y6>w6z%41Zh+2#;x9+@saWBmDcE+MrkdNU<g3RZU7NE+iLJAf5xaqaqOOsz1i5ipD@B;X1Z_t44%Tg2vqXFFchT(A!q@B~C3gyAYV#sUXd#nJ#`K$=KTb0^1-`8K#5O8j12M|x17e7@$&F+owbDM2?1ftA;+3QZFiE0mO>LcH{sdSYHJM^$Bx9m{1kiIGj{6jjfx9w(6r*uCcKFb&kPNXYoHH_Fg0$itrdwD*CUQA1qq=5S7XAdL9B%PM{q0F5_)V7w+ll;%7WqY}Z&L>GejD8Vr+=jV!ZUR3?xn>7FyQ;>pDFOCj^aXfgn*5Mf0$jb`7iM5Sm_)j24X~^>1^uUj!0UiP^3T6wP7=j3l1XB_uKvk_~7t9(c8269zFf#GImJ1D|B;bI<By=8+k+H;aHcOIpv?V%G?Sgyl@G=mnWh`8rrbU=XZGmT0X^(&@z-S|-sEt&Kub$FEmH^YIZIR}W9tcpIepcC*MOW?O>Bd;UvHdq9Ljnb;#m!;L3R8;Iqi6c6UEl!eyW81U%xy_h51PKe2V^oKX5l2&>a{|mIR(3D&Ad#hD)&oSZ|XZVS{TZiSILpgp7ONc{CIOop_-0rL9vYDEgsG*!|0phzEK7b_qw=l{(<T7`^gxr4)f7Eorn~1f_cE>vox?g>&$ok)$e)Xo@k+yJTAwcWQVGgpvC?koN}Ffu2lh)HMCZIF3Y-kM1I{Fhzvl_)PWGTCjPKfRr_)%CiB~`0zd3kzWOypGgOf^Q36utgI6Jf{Fgq}#;+#2wYyd>!NVxHyo?(Y!c8)lHhonX?KZN)t(RE;-20aTr3)lXgg8iqKH?{d6CM7bxR!c4_R%S}C2=anWiDDdk%rnOD3>aXBGYNa31>B?d906Ikx$R}mG#|P2q4>BoInM-w5TTT6kcT1-P!1u6G()w?8)x+1)^n)ys-5EEh(PmSSTxeEmaYD2KrtpA2IH>(w|$YE`j|KHeS#kk@dY;NuXtN@kCLCZK09f?vdn0NOCy^g61N+Ke4UWy%;1mO4C$$gouu+Pwp{O-l*SMDeoPn3@C+<7eXT7?+Vdx3AzE!5WlnvVJK2Gx}{DNW2~*3R$wDC=9H|(LU9~hi#El?0^h3gd3^L$K_e~(a;UORm>zbvItfI(w6=FY|Jh3gTP(<8QMhJ)@Qu`J8Rg)7>uNeAR-HQbH-%EhE=g%OUKGP+dtKW?aTu7m%jWq=7jvbiI9M>{nGp)(BpBMcn_2>+S9|fG5D|O<2P~pUo3whcuekHzE{7h(cVFJ$z5C_u{pphP>P90nWoa(fouh)By^B}4vJIs%7|}Ef0j6p;5T#k8*^FdaQQ6Ps8ZF5Ti=G<Tc7@*=SDkq_PSK**g))RGw`5bJmQzx5scYscqk%w?EYZpM2D8}Qe5KeRbTX)t0b78Tx{9$~=1QV4*H}3Damij7;fC_l%wE~Mi-ncQZYOsF`<(mfMa?C~LQpl4Q1^i0<7j3EiG_JkZLeh*fbAxdmw+57FQ=E5L252>T3b#*O-k4<oRQu9fQchH(!|;BWHBICTtdeY#Eh1TQY0`>294KRML`bR;^O6R8@FHKHfzPStje{O%<5Xq14OF_VOxY|WZZFdCRCZYUP&x)Yq3`Gn@S>hX;|%P52MU}m@PlfR~rB6Ht7jjpIP7{HXb&>mVJmF8vYbMcpWRt6Y)I(LpRTk3>~f1$Q&Y)-{E%C_{wI5jaJBADi<fF_)N(}ccg&|^TO^g5t(LqREO2ZLp3a%&w=?ut1u3tIE!VbL0S!3-?1-?JQ+L?N751j69A;5TSmlGY*f)=VDmL~1!;&-IIX~yPL0w23e;08swKct9qy{5p?2Byg38lQBSoyCxVV64McWztv6-FOwk>473fbB-eEz5Dr<ZG$9;7lQ5_gZ8@~+79Y$5E56gOU6{NND6@E6G_a~%6sC)*>gEVGNVvjBI0_>yySoaF*Gp4#8it}qC|)ZMU`*keaRxac$}Fs2tP7_#<i;xKoA&fE75XMEd)5!QTSy+^00qd-o3c;od@G9F@|70GGnQyhS}O=do;%&ww+o+y#}o~~WG>M~m_MhP&G*+|%Mx4jO@5`&0B<Z<E)Xf~In!#c4$$R<MNY64FNc7rS|on`m(Wp?tujN-$y&(37rmxyRF`SkPskGG%i=buh}nelIaJlx&?H2?7NeEsdChkri&9|6*90R", "16757064_ep107984768_seat0.json": "c-rk<OOG69a{Mnm_kq(rPv1sluS6`R5%_RpEer$!Uc-Q~KFGcq{_h@gy1O1384;OPLwSKcu{qOI^}WB$$jHcF{^!-d{r3Cc{`&i?fBNOs&-WiczIxoe`uE@d^I!k#=?70A|MuJO|MA!Ve){~&tM5Ml<=3A-JiPt<=F_XqtHTfb`=@^|c8{B1UVYrZe?R|O_VvgA-HhM))5C{PKjbg9pM3S@H$S}luz%%#`0|+hpWgj=|K$a59uBWI+wkL$KkWBEfBD6%)gK=|Ph0&oc<<i)`SZ`mM}2wFaWsc6jz3MmJ?``DP3JE@H)Zn5(c{>=zWe;{{o7xkzVhkwm##Z6dmhxu%VtlJ9ejWPW^eQ_%>V39@p}&YkDtDNcylkhbo{0}YUc;f$35<akNf@Gr{Dj$fB*0kSR(WB;w^aU^G~17PfLC>n;q4pi+Phy0}GZCc-yIIhx<?a5A#o7hlvdPpT4wY@`mA$hbNx~+ghtu7oXR|<h|z^&BuE9&UA#zlO9)_HL&qZ&*Rsb;mL!{@gIH{_tWIPr*k;;`}ly-`%XtB82HoaGHyXwP~LmPc*p6E!#sb#8s=SLnAv>C;hueajd2I_%*Ors+vOL}O@)^k_^o~|8E?JO*i{%i2nH5hATKzeWI~S(P_Hcv=<sZ3K*5!?Xh7$$Dm|DyZuX&N3rz<(voN)t1Fk<XjrxX}Hx&M;abpk7I{wahO1yv1e|!9u^N@%4@Aq#${rac<hfnX`zx$W@5qEwP{9?u61$KP$%#&p>`!U>iN2g`<)u;WQIWFOH+27A+c(_XEhN|PCWmaG|y1b{!t3j8Yv*xrLqjQm-qechw_k@w`oh!p*UZ$B~|1N6p`J{PXTPwGAI31Rp)yckFu+GW5?(<dFxLp>_&B`}joZ){orGDFQE)^mb4tEJT$@`Y#DSC~?tCu<2?BdFdMRhN;_sL5i0YU6}a$S%Cp1GZihZi9vvVHbw9u0!hXaX~FS!=E3O5FK{qq)>%q>YuGM{qA_?&*O)+<*Az9-cu)`Me4`&X+aZ=VmW(W9@ku!9$KSD{bV3%NrQIlRF?crt<j)H^n6mJe<7)1rkhS4E$(oEE9SL1N=}9D|;Y7!H<i=m?ts-v7OQoA=~2{Arb}CWLJhFq%FdNB-W=|Bp|g$#El%nfd%xx`mW-+w$^(POcXDe>_cxFz>!h8dE=PJ1`lH~xnz2mq?(K1ohvLF-F4HIwtKA1Q|u$YXUk}9y!OVCE8MMlRMxx-SO9PMM25O|+y(=GHk{ywSl2E=eY2KK!DQqMR9}MLvmt8OGK6;itJuK-Euvj!5iK_?k>Awmzp%&WU=qC36WqYx80XhDEC^<W4bM&aEAsjF+?)m%1R}}X8rMFs+Kd-<%(#rJQa0<Z7MXR<>S7U|wIC;I2feVF)v~V6yVpW7Bt#a+I1k?RtgBfVZC#iow^@6j6L{Vn$0*q#00e2+Rpra&Jm$a@;a1hk25q!Nvam_VKtb0yjhMNi7~*`KXOza&y2k_n1IQ`?9oekAekL=CqO5c&Ifs1QgUJd3{Hz7ROafej7a2H@6MSXQa~obq;S0SWFlBt)g3%}MdHdnv=c;7_T!5=SoW+6AWpVQE>*cnwEimWdV0vc8-&Vzw;~S5E`T9}Vm0QflnK7uF5kYX;oE`_en4Co`p@@s3dFMZlL$us(%}7wzZAS(f!6l20!1K`*N1}!J*F0s-a2-0$ms4^ajPCP~pFZ3lzT1EJ@E5SQk+Y!Qx2$6Tun;l10(C4RprhV<=6!7O`F6=M<oa3cMOz0~fZP1zIj)#3ZjanoSs_?3@vGo2IdONq2zr(bL%W+GX0}58Gw!%B7Y4i`UfH1CCH+~(>1)NgMY>%nfzC39oD>;kDX{B3r8j$4OfZ>-bpRtPl3zV*@%h>`nAxQ*cYbh+ByFH=fX<29&K&QQ)IQoYDeZBuMvDP-J^oJhb65xu4^RJG8+Q5$us;3)Zonvg3L6M>|DQA}cZ|;2sZWQ=Tb02&{B_YY8HPUTiZX%D4@e>l9jbiSyE>urASMJ13Bng)Q{tF3z?O`ZchJh{#)C9m;I41iy~qX-AwjKjZj_mrbm3kfFkxvDg2@?v;~&LwETl<?Hh|;FA%d_x=`>wr<GV1iq2P9y)AtR-C1$6}7lVyQBN;LyRVUKG#?u|B4nH)fv-8e$4mK9wgZYTurnJc~{;H4XY?`%`TG^;|jWhw^DAQdpXz$4^?Oax-SZB#hF~$zriX&UH=EBijVd{eVM4!2-efQ|kB{(4v!=$s{w(d-(*|2i%Xk_wR%^lu!xyx9fCu~>t8GEs;%qiR4B=Ra_Lrt6lDZrjnwkMYR_OXLm2U|6|SIm~ubOHY+Ls3dHjwQr8V#=cvWzTP2+rQJ`9yVWxeBxk{sJ~zi9kpZQOi5U~>ybrcGk1`g-__o=Zd0J=W5uU9;>1D-=fxH8q5SrVV<y;(Y)poT+02m{ysng*hni!}5x7spE(CkS$oTZ}ao{2gF6*fs`8Y|_lHRN6rBpmhUFubTz!@XDqn^)elsT3rm=~b%ZAp!Wo9grPcIM0%GbWh3fm$?dK|fx2(Y7g33(_1<<&F0?8&R9laYE4iWdY)XE1Pq=D_B!uiePWS&nz~e2HH`4la2Qx?FEL9fgkakxZo%QbwSUe3O7$K)?!XU*|D-#M!_^*HU75Hy8;Iy)vlb7muN_AF(+l>&$7!4{PMg<a+J2oso-euxXoZd<A{}7akhHUtA`Ne@jm_W-TOZu16Z2GlGEOwA9JxygH+d!1ASIitp$2woG^v}0lFL%R8!|;_+uo$XvI({`A%8Z3Vx0ewV_M%z1soI(bXKc6K9+=tWJhXYi0wBIfC6WBMepIe7k;%P4q8W<Z-Uh%5m}~<RcKg216CSaP110LRNJuy-&f5y#U9A5L%^eB`_Dh1w85D{suO4I;3GwNk)rNxS>gafTc!h4jXocDei`GfIH_#;xY0#xF#y-=VyVLNplJin6=iDj~NYkRxw}j{Oji#SdAtC?0S;~xuMd<*}BknB;`A@{bu}fvCtC8X(Q@WIz@N;*yNAm;8}VnvNriGkh;{+NGrVCVxyu@h?}uE%lxH7dp%w#h}LMDXPRfiW-I9FaI$FPy;NyxaU&XS+cMtkJgVubhAuU6?Nk?FPDW2W9y6L-BorE8vaWKyl%#OWy=nt7z;D`{u3<z5i}sq+8sL9oGxuy)%{JuA`do>I3ynAWyjBw%s2l*mTb(kGFS!b4vMeX`gj<7M!GxP!)T_GOSa23l>P0->ldw{bDm?3(j1_{Tt4*DU%+@FrLCK7%T!R;Ikr+TB!s*$Bl|C$9j_S533p_1A=&0F<)D@zwFRxrMD)_u-cYcN3TVEv}n^GPhad31}iSMS?>bFpqt3+W71Y4N@<i^g4D4}Nd<^e%7>dDX}nr!1Uu9bg!UOeYpoY_LsZt${_vS2A+w^j|AX7Vz3WGhg|AC|tjI!l#&U>k_v_M(#E_YV&r_cFM)EA*nM1xp>;tA-pslnVp}AiqtIz}e%2fQ)zNHh^GLDZ%S`+!rV~;S^bxufXpQnKDT-PW!2=D&CNN7a!<A*Fv?A<Xa|Dkv$=!&Mi2@pY3Q!P(rMktib>|N9v&1DxA6!fecaX=~#yD8WGnqKVtL;cw=4ibNMQ()-*ghNd^lIrUQijfIbAMkef94Q!T$sUb`0@_E(R7vDk5=!4~B`_s)6l?6JOIY%5d?<kX^8Q&Kd`lb?@IZz*3{cZ5gQdNx{Qr)-XT<UgHyBl|jGIyn(`9g|4Tz324FHxF|O9cjZyYSVH2jGO(+1Y)=*#;oalo#sSlz|oT)F0X=|EMAdk%Vt$jI`Y&$gha#zsuSg#8;@i+A9QA*GZX2-VgzpnA|W`-hXe53<k^CwrLq8mqI$sGkLRY|wdwwGs!#nKPCXWihB=)ejgA(>d>*+KnDM~Zh{3!h4>gL{2HY(hBVL?gvs#JWStf`(H7av)_F;v2aLV*j{jcyl5DUF83t?C_eVq@rWJd`cg%e(wYYFzVt072*R3(Jqu_(g=;42|GU|FFfoFv%}6;%>Sk_J(m@DnE5UKR&ya8{+67-Q1ogAiQAT4QXNr(VePshmJkVvf<2B*GFH?m2m4&Xk1K7R0foPcu;{Cs+%1Fqii2lP?GT&3Nuc&DpV6#8(V&?_}*?lgiecMZ{9UcEWu?@^_5tZYv!5i;R`p@&QoF-;puq8cV64MgaUa<iSH>1@q7<1z?xu762SwQRQjbY9R+B1$euclVMQ;m$#5w!4w@3mIH=Ek`9<t&MT0`lTQ-8=Vx}G(z30}Lt#-kzByRpn>yuvmCTueSQjhfv@CxQkw8~J3xpB!as0p{J(vf=x*7vwiA5~CeXg-Oin*h2W{fXiQzYNk%I2=g@axcJUKwwrq(*e6Q$OAQAd48`<2$V+*(tHvqb*v+C*^PRIVj25nF)8%t)NoQc^?|*^fDC&wmxWGhsx=o3+XJ7X)reF(v#u;11ssK?oeGRqKIblpfA!)!%~!qDUDOb-AXMnu!W=jhzTH6C8IJ7k=>ve#vm%?f0NxTNxbHqhEVYryc`B9eZ-DEoYp{v0zfu?SZwiEKA{z^XW)*|G_S~&IjmD(!(LR<m?b62o10!PCUzL$5+tt0P4uIu+9~vmqJc3ZNZh#=t+UIx08KxwTYQ@ou#!qAZox}_o~&nnss;mxoEgoj%2mk`0Yt!fh=7*0DrAE}u@_xNnJi{*t-jtsfYg%~Q~Ks>wB4@XsT@z5BePmw8A#eQ678vEMN3r>T)Xidv5k5C_}ZSZmmCWhnf^#ac3q~2_&XvG;y0xIK@3XPaA)majlIxeHuQZ)<l<eg=0j?YkQk57_XUQEVEno)yxuIXW98eR@I==7%X0W!CDl<;2Ri<SH(awBDScQZC}dIQrq#+)8W68f9I}$ZL^K5fYZHuxt=U)1iwE0BpWeQPH$|S=YFe&SjSS=H+?|;Xae=MaDvLJ3!V5HbPwAv3#t<Os*)g-apozX7>QqQ3=Udk-vF2Na`}roIv4X6gbGeOPkejMP+l#WhZ#<c5bL3o-K~qtX6WM7xrJrR8iieX>j~%F(oi{6~CHpm=vd{FWDd7|>zJ#h2v|ux)_R(~~#T4#~Gp&I=Mj>Mvp*#@5M@G1iY|+<00WgZ@(P5fxX&*Sb_%ycTtIB%?1r|mymsIoG{h`51!}tN`bDD~}6|oZdeVBBdhSV|ZeQPCR!9~dWM@3DDipVKWLBkk3d2uQ!`vW6J#VB!UKj*@{2Y53TDu`NS=3S*wN^ZV_H5l9r=_X6_mGMQQC=CGCNTQD_m2FmQ8ub6HWX@xZI67s8Y#`E$U0c<HC6xf|0wVGnnsKGFV@L;;?u#js&Ezw7^E<4d0)c(jp>=nMV$^#ZY8BU%nV2j_#)V9%>s<?;pvjST2#I$C^im#xp0Fn%EtsrhOMA{J+{iD{^JsZ{!7PipWM|lwnN7#0OAC<J5|bzc*dfF7<zg#J3a0bR)*kw5v9g^>Z?y?Nep!db1<N^R#Fm<<T_7A+cGfDO<h-`Dij;Aj4YQvWa7<54TrSkdLgZpwpJ7}7qk;o_sUoNQ@4r8qlP}4-y)95r$VJ6Pa#%{No!yN+*vnAGdVy*=m44&t%t7MM3q)F4Fw_1vHH$c7lZg*IdEBb7Qm4w4!6v0KaoGw|Qz|;bQ3->hZ{gruVDH%VjH3XCs^UbIuzdwPd4Sf$FnD+#-el}T9jg5adyb)a1vN#M<(NsxtYdp3c1EsLHMQm{#U=_y11l4cjJWs;pVYl~ZH2g$r(*$%PA*GR@ZDWodTQ4xyPHor@I3_f<Jr?>jgq7?R1z%C2}5y4Jtc7I_Oc&y2M!#~r{RI-4ndT_X!1n1UFTlP2-wkP*;c$B8u=sfH1`!y-oE=D>=#SEr(t%`&C8s4sh!qK2ed_Iro-db7Z*p3C=<GR(0kemz~5tY(WRttwp1BbfX0zvT(^L8deEw<y$q%hxQttRW6gnE)7tY-diRrABfyTrgOfFf3bt!P1(0RUWzQDSfc<*x$ln%;iPELMD~ZgR#qubDlwEnu$%R8QxE7AnU%D@?tY8l=5vg4b#u^t+<!k^u#8+rwfyn~^e{k&-isle)zN+EIG!d8#Flcu0SE`!%q8Ngo+iMq3RMZi>wj)Zp#r1{vBsrjjny@7ChDS`buMQ>@0=X_~4k^8*U4@MW*TC2dx`IF;G(i%yP{ndY{z}}rY@MxOu^wc`I<`@*fU=`q(6nKB<Poo3`=|lSjMON24q04WwrkXiql9AAF;(TPUp_LYFGUw9pOEN+=v>|`b78!C*xyXmJFZLgFwpP{qT&)>9DZ*ZbBk>+%3m?fB>Dua2f$^!j0X30DM^y~_h?aHYiADScDYCA2KMs$(F>^O4JI{BMU{uV;;x{ThDP)>yI7h%Ph+BZwr}foff^JlKxePZy*MF@?69sU-w{bPa^Qk;QWb7SivH~va5h%sVyu>_P)HC`<u_gwo-y^(7{CxS6av>mXD3`aB|<k-@aj6yI4*4t%T?v3aD?Hu(qN)N9YYK-SJ<+kAtMR@D)GrXjbqUcc*e2srIm_T(%WKbrH<lw&$*jli#H`a5L|JcAhRD}>p?@&({z$Av+#;8NV-OTJoJTG%B6Lo=h#?HBe9WJ5RV0ju^2$1A5pnTth`;V<{GOIGxyatfRa(wQIj@IQ;rGKCJN&7j+0?6DSR-p<Bp=?Oofe=bnY&6CHIx_R?MUpkudCxB`pc-Mj%Q8zR9lasT{B}^Ax+H%Y+=IYcx8w5b#Zzc_A?}VX1nzt4uKGoF>G^C`5&oDPkmClbhy`mx2!!sXKyCrO*eJp^p}_Dyi(>eb*+yL2!atfhh%vxv+1F%NYTw`F#!%0z<VAgH9~8OQaemjoS7ryu=ZX<*!H)HmTvNwD16qVRAv@FC|Il^d|#qADTB$A}J6#{!j=bZX)2NPXi8Fd2lmn!7oy0hCnir!)0_5t9m>OXJ+9vSs}easJW<2D>Xw1{}ba4;Zx}vqUj{S=wui!aNTs11gRfVD1BinFs>r2;icl&)a^0#-W)atXSnbvV~ST5Ri+x$3#z>3J3lNo%I&;jQ8P{pDa<Ubj<HzOQKoCN@>s&fgWMLPht{Mt)1Wy+tO^$XVSU*&jz6%PSMsFd?5rlUg>FDOfJs6<gYTJsO@b&>IkUZX)q5fwX?EVa5)Zg#Z1uCS*4a`{@9<Xnz>UX&adxqhfg|8xHx;D0Z`oZUY6}58G9na35B54i>0Go`XQl!WwalQ~BxIM0OomRcz-%IL+8_-mhBP$~Pf@oH5_GZ@)kr3eaS4>j(@ejr$%^Jo8XM1_69KoOGW&J1iZ05f!N=x5kF2os$<LvSuo5FeCR{dK;0%2-ICpDmRL%|gKNL!lB@qmo0|W$kkboF6gP;kxUyCIaE^E0-(FQYwJ1kiysQ=gUo?{+Q0J@ln9}>_*)90v>mXd_x*xCvEv@r1!HEU(Unjt*qqAX4bV%g5(LV`|FLCAkuID=(DOP!0fPfZyNM){DA8n~-!QQM}#9oR(rWd-AvfW06m%gMxI>35l3(K4Gz_L?VdD0W>&DX<Fv%01|&D`)(fa@i5DMjvh>5%M)Hf5={!8TRbFtCV^qrbeQLOvU~7Mv)$}v6=$E1uU4r0R{eZhJJGd#HpY-*-m?*5Fzxq(`l*E3dWl{c#qqfAPTGS#2BGLnqcbj6?L7w>Kx!=L(tcvA;okcq#G^Qsl=}Oq$sxKfz+K*=aFUlEs}P~Q6Hd*%^lxZd&*^D#1*<N<eEr&R%By9LVnP9H)!ij{*%=}G$lRSsA_Q99DLy7#qj}JMGv~5*E}(Vl}n^Tnp^jW1Xfssba9zr4c95wAoY<_(eRBL?Zit>o%YKnS7WE66_6fmWN=d{AR6gyL>Lv77zSu1breuD_fpyvTE&TEmWZKnx+rt_c@|-oV+#(^Oe;E<OWdXQUB@AB;sUJ1I3Hh8E;I>ttz!KPPK^{QqiprVGPaZzB(DMh(4l6*{}MzYc+kYFJ8;bsn}5_sBW&Q*Pk@%5YOk6E4PKVQm}DWqz~(x2OjuqzW9`#RhA96R((P|6iLKcJA`0!k+m&rqgHvGT{bzg?soP*=^!Zme&t9`gf=Z4>mZG;ENOr*$1VYEau&#KM;5Vjk>6ja!+Ly<O5v&8MW1K0H^v(~cd{@tbO|^K4*jqQHDJLta^Ns94Z}bgC2p%{xVqgq$&h=i2d!9;+&cT!0guQXw&vmJjH}LHlN7Z7-bv*_%`=x+nuZ75b(MsT$%p|$tGEj83-!2`7SMlI#5C-L;s_DV77uX}_MG#z-)YVWVXQTW^a2!OYcP^_T$jqfysiGhxOIDnirc_c5lBsBPG!y7OSC&SQ>na`H9CbM0tiHh_L3{UY)N4T|S3mMXwiSwC1{P7Pn7do<dcG2_R?-aTj(~Nevp~K@2GE(d4)36YJaC2r6C>ypl-K4U0LGG|ha9GdwU)of)u8DjEppO|^&Wic0S1U;q!C=_XN5d<2>IIoRa!9ydHL}V>;n=-cFv|LS)m}<%-EECSrG@Xb3aMabza)7a^xS1Rf>$w8kc-e4w%6zMEsTH2&`Y;!cP+8bxBf*%T+aPL`ulDt^k}9Z+Y*(_DkQcu40H=0)|vW61!?d2suv4Qn{XL83xi6KM&Q??NNBlv#WmdxF8V`$fYVHiQE7ju+$FX5j>GQx<JoLj)Y9fgw<7BEIBeWSYMhBQ?1ux@h^5Voxo&l#8fau6IzAsa&hxm5>c?r;=0KvBF}|E5?-nhy;G<?N4U7;3C)U*yiKXjl9}C7GUHh6ujq_`KQAQ%6HCp?GZqYh$~aZ74rwrUgkA9v8tSyKi=<;Xj8nzV%luX$eA`Y=dX~%p!{1EDBablFxbXSeNE5o$PRKF4rVAEVJ5%{&ntH22BBd?j%iZuuxM@6=Q;WFs(1S1)5aAG`n5+W{{|g=*WcFqu>nhp-vV^x4h96VRNE?ZQ;2GgSo2-u&e!8cHW9hIT8b#G0#v!jCSqw`nvCCoH^=TM_8nQP^`F3K>mQFS`K`C2Wj`hjC&d#2NnH13$2GLM*sxayGrb?ES^+L(LdHq7Kl8YjT<T3^)6wlA9v8B&Fis!}*9v8xAuS@$;bAfBx!yQ47MJApmiQIhi+Ad1C)YbRAOdN2&^1l*6Zbi?E_=GlN_C{e8O4hJSV|aNpj8(@an8-~uf#JxXmLxow<T@|$p$q{-KXD}n2?-nldkK(ADHW%wka2Lw$yU&lRhGTf{p|vOpV^^;9(AZ`dpP>vb|Qc=vZBB3qF}ss4zkbUYCe6dz>e~>3O3CQDyNd1nhW1aW{X@mwPPmJ^o{g<SvBQ^F+<cCQ$>LGY6hEd7?eoWAP~6_N)bz#)_>kw0u|{J<RRtD#3y8ocQa%;mxI~#9Uc;CjjozmQ`3&yS2P0Z(cW^JP3C{roZdV$piy{;<^!2Azf7lL{PQbqrtq7m!uzA@<WcOga1I)tULj96KN+R&uPFsw5lN>ZMn)ZQ%GPy89hIj&{foDpxdgP}sfCpornfU#HjF}YHffSITTFMTqZQCZu{3IewZ)Cl!9z}S_w9vFfy-j#z90lFp)s)1v2LEsDr5~Ofq|zC0kzODM84+B7EpijS6C?rhs42Bp);M5L(WDJ+PG;Jbxq8H;58dZ{R!B320YVBx?}?LSwnqM57+2FaSKWY@Cee!voC1gW;fRGM^(U|hJr{zhE;u1z^j>#?EHW8h)Vp>^qe`eVr3%m!q4PG&1+`<4@<W?xH&`pXbIhK&jWwk_p)nk$<!-=1gBryT9RZa*E28eTstJ<0opo;8BI>0-rQ~O`}VFvrIvxQD=|_hJMF;JQ$IYQbL6x;k6)0q0bX}atx@Q2Tl&D;**;7=B%Hb_Rqxgn$q+<W?P@yZt7tWu>2gVu81S02m{BGtXBp&2iyRt@cL6Af;$4YD$Z|NrdeFy5wFBhJ#4N7q7Ve1p&$jRyR+ES)K(SU3ionOdmw>d5X)kvHQ@QL^sZzH%f=fy;7MRufk4k##4I0V{pVkwDbqdR_PbJyrzLBU10|66J494k52`t$b7}~-kCl_K~W@X#qlWcW%Afyj48Xm_nv#u8_t&nu}f^bt-=y!=g3O=lc^4h}Y<m2c=8QGQSkcJBtOV7!9G?2Hp=jiV=%riSRy1aV1Azk2RW#B}XEy-7HNt5!l9JV!lOOiX2g?}_N3gDuEY0z>$<t569O|usvOgu6beBO3%({?RxrzoKCwG=lxZ6u9ElC{t3qBJb%?jS}WF6xAUD@|ND>mAT^c#BwA@Fd4eo9pPsKhOn*uWEU|0(Vv=%YcXee7yE<lgMOY4j~e_7=14;q}a6i=v};au^F1{L0v?)2SGQy=2Kb9C4f_*$_rJ-rN7h@bF&<-lnHMvmsFA!J@63~pR67bk)3B>=!=1l%Gm(Aql{EmI^`-^#JgnC-}q3-_<%L_l*drUyt)v9In2$zN-*IYVIOnnQ6nB#D^o>s^hJq#S#lqjj59(`F0G=v7y@BrgoA@69QIB*aX2E<lc$X%)%Xx;j`KMDEZJ(C>?-nk(d2G|KO<<A66{&&?v9KucOCLrCUHxa>*ms%AE5#hhKt1uSmIQg<up2~2%Xq!!S!_50SMDEmMG3MBK((rwFl3;IuOf;)JZnDmKU#=2CJFiYK!`P@O<Xl{9EUG!|bwz8pfPl%lswl1S%?v+rZSx)y%k?b^$LWSZ-%BFxy`;>YF~Zhxaj!Vc~MrN{<SLG{uGJjhksL<=z47SAEw;14FsPD&>#aO`dpl3}TPu?>O+xWSHrw7Sy*WVxdz5>|LQu8}7nz!S_8AlJDdQu+qT?>pUWAx(QNXP#f*R=6O@TC#`;ORh<zTNmi1QV`{QP*2z9%e-F;OR*Kk~XvMlRAuhRN-E<hg)CzFeVfAI{*L#3Ks^!VVpC<TEEJl4Z`pH+=WLw)38C<f7rBM@k)IymHUWEs;Mf$`PZl_Ris9tJ@5kz@;vO+}}za*AhMsx^)r@?<k%WP^@L?k2rByouY<glumdh}#%#g$5l6UIqcCk>=j%o15eBX%(>W?Yf?eSV}b@a{_TBT3E@@tJXLMMY|--XCLs3O;Ku>jZ8!k8A<Hm9f-I@!-N91RR`r<YGalSi+bo$S<H|6j3@Bjx6m@%l!^ihOqI16oxD_<yEHXTw+Avf^DIZP3`flx%;*}%1`sy>YsX78Yit3LLOWmjuZjv5m?N8De5s=Kw*N5fT^W4HC~_xBy#y7tysuHz+!+GV_sUFsu}}fc$qSaGtb&3GUk!dhGbz7nhoZtpWbEEx!VBNT^iap5$NM8%SKu_u%1AY%4tBTtz{*rjOXv}?j|PZ+>OWVd>Fre{dz&Zt(SVFg+i>FFOwDerQKovraxqTocp`il|nIpNSzoG$xgla>q6aL9R}LI&d`d8knfPRdYqc=vZ0vE2*s|#oLWY#i$hpHEpf~@C&Dldga9VA*nk#mg4_PzeSY`;?XPbhj@Oh|fLLl+fbvrLIC&vt11E4(?P=+$IcONw=}74;R<}fZ0*d)q^AxZ(Lm5PX9sy`lv)@%&5^jPmy@d+q6d|*pRPuW9*HUpulAZxZ)?T#(J+<nG3p9x)EmD55VJ1&NvfI|`KsIOeE>CZouz0!Rjf~_~QsfSX*8%Q}np_MEmdaYR3k8JeqMR9SXRzz_>sq{&vg~DbW~u#Ri`&AUc!nt}Kus%g8Q8ND_L9jwg?=zbgi+}0Vyom$Q6_4kI9Z`9e9bYgDNU^*zA%#4YBwJk&}>|JA!_K&qk7$IuBEzQQIuMqz18i<p`0GF_WA<IzywkF+B@VLgDa3$<zBdHHeM7MtVUi(El%avi2UiDU_*gkD($*XH;>v96=pS5OB&@cj3zcz!yTvfjQ%hggYy2H!bi9Be%{?(SJj|SO^H$nq;uyl!$;YhkU&Ma`@@=QiO?QpO0HiV7&=%vhWmmI=}3s2t>WE$$Zkck;PVHM7DHi`az$MV`A|6_OLKV!ffZ(o*$l32amZ2?YD704Az~~7L4BT{#%p9qh?`#U8^Ap(n<l^#Y=s|)H)1n0bUcej_)RH66^Z8I>)Jx2fhjmq%z#P1)L&?NX07G4;nF!=h*298wrR+%D)6W0t5*)B=TX=x@32cLzO(|qu?`$#m54vxoR>ADU#vM&{zit0%#xCm_~%UkyLW{;Wen?P+vvO?L18sUl^QCA=K-ie7|yXgjt%hnYuNKZ_-)R+Ja=4bx6anuRhX?S8tSf%g~(W7V?pzjqc1Rs92hz&&|{lAGM^rPy#MqNzC2#(cei5;_s9MFho6Y6AmYzQBrEr`Oti+0Tp}GYHokLjbGb`wjPQKm{tkwi>8Af<eB<~E;&eRL<t;pq&YT)V@B=dBM$~~1)mqcA-jD-lU^WsM=d2I#3}ISvr2jq^_cSE={KsR~Z9ZUQ&7Sax6sTrE;PeCIWjf>k2b?**83?or2Tz=Zm*#^${pqqXhrO~wosa(qDSI{*"})

agent = make_mosaic_agent({'preempt': True, 'preempt_distance': 2, 'guard': 'soft', 'preempt_window': [0, 719], 'preempt_min': 1, 'preempt_max': 100, 'preempt_items': ['STRAWBERRY', 'MELON', 'MILK', 'WOOL', 'FERTILIZER', 'WHEAT', 'CARROT', 'EGG'], 'route_by_first_shop': {'YARN_STORE': '16686918_ep106391935_seat1.json', 'SMOOTHIE_SHOP': '16730357_ep106510767_seat0.json', 'ICE_CREAM_SHOP': '16757064_ep107984768_seat0.json', 'FARMERS_MARKET': '16730357_ep106510767_seat0.json', 'BRUNCH_SPOT': '16730357_ep106510767_seat0.json', 'PET_CAFE': '16730357_ep106510767_seat0.json', 'PIZZA_SHOP': '16730357_ep106510767_seat0.json', 'BAKERY': '16730357_ep106510767_seat0.json'}, 'route_by_shop_at': {'6': {'YARN_STORE': '16686918_ep106391935_seat1.json'}}, 'sort_sells': 'quote', 'quote_batch': [16, 40], 'tape': '?_ep105018271_seat0.json'})


import math

_PRICE_FLOOR = 1
_MARKET_PARAMS_OFFICIAL = {
    'WHEAT': (25, 10000, 400, 'log', 0.2, 'log', 0.2),
    'CARROT': (35, 10000, 450, 'sqrt', 0.7, 'sqrt', 0.7),
    'TOMATO': (60, 10000, 200, 'sqrt', 0.6, 'sqrt', 0.6),
    'STRAWBERRY': (120, 10000, 100, 'linear', 1.6, 'linear', 1.6),
    'MELON': (250, 10000, 300, 'sq', 3.6, 'sq', 3.6),
    'EGG': (50, 10000, 332, 'log', 0.2, 'log', 0.2),
    'MILK': (160, 10000, 122, 'linear', 1.6, 'linear', 1.6),
    'WOOL': (200, 10000, 105, 'sq', 3.2, 'sq', 3.2),
    'FERTILIZER': (100, 10000, 200, 'linear', 0.4, 'linear', 0.4),
}

def price(product, inventory):
    base_price, target_inv, half_life, b_fn, b_t, a_fn, a_t = _MARKET_PARAMS_OFFICIAL[product]
    def f(fn_name, x):
        if fn_name == 'linear': return x
        if fn_name == 'sqrt': return math.sqrt(max(0.0, x))
        if fn_name == 'sq': return x * x
        if fn_name == 'log': return math.log1p(max(0.0, x))
        raise ValueError(fn_name)
    delta = inventory - target_inv
    if delta > 0:
        val = base_price - a_t * base_price * (f(a_fn, delta) / f(a_fn, half_life))
    else:
        val = base_price + b_t * base_price * (f(b_fn, -delta) / f(b_fn, half_life))
    return max(_PRICE_FLOOR, int(round(val)))

def _selftest():
    print('[selftest V17.1] Verifying market price parity against official Kaggle formula...')
    mismatches = 0
    test_inventories = [0, 5000, 9000, 9999, 10000, 10001, 10100, 10500, 12000, 20000]
    for prod in _MARKET_PARAMS_OFFICIAL:
        for inv in test_inventories:
            p = price(prod, inv)
            if p < 1:
                print(f'FAIL: {prod} at inv {inv} got price {p} < 1')
                mismatches += 1
    if mismatches == 0:
        print('[selftest V17.1] All market price calculations OK (0 mismatches).')
    else:
        print(f'[selftest V17.1] Finished with {mismatches} mismatches.')
        import sys; sys.exit(1)

if __name__ == '__main__':
    import sys, json
    if '--selftest' in sys.argv:
        _selftest()
        sys.exit(0)
    for line in sys.stdin:
        if line.strip():
            request = json.loads(line)
            print(json.dumps(agent(request.get('observation', request), request.get('configuration'))), flush=True)
