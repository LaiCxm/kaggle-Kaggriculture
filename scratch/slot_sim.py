"""slot_sim.py — 引擎 _process_market 的忠实 Python 复刻(只跟踪资金流/库存/雇佣计数)。

依据 kaggle-environments 1.32.7 envs/kaggriculture/kaggriculture.py 逐行对照:
- 双方 market list 各截断 max(1, maxMarketOrdersPerTurn=10) 单
- 槽位 lockstep:第 i 槽双方订单对齐处理;HIRE/BUY_LAND 原子(player 0 先),在逐单位循环之前
- 逐单位循环:双方按当前库存同报价;player 0 先 commit(player 1 看到的是 commit 后库存——
  注意:报价发生在同一 pre-commit 库存上,commit 顺序只影响价格? 不——报价在 commit 前
  一次性完成,双方拿到同一报价;commit 只更新库存/资金)
- SELL: 库存价;price>1 才推高共享库存;shed 无货→弃单
- BUY_PRODUCT(WHEAT/FERTILIZER): 按 inv-1 报价(往返净零);钱不够→弃单;shed 上限 100
- BUY_SEED/BUY_ANIMAL: 固定价;钱不够→弃单
- HIRE: fib(hires_today)·mult;钱不够→静默跳过;BUY_LAND: LAND_PRICES[已解锁额外象限数]
- 弃单 = 该订单剩余全部作废(order_states=None)
"""
import math

CROPS = {"WHEAT": 10, "CARROT": 20, "TOMATO": 50, "STRAWBERRY": 100, "MELON": 80}
ANIMALS = {"COW": 400, "SHEEP": 500, "GOOSE": 300}   # 引擎 1.32.7 实值(COW 400/SHEEP 500)
PRODUCTS = ["WHEAT", "CARROT", "TOMATO", "STRAWBERRY", "MELON", "EGG", "MILK", "WOOL", "FERTILIZER"]
LAND_PRICES = [1000, 2000, 4000]
FARM_HAND_COST_MULT = 1
MAX_ORDERS = 10
SHED_CAP = 100


def market_price(item, inventory, params):
    """引擎 market_price 复刻(params 为该品的参数 dict)。"""
    p = params[item]
    base, I0, T = p["base"], p["I0"], p["T"]
    x = lambda v: max(0.0, v)
    def shape(func, v, TT=None):
        v = x(v)
        if func == "linear": return v
        if func == "sq":     return v * v
        if func == "sqrt":   return math.sqrt(v)
        if func == "log":    return math.log(1.0 + v)
        if func == "log10":  return math.log10(1.0 + v)
        if func == "hinge":
            if not TT or TT <= 0:
                return v
            u = v / TT
            return u + 8.0 * max(0.0, u - 1.0) ** 2
        return v
    if inventory < I0:
        f = p["below_func"]
        amp = p["below_target"] * base / shape(f, T, T)
        price = base + amp * shape(f, I0 - inventory, T)
    else:
        f = p["above_func"]
        amp = p["above_target"] * base / shape(f, T, T)
        price = base - amp * shape(f, inventory - I0, T)
    return max(1, int(round(price)))


def _fib_cost(n, mult=FARM_HAND_COST_MULT):
    a, b = 1, 1
    for _ in range(max(0, n)):
        a, b = b, a + b
    return mult * a


def _parse(order):
    if not isinstance(order, (list, tuple)) or len(order) == 0:
        return None
    op = order[0]
    if op in ("HIRE", "BUY_LAND"):
        return {"type": op}
    if op in ("BUY_SEED", "BUY_PRODUCT", "BUY_ANIMAL", "SELL"):
        if len(order) < 3:
            return None
        try:
            n = int(order[2])
        except (TypeError, ValueError):
            return None
        if n <= 0:
            return None
        return {"type": op, "item": order[1], "remaining": n}
    return None


