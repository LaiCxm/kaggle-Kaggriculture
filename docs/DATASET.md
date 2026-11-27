# DATASET — 数据说明(本比赛无"数据",此为游戏机制文档)

> 本比赛无训练/测试数据。智能体只通过每 turn 的 observation 与环境交互。
> 以下机制全部摘自官方 `kaggle-environments` 源码(envs/kaggriculture/kaggriculture.py,
> 本地安装版本 **1.32.7**(2026-09-23 起与比赛天梯同源;1.32.6→1.32.7 变更见下方
> "8/15 hinge 平衡补丁"))。写 agent 前必须通读。

## 环境接口

- `env = make("kaggriculture", configuration={"episodeSteps": 720, "seed": N})`
- `env.run([agent, opponent])`;确定性给定 seed(商店解锁/杂草随机以 seed 为种子)。
- 内置对手: `"pass"`(PASS 到死)、`"random"`(随机)、`"starter"`(胡萝卜循环)。
- 观测(每 turn):
  - `step`(框架注入)、`day`(=step//24)、`hour`(=step%24)、`player`
  - `farms[2]`: money / tiles[y][x] / farmer / hands / unlocked_quadrants / hires_today
  - `private`: shed(产品+动物库存)/ seeds / inventories[0]=主农,1..=帮手
  - `market`: inventory(起始 10000)/ prices(动态)
  - `town`: unlocked_shops(可重复)
- 动作: `{"farmer": [op,...], "hands": [[op,...],...], "market": [[op,...],...]}`,
  非法动作静默 no-op;market 每 turn 最多 10 条,超了丢弃。
- 每 turn 处理顺序: 动作 → 市场(逐单位交错报价/成交) → 城镇消耗 → 衰退 →
  (day 末)每日刷新(植物/动物/杂草/库存回 shed/雇佣清零)。

## 作物/动物参数(源码常量,权威)

| 项目 | seed | 首收 | 峰值 | 类型 | 最大产量 | 备注 |
|---|---|---|---|---|---|---|
| WHEAT | 10 | day2 | day4 | 一次性 | 6(4 未施肥) | 收获即清地;可喂动物 |
| CARROT | 20 | day2 | day3 | 一次性 | 4(3) | |
| TOMATO | 50 | day8 | - | 持续 | 4 次 | 8-11 每天 1 次 |
| STRAWBERRY | 100 | day10 | - | 持续 | 4 次 | day10/12/14/16 |
| MELON | 80 | day10 | day12 | 一次性 | 6 | 施肥→day8 到顶 |
| GOOSE/EGG | 300 | day4 | 每 1 天 | 持续 | 持仓上限 4 | 需 coop |
| COW/MILK | 400 | day8 | 每 2 天 | 持续 | 持仓上限 6 | 需 pasture |
| SHEEP/WOOL | 500 | day6 | 每 3 天 | 持续 | 持仓上限 6 | 需 pasture |
| FERTILIZER | - | - | - | - | - | 动物每天产 1 个(可收) |

- 一次性作物浇水 bonus 窗口 = ceil(max_yield_day/2) 到 max_yield_day,
  浇水 +1 产量/天,施肥期(3 天)+2/天。
- 持续作物(番茄/草莓): 计划产量 1,当天浇水+施肥 → 2;产量上限 4 次后进入衰退。
- 浇水/喂食: 连续 2 天未浇水 → 杂草;未喂 → 动物逃跑。种植当天算第 1 天未浇。
- 动物: FEED 消耗 1 小麦/天;CARE 存 1 加成,下次产量日一起结算(需当天喂过);
  不喂则产量日只有基础 1。**动物每天产 1 化肥(无论喂没喂,不囤积)**。
- 植物过峰值后衰退: 每 2 turns -1,归零变杂草。

## 市场价格函数(核心!写 agent 必须内嵌)

```
price(inv) = base + sign·amp·f(|inv−I0|)   (I0=10000, 下限 $1, 四舍五入)
amp = target·base/f(T); T 为该品 24 天 5×5 田最优产能
```

| 产品 | base | T | 上方函数 | 上方target | P(I0+T) | P(I0+2T) |
|---|---|---|---|---|---|---|
| WHEAT | 25 | 400 | log | 0.20 | $20 | $19 |
| CARROT | 35 | 450 | sqrt | 0.70 | $10 | $1 |
| TOMATO | 60 | 200 | sqrt | 0.60 | $24 | $9 |
| STRAWBERRY | 120 | 100 | linear | 1.60 | $1 | $1 |
| MELON | 250 | 300 | sq | 3.60 | $1 | $1 |
| EGG | 50 | 332 | log | 0.20 | $40 | $39 |
| MILK | 160 | 122 | linear | 1.60 | $1 | $1 |
| WOOL | 200 | 105 | sq | 3.20 | $1 | $1 |

### ⚠️ 8/15 hinge 平衡补丁(引擎 1.32.6 → 1.32.7, 天梯现行口径)

`_shape` 新增 **hinge** 形状(`HINGE_GAIN = 8.0`),u = x/T:
```
hinge(u) = u + 8.0 · max(0, u−1)²    # 膝点前线性,过 T 后二次起飞; hinge(T)==1 保持 amp 语义
```
参数变更(仅下方/短缺侧,上方函数全部不变):
| 产品 | 旧(≤1.32.6) | 新(1.32.7) | 量化效果(inv=0 即缺口 I0) |
|---|---|---|---|
| CARROT | log / target 0.20 | **hinge / target 1.00** | $46 → **$126,920**(缺口 2T 时 $70→$385) |
| TOMATO | linear / 0.40 | **hinge / 0.40** | $1,260 → **$462,252**(缺口 2T ≈ $300/单位,即 shiiin9 的"番茄悬崖") |
| EGG | linear / 0.40 | **hinge / 0.40** | $652 → **$136,333** |
| 其余 6 品 | 不变 | 不变 | — |

实战含义:共享市场库存低于 I0 时,胡萝卜/番茄/鸡蛋单价会非线性暴涨——**CARROT2 换种测试、
番茄投产闸门、畜牧清仓估值必须用新口径**。我方 `dist/main_v28.py` / `main_r1.py` 的
`_R37_MARKET_PARAMS` 已是 1.32.7 口径(`tools/eval_agent.py --selftest` 逐点 OK);
此前 selftest FAILED 是工具误指向遗留模板 EXP000(已修复)。
**注意:1.32.6 与 1.32.7 的对局结果不可比**(V28 vs pass seed42:141,378 → 224,391);
自 2026-09-23 起,全部本地基准以 1.32.7 为准,EXP_SUMMARY 中旧数字的引擎口径以此标注。
| FERTILIZER | 100 | 200 | linear | 0.40 | $60 | $20 |

- **卖货使库存 +1(价格下降),卖 $1 时不再 +1(地板价可保持)。**
- BUY_PRODUCT(仅小麦/化肥)使库存 -1(价格上升),按成交后库存报价。
- 城镇消耗只减库存(不产生任何方收益),是价格支撑/免费钱引擎。

## 城镇需求(默认配置)

- 镇中心: 每 24 turns(1 天)消耗 8 种产品各 1。
- 商店: 每 3 天解锁 1 家(有放回,最多 8 家),每 4 turns 各消耗 1 次(单品店 2 倍):
  - BAKERY: EGG,WHEAT | PIZZA_SHOP: MILK,TOMATO,WHEAT | BRUNCH_SPOT: EGG,WHEAT,STRAWBERRY
  - YARN_STORE: WOOL(2x) | ICE_CREAM_SHOP: STRAWBERRY,MILK,WHEAT | PET_CAFE: CARROT(2x)
  - SMOOTHIE_SHOP: STRAWBERRY,MILK | FARMERS_MARKET: WHEAT,CARROT,TOMATO,STRAWBERRY
- 稳态日需求(全部解锁时): WHEAT≈31, STRAWBERRY≈25, MILK≈19, CARROT≈19,
  EGG≈13, WOOL≈13, TOMATO≈13, MELON≈1, FERTILIZER=0。

## 关键数字(规划用)

- 助手成本: 当天第 n 次雇佣 = fib(n)(1,1,2,3,5,8,13,21),每天清零重计;
  8 手/天 ≈ $54,30 天 ≈ $1620。
- 土地: 1000 / 2000 / 4000(NE/SW/SE)。
- 商店 4 turns 消耗一次 → 每实例每产品 6 单位/天。
- 卖出保底价建议(启发式): 溢价品(WHEAT 0.72×base 等)按 reserve 分数持有,
  末盘(day≥29)全部清仓。
- 对手产能可见(棋盘公开) → 估算对手 flood,避开其主打产品。
