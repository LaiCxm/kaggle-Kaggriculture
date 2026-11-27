# Kaggriculture

这是 Kaggle [Kaggriculture](https://www.kaggle.com/competitions/kaggriculture) 竞赛的 Python 智能体项目。两名智能体在 720 回合内经营各自的农场，种植作物、饲养牲畜，并在共享市场交易。终局现金余额较高的一方获胜。

主线智能体 V28 以预编译动作序列为基础，根据对局观察调整交易、现金储备和终局清算。R1 是探索前缀等价路线切换的实验分支。

## 项目结构

| 路径 | 内容 |
| --- | --- |
| [`dist/`](dist/) | 可独立运行的智能体版本，包括 [V28](dist/main_v28.py) 和 [R1](dist/main_r1.py) |
| [`EXP/`](EXP/) | 实验快照、参数配置和[实验记录](EXP/EXP_SUMMARY.md) |
| [`opponents/`](opponents/) | 用于本地对抗评测的对手卡组 |
| [`tools/`](tools/) | 本地评测、回放分析和天梯数据工具 |
| [`scratch/`](scratch/) | 补充基准评测与市场时序模拟脚本 |
| [`docs/`](docs/) | [游戏机制](docs/DATASET.md)和策略分析 |

## 本地评测

使用 Kaggle Environments 1.32.7 可以运行内置对手冒烟测试和对手池基准评测。

```sh
python -m pip install kaggle-environments==1.32.7
python tools/eval_agent.py --agent dist/main_v28.py --quick
python tools/league_benchmark.py --agent dist/main_v28.py
```

本项目的许可证见 [Apache License 2.0](LICENSE.txt)。