def simulate_turn(orders0, orders1, inv, params, money, hires_today, n_extra_land, shed,
                  ledger=None):
    """复刻一回合 _process_market 的资金/库存效果。

    orders0/orders1: 双方 market list;inv: 开局共享库存 dict;params: 品名→参数
    money: [m0, m1];hires_today: [h0, h1];n_extra_land: [n0, n1](已解锁额外象限数)
    shed: [shed0, shed1] 引用(dict, 会被就地修改以跟踪 SELL/BUY 的库存进出)
    ledger: 传入 list 则记录 (player, slot, op, item, committed_units, unit_price_or_cost)
    返回 (money, inv, hires_today, drops)
    """
    queues = [list(o)[:MAX_ORDERS] if isinstance(o, list) else [] for o in (orders0, orders1)]
    max_len = max((len(q) for q in queues), default=0)
    drops = []

    def _rec(p, i, st, note=None):
        if ledger is not None and st is not None and not st.get("_rec"):
            st["_rec"] = True
            ledger.append((p, i, st.get("type"), st.get("item", ""),
                           st.get("_committed", 0), st.get("_price")))

    for i in range(max_len):
        ostates = []
        for p in range(2):
            st = _parse(queues[p][i]) if i < len(queues[p]) else None
            if st is not None and st.get("type") in ("BUY_SEED", "BUY_PRODUCT", "BUY_ANIMAL", "SELL"):
                st["_committed"] = 0
                st["_price"] = None
            ostates.append(st)

        # 原子订单: HIRE / BUY_LAND (player 0 先)
        for p in range(2):
            st = ostates[p]
            if st is None:
                continue
            if st["type"] == "HIRE":
                cost = _fib_cost(hires_today[p])
                if money[p] >= cost:
                    money[p] -= cost
                    hires_today[p] += 1
                    if ledger is not None:
                        ledger.append((p, i, "HIRE", "", 1, cost))
                else:
                    if ledger is not None:
                        ledger.append((p, i, "HIRE", "", 0, cost))
                ostates[p] = None
            elif st["type"] == "BUY_LAND":
                if n_extra_land[p] < len(LAND_PRICES):
                    cost = LAND_PRICES[n_extra_land[p]]
                    if money[p] >= cost:
                        money[p] -= cost
                        n_extra_land[p] += 1
                        if ledger is not None:
                            ledger.append((p, i, "BUY_LAND", "", 1, cost))
                ostates[p] = None

        # 逐单位 lockstep
        while True:
            quoted = [None, None]
            for p in range(2):
                st = ostates[p]
                if st is None or st["remaining"] <= 0:
                    continue
                op, item = st["type"], st["item"]
                if op == "SELL" and item in PRODUCTS:
                    quoted[p] = ("SELL", item, market_price(item, inv[item], params), st)
                elif op == "BUY_PRODUCT" and item in ("WHEAT", "FERTILIZER"):
                    quoted[p] = ("BUY_PRODUCT", item,
                                 market_price(item, inv[item] - 1, params), st)
                elif op == "BUY_SEED" and item in CROPS:
                    quoted[p] = ("BUY_SEED", item, CROPS[item], st)
                elif op == "BUY_ANIMAL" and item in ANIMALS:
                    quoted[p] = ("BUY_ANIMAL", item, ANIMALS[item], st)
                else:
                    ostates[p] = None
            if all(q is None for q in quoted):
                break
            committed = False
            for p in range(2):
                if quoted[p] is None:
                    continue
                op, item, price, st = quoted[p]
                ok = False
                if op == "SELL":
                    if shed[p].get(item, 0) > 0:
                        shed[p][item] -= 1
                        money[p] += price
                        if price > 1:
                            inv[item] += 1
                        ok = True
                elif op == "BUY_PRODUCT":
                    if money[p] >= price and sum(shed[p].values()) < SHED_CAP:
                        money[p] -= price
                        shed[p][item] = shed[p].get(item, 0) + 1
                        inv[item] -= 1
                        ok = True
                elif op == "BUY_SEED":
                    if money[p] >= price:
                        money[p] -= price
                        ok = True   # seeds 计数由调用方按需跟踪(这里只管钱)
                        st["_bought"] = st.get("_bought", 0) + 1
                elif op == "BUY_ANIMAL":
                    if money[p] >= price and sum(shed[p].values()) < SHED_CAP:
                        money[p] -= price
                        shed[p][item] = shed[p].get(item, 0) + 1
                        ok = True
                if ok:
                    st["_committed"] = st.get("_committed", 0) + 1
                    st["_total"] = st.get("_total", 0.0) + price
                    st["remaining"] -= 1
                    committed = True
                else:
                    if st["remaining"] > 0:
                        drops.append((p, i, op, item, st["remaining"]))
                    ostates[p] = None
            if not committed:
                break
        # 市场单账本: 每单一条, 末位 = 该单总成交额(非单价)
        for p in range(2):
            st = ostates[p]
            if ledger is not None and st is not None and not st.get("_rec"):
                ledger.append((p, i, st.get("type"), st.get("item", ""),
                               st.get("_committed", 0), round(st.get("_total", 0.0), 2)))
                st["_rec"] = True
    return money, inv, hires_today, drops
