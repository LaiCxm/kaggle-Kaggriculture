# O-Series Opponent Pool (对手卡组库)

本目录归档所有专门用于作为“陪练对手卡牌”的独立智能体。
命名统一采用 `O{N}_<类型说明>.py` 规范，与我方持续迭代演进的主线版本（`V系列`）严格解耦。

---

## 对手卡组清单 (Opponent Deck Registry)

| 卡牌编号 | 文件名 | 阵营与流派 | 核心战术特征 | 评测作用 |
|---|---|---|---|---|
| **O1** | [`O1_ladder_adversary_wheat_dump.py`](O1_ladder_adversary_wheat_dump.py) | **天梯恶意反制**<br>(Lonnie/Markastra复刻) | Step 1 恶意砸盘抛售<br>`[Buy 5, Buy 10, Sell 60]` | 检验我方开局抗恶意砸盘与防流动性被抽干能力 |
| **O2** | [`O2_ladder_adversary_wheat_clamp.py`](O2_ladder_adversary_wheat_clamp.py) | **天梯恶意反制**<br>(nilochan -61k榜一复刻) | Step 1 恶意抬价夹击<br>`[Buy 13, Buy 10, Sell 30]` | 检验我方抗高频价格挤压与反套利能力 |
| **O3** | [`O3_community_tetsutani_adaptive.py`](O3_community_tetsutani_adaptive.py) | **开源社区第一名**<br>(Tetsutani 自适应农耕) | 6-Day 宏观预算 + 自适应杂草修复<br>(携带早期脆弱开局) | 检验我方对社区顶尖高分生态的降维压制与反向碾压 |
| **O4** | [`O4_community_thomas_macro_router.py`](O4_community_thomas_macro_router.py) | **开源社区标杆**<br>(Thomas Tschinkel 74.5%) | 确定性状态路由流<br>(Day 3/6 商店自适应切换) | 检验我方对稳健状态路由器的超额净胜差 |
| **O5** | [`O5_community_boatlee_rc5.py`](O5_community_boatlee_rc5.py) | **开源社区顶级**<br>(Boatlee V16-RC5 8C/4S) | 8牛 + 4羊大规模重度畜牧流<br>(依赖牛奶/羊毛高溢价) | 检验我方应对重度畜牧挤占市场库存时的抗踩踏力 |
| **O6** | [`O6_community_prvsiyan_frontier.py`](O6_community_prvsiyan_frontier.py) | **开源社区前沿**<br>(Prvsiyan 先锋方案) | 极速买地与早熟作物梯队<br>(追求极短周期资金回流) | 检验我方应对早期激进拓荒压制时的容错率 |
| **O7** | [`O7_archetype_v20_yhay_shoppair.py`](O7_archetype_v20_yhay_shoppair.py) | **自研强化原型**<br>(YHay 13-Plan V20.1) | 跨回合 1~2 步多步提前锁价挂单<br>+ 精准债务追踪账本 | 检验我方应对高频提前套现对手时的对抗压制力 |
| **O8** | [`O8_archetype_v19_municef_multianimal.py`](O8_archetype_v19_municef_multianimal.py) | **自研强化原型**<br>(Municef Multi-Animal V19.1) | 鹅/蛋 + 牛/奶 + 羊/毛 三元矩阵<br>+ 无损空闲工人末端卸货 | 检验我方在多品类价格扰动下的宏观稳定性 |
| **O9** | [`O9_archetype_v17_mosaic_yarn.py`](O9_archetype_v17_mosaic_yarn.py) | **自研特化原型**<br>(Milan Leonard V17) | Tape-Mosaic 谱系融合<br>+ 11 羊 Yarn Store 极端专精 | 检验我方应对单一高价值商品极端垄断对手的抗性 |
| **O10** | [`O10_historical_v14_standard.py`](O10_historical_v14_standard.py) | **经典历史基准**<br>(EXP014 / V14.2 标准版) | Step 1 不挂任何订单 (market=[])<br>扎实推进农耕节拍 | 检验我方纯经济盘全速滚雪球与屠杀级分差能力 |
| **O11** | [`O11_historical_v16_baseline.py`](O11_historical_v16_baseline.py) | **前代冠军基线**<br>(EXP016 / V16 原版) | 完整工业流底盘<br>(携带早期脆弱开局漏洞) | 核心对比标杆：检验新代版本是否稳定将其打出 Top10 惨败 |
| **O12** | [`O12_ladder_adversary_wheat_pump50.py`](O12_ladder_adversary_wheat_pump50.py) | **天梯恶意洗盘反制**<br>(Akira/Matthew/rererenore) | Step 1 执行 `[Buy 50, Sell 50]`<br>大额洗盘抽干开局流动性 | 检验主版本抗大额开局洗盘、防止 Day 0 资金击穿与 Day 1 雇工中断的核心防线 |
| **O12b** | [`O12b_ladder_adversary_extreme_pump80.py`](O12b_ladder_adversary_extreme_pump80.py) | **极端开局抽水特化**<br>(80单位深度洗盘) | Step 1 执行 `[Buy 80, Sell 80]`<br>极限资金池穿透 | 压力测试通用风控对更深幅度开局抽水的自适应弹性，防止硬编码常数过拟合 |
| **O13** | [`O13_ladder_adversary_midgame_dump.py`](O13_ladder_adversary_midgame_dump.py) | **中期流动性与饲料狙击**<br>(Day 6/8 抢跑买空) | Day 6/8 买空草料<br>+ 关键出货节点供给冲击 | 检验主版本在中期突发草料物价暴涨时的动态风控、饲料储备维生与黄昏自愈能力 |
| **O14** | [`O14_ladder_adversary_extreme_28sheep_yarn.py`](O14_ladder_adversary_extreme_28sheep_yarn.py) | **天梯极端 28 羊毛线垄断流**<br>(Artem The Farmer 复刻) | 早期西瓜资本积累<br>+ 极速爆铺 28 羊狂暴套现 ($14.4万) | 检验主版本应对极端单一高净值商品垄断与多重毛线店被独占时的超车防御力 |
| **O15** | [`O15_ladder_adversary_late_livestock_expansion.py`](O15_ladder_adversary_late_livestock_expansion.py) | **天梯中后期大规模畜牧追投流**<br>(Azat Akhtyamov 复刻) | 稳健均衡开局<br>+ Day 14~22 大幅追加 10 牛与 26 羊 ($14.3万) | 检验主版本中后期产能瓶颈、防反超能力，以及面对 36 头重度牛羊集群时的对抗统治力 |


---


## 对手卡组动态淘汰与归档机制 (Retirement Rule)

1. 若某张对手卡牌在连续 **3 次大/小版本迭代中被我方轻松大比分碾压**且表现稳定，则将其移入 `opponents/archive/` 归档；
2. 归档卡牌代码永久保留留底，但日常轮盘对决不再自动运行，以精简算力并专注于核心威胁；
3. 新增复刻卡牌必须**完全对齐原失败对局的经济曲线**方可列入活跃卡组。

## 快速评测命令示例

使用标准评测脚本对任意主线版本进行对决：

```bash
# 评测 V21 vs O1 (天梯恶意砸盘对手)
python -c "from tools.eval_agent import load_agent, play; print(play(load_agent('dist/main_v21.py'), load_agent('opponents/O1_ladder_adversary_wheat_dump.py'), seed=42))"

# 评测 V21 vs O3 (社区第一名 Tetsutani)
python -c "from tools.eval_agent import load_agent, play; print(play(load_agent('dist/main_v21.py'), load_agent('opponents/O3_community_tetsutani_adaptive.py'), seed=42))"
```
