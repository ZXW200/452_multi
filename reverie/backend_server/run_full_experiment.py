"""
完整博弈论实验
Full Game Theory Experiment

实验设计：
- 个体能力: DeepSeek / GPT / Claude / 固定策略
- 群体结构: 完全连接 / 小世界 / 无标度
- 博弈类型: 囚徒困境 / 雪堆博弈 / 猎鹿博弈
"""

import json
import os
from datetime import datetime
from typing import Dict, List
import sys

# 添加路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from game_theory.games import PRISONERS_DILEMMA, SNOWDRIFT, STAG_HUNT, Action
from game_theory.llm_strategy import LLMStrategy, CooperativeLLM, CompetitiveLLM, CautiousLLM
from game_theory.strategies import TitForTat, AlwaysCooperate, AlwaysDefect, Pavlov
from game_theory.network import FullyConnectedNetwork, SmallWorldNetwork, ScaleFreeNetwork
from game_theory.simulation import AgentState, GameSimulation

# ============================================================
# 实验配置
# ============================================================

EXPERIMENT_CONFIG = {
    "rounds": 20,  # 每次实验轮数
    "repeat": 1,  # 重复次数（用于统计）

    # 博弈类型
    "games": {
        "prisoners_dilemma": PRISONERS_DILEMMA,
        "snowdrift": SNOWDRIFT,
        "stag_hunt": STAG_HUNT,
    },

    # 网络类型
    "networks": {
        "fully_connected": FullyConnectedNetwork,
        "small_world": SmallWorldNetwork,
        "scale_free": ScaleFreeNetwork,
    },

    # Agent 配置
    "agents": {
        # LLM Agents
        "DeepSeek": {"type": "llm", "provider": "deepseek"},
        "GPT": {"type": "llm", "provider": "openai"},
        "Claude": {"type": "llm", "provider": "claude"},
        # 固定策略 (baseline)
        "TitForTat": {"type": "fixed", "strategy": TitForTat},
        "AlwaysCooperate": {"type": "fixed", "strategy": AlwaysCooperate},
        "AlwaysDefect": {"type": "fixed", "strategy": AlwaysDefect},
    }
}


# ============================================================
# 创建 Agents
# ============================================================

def create_agents(agent_names: List[str], game_config) -> Dict[str, AgentState]:
    """根据配置创建 agents"""
    agents = {}

    for name in agent_names:
        config = EXPERIMENT_CONFIG["agents"].get(name)
        if not config:
            print(f"Warning: Unknown agent {name}, using TitForTat")
            config = {"type": "fixed", "strategy": TitForTat}

        if config["type"] == "llm":
            strategy = LLMStrategy(
                agent_name=name,
                game_config=game_config,
                provider=config["provider"]
            )
        else:
            strategy = config["strategy"]()

        agents[name] = AgentState(name=name, strategy=strategy)

    return agents


# ============================================================
# 运行单次实验
# ============================================================

def run_single_experiment(
        game_name: str,
        network_name: str,
        agent_names: List[str],
        rounds: int = 20,
        verbose: bool = True
) -> Dict:
    """运行单次实验"""

    game_config = EXPERIMENT_CONFIG["games"][game_name]
    network_class = EXPERIMENT_CONFIG["networks"][network_name]

    # 创建 agents
    agents = create_agents(agent_names, game_config)

    # 创建网络
    if network_name == "small_world":
        network = network_class(list(agents.keys()), k=4, p=0.3)
    elif network_name == "scale_free":
        network = network_class(list(agents.keys()), m=2)
    else:
        network = network_class(list(agents.keys()))

    # 运行仿真
    sim = GameSimulation(
        agents=agents,
        game_config=game_config,
        network=network,
        rounds=rounds,
        verbose=verbose
    )

    results = sim.run()

    # 添加实验元信息
    results["experiment_info"] = {
        "game": game_name,
        "network": network_name,
        "agents": agent_names,
        "rounds": rounds,
        "timestamp": datetime.now().isoformat(),
    }

    # 提取 LLM 推理日志
    results["llm_reasoning"] = {}
    for name, agent in agents.items():
        if hasattr(agent.strategy, 'decision_log'):
            results["llm_reasoning"][name] = agent.strategy.decision_log

    return results


# ============================================================
# 批量实验
# ============================================================

def run_full_experiment(
        games: List[str] = None,
        networks: List[str] = None,
        agent_names: List[str] = None,
        rounds: int = 20,
        output_dir: str = "experiments/results"
) -> List[Dict]:
    """运行完整实验矩阵"""

    games = games or ["prisoners_dilemma", "snowdrift", "stag_hunt"]
    networks = networks or ["fully_connected", "small_world", "scale_free"]
    agent_names = agent_names or ["DeepSeek", "GPT", "Claude", "TitForTat"]

    os.makedirs(output_dir, exist_ok=True)

    all_results = []
    total_experiments = len(games) * len(networks)
    current = 0

    print("=" * 60)
    print("开始完整实验 / Starting Full Experiment")
    print("=" * 60)
    print(f"博弈类型: {games}")
    print(f"网络结构: {networks}")
    print(f"参与者: {agent_names}")
    print(f"每组轮数: {rounds}")
    print(f"总实验数: {total_experiments}")
    print("=" * 60 + "\n")

    for game_name in games:
        for network_name in networks:
            current += 1
            print(f"\n[{current}/{total_experiments}] {game_name} + {network_name}")
            print("-" * 40)

            results = run_single_experiment(
                game_name=game_name,
                network_name=network_name,
                agent_names=agent_names,
                rounds=rounds,
                verbose=True
            )

            all_results.append(results)

    # 保存所有结果
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = f"{output_dir}/full_experiment_{timestamp}.json"

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(all_results, f, indent=2, ensure_ascii=False, default=str)

    print(f"\n{'=' * 60}")
    print(f"实验完成！结果保存到: {output_file}")
    print(f"{'=' * 60}")

    return all_results


# ============================================================
# 可视化
# ============================================================

def visualize_results(results: List[Dict], output_dir: str = "experiments/results"):
    """可视化实验结果"""

    try:
        import matplotlib.pyplot as plt
        import matplotlib
        matplotlib.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
        matplotlib.rcParams['axes.unicode_minus'] = False
    except ImportError:
        print("需要安装 matplotlib: pip install matplotlib")
        return

    os.makedirs(output_dir, exist_ok=True)

    # 1. 各实验最终得分对比
    fig, axes = plt.subplots(3, 3, figsize=(15, 12))
    fig.suptitle('Game Theory Experiment Results\n(Final Payoffs by Game × Network)', fontsize=14)

    games = ["prisoners_dilemma", "snowdrift", "stag_hunt"]
    networks = ["fully_connected", "small_world", "scale_free"]
    game_titles = ["Prisoner's Dilemma", "Snowdrift", "Stag Hunt"]
    network_titles = ["Fully Connected", "Small World", "Scale Free"]

    for i, game in enumerate(games):
        for j, network in enumerate(networks):
            ax = axes[i, j]

            # 找到对应的结果
            matching = [r for r in results
                        if r["experiment_info"]["game"] == game
                        and r["experiment_info"]["network"] == network]

            if matching:
                result = matching[0]
                payoffs = result["final_payoffs"]
                names = list(payoffs.keys())
                values = list(payoffs.values())

                colors = ['#2ecc71' if 'DeepSeek' in n else
                          '#3498db' if 'GPT' in n else
                          '#9b59b6' if 'Claude' in n else
                          '#e74c3c' for n in names]

                bars = ax.bar(names, values, color=colors)
                ax.set_ylabel('Payoff')
                ax.tick_params(axis='x', rotation=45)

                # 在柱子上显示数值
                for bar, val in zip(bars, values):
                    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1,
                            f'{val:.0f}', ha='center', va='bottom', fontsize=8)

            if i == 0:
                ax.set_title(network_titles[j])
            if j == 0:
                ax.set_ylabel(f'{game_titles[i]}\nPayoff')

    plt.tight_layout()
    plt.savefig(f'{output_dir}/payoff_comparison.png', dpi=150, bbox_inches='tight')
    print(f"✅ 保存: {output_dir}/payoff_comparison.png")
    plt.close()

    # 2. 合作率对比
    fig, axes = plt.subplots(3, 3, figsize=(15, 12))
    fig.suptitle('Cooperation Rates by Game × Network', fontsize=14)

    for i, game in enumerate(games):
        for j, network in enumerate(networks):
            ax = axes[i, j]

            matching = [r for r in results
                        if r["experiment_info"]["game"] == game
                        and r["experiment_info"]["network"] == network]

            if matching:
                result = matching[0]
                coop_rates = result["cooperation_rates"]
                names = list(coop_rates.keys())
                values = [v * 100 for v in coop_rates.values()]

                colors = ['#2ecc71' if 'DeepSeek' in n else
                          '#3498db' if 'GPT' in n else
                          '#9b59b6' if 'Claude' in n else
                          '#e74c3c' for n in names]

                bars = ax.bar(names, values, color=colors)
                ax.set_ylabel('Coop Rate (%)')
                ax.set_ylim(0, 105)
                ax.tick_params(axis='x', rotation=45)

                for bar, val in zip(bars, values):
                    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1,
                            f'{val:.0f}%', ha='center', va='bottom', fontsize=8)

            if i == 0:
                ax.set_title(network_titles[j])
            if j == 0:
                ax.set_ylabel(f'{game_titles[i]}\nCoop Rate (%)')

    plt.tight_layout()
    plt.savefig(f'{output_dir}/cooperation_comparison.png', dpi=150, bbox_inches='tight')
    print(f"✅ 保存: {output_dir}/cooperation_comparison.png")
    plt.close()

    # 3. 合作率演化图（每种博弈一张）
    for game in games:
        fig, axes = plt.subplots(1, 3, figsize=(15, 4))
        fig.suptitle(f'Cooperation Evolution - {game.replace("_", " ").title()}', fontsize=14)

        for j, network in enumerate(networks):
            ax = axes[j]

            matching = [r for r in results
                        if r["experiment_info"]["game"] == game
                        and r["experiment_info"]["network"] == network]

            if matching:
                result = matching[0]
                evolution = result["cooperation_evolution"]
                rounds = list(range(1, len(evolution) + 1))

                ax.plot(rounds, [v * 100 for v in evolution], 'b-', linewidth=2)
                ax.fill_between(rounds, [v * 100 for v in evolution], alpha=0.3)
                ax.set_xlabel('Round')
                ax.set_ylabel('Cooperation Rate (%)')
                ax.set_title(network_titles[j])
                ax.set_ylim(0, 100)
                ax.grid(True, alpha=0.3)

        plt.tight_layout()
        plt.savefig(f'{output_dir}/evolution_{game}.png', dpi=150, bbox_inches='tight')
        print(f"✅ 保存: {output_dir}/evolution_{game}.png")
        plt.close()

    # 4. LLM 对比汇总图
    fig, ax = plt.subplots(figsize=(10, 6))

    llm_names = ["DeepSeek", "GPT", "Claude"]
    avg_payoffs = {name: [] for name in llm_names}
    avg_coop = {name: [] for name in llm_names}

    for result in results:
        for name in llm_names:
            if name in result["final_payoffs"]:
                avg_payoffs[name].append(result["final_payoffs"][name])
                avg_coop[name].append(result["cooperation_rates"][name])

    x = range(len(llm_names))
    payoff_avgs = [sum(avg_payoffs[n]) / len(avg_payoffs[n]) if avg_payoffs[n] else 0 for n in llm_names]
    coop_avgs = [sum(avg_coop[n]) / len(avg_coop[n]) * 100 if avg_coop[n] else 0 for n in llm_names]

    width = 0.35
    bars1 = ax.bar([i - width / 2 for i in x], payoff_avgs, width, label='Avg Payoff', color='steelblue')

    ax2 = ax.twinx()
    bars2 = ax2.bar([i + width / 2 for i in x], coop_avgs, width, label='Avg Coop %', color='coral')

    ax.set_ylabel('Average Payoff')
    ax2.set_ylabel('Cooperation Rate (%)')
    ax.set_xticks(x)
    ax.set_xticklabels(llm_names)
    ax.set_title('LLM Comparison: Average Performance Across All Experiments')

    ax.legend(loc='upper left')
    ax2.legend(loc='upper right')

    plt.tight_layout()
    plt.savefig(f'{output_dir}/llm_summary.png', dpi=150, bbox_inches='tight')
    print(f"✅ 保存: {output_dir}/llm_summary.png")
    plt.close()

    print(f"\n📊 所有可视化完成！")


# ============================================================
# 生成实验报告
# ============================================================

def generate_report(results: List[Dict], output_dir: str = "experiments/results"):
    """生成 Markdown 实验报告"""

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")

    report = f"""# 博弈论多智能体实验报告
# Game Theory Multi-Agent Experiment Report

生成时间: {timestamp}

## 1. 实验设计

### 1.1 研究问题
多智能体博弈中个体能力与群体结构的作用：基于三类博弈的系统性分析

### 1.2 实验变量

| 维度 | 变量 |
|------|------|
| 个体能力 | DeepSeek / GPT / Claude / TitForTat |
| 群体结构 | 完全连接 / 小世界 / 无标度网络 |
| 博弈类型 | 囚徒困境 / 雪堆博弈 / 猎鹿博弈 |

### 1.3 实验配置
- 每组轮数: {results[0]['experiment_info']['rounds']}
- 总实验数: {len(results)}

---

## 2. 实验结果

"""

    # 按博弈类型整理结果
    games = ["prisoners_dilemma", "snowdrift", "stag_hunt"]
    game_names = {"prisoners_dilemma": "囚徒困境", "snowdrift": "雪堆博弈", "stag_hunt": "猎鹿博弈"}

    for game in games:
        report += f"### 2.{games.index(game) + 1} {game_names[game]}\n\n"

        game_results = [r for r in results if r["experiment_info"]["game"] == game]

        for result in game_results:
            network = result["experiment_info"]["network"]
            report += f"#### 网络: {network}\n\n"

            report += "| Agent | 得分 | 合作率 |\n"
            report += "|-------|------|--------|\n"

            payoffs = result["final_payoffs"]
            coop_rates = result["cooperation_rates"]

            sorted_agents = sorted(payoffs.keys(), key=lambda x: payoffs[x], reverse=True)

            for agent in sorted_agents:
                report += f"| {agent} | {payoffs[agent]:.1f} | {coop_rates[agent] * 100:.1f}% |\n"

            report += "\n"

    report += """---

## 3. 主要发现

### 3.1 LLM 行为特征

(根据实验结果填写)

### 3.2 网络结构影响

(根据实验结果填写)

### 3.3 博弈类型影响

(根据实验结果填写)

---

## 4. 可视化

见以下图表:
- `payoff_comparison.png` - 得分对比
- `cooperation_comparison.png` - 合作率对比
- `evolution_*.png` - 合作演化
- `llm_summary.png` - LLM 汇总对比

"""

    output_file = f"{output_dir}/experiment_report.md"
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(report)

    print(f"✅ 报告保存: {output_file}")


# ============================================================
# 主程序
# ============================================================

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="博弈论实验")
    parser.add_argument("--quick", action="store_true", help="快速测试（仅囚徒困境+完全连接）")
    parser.add_argument("--rounds", type=int, default=20, help="轮数")
    parser.add_argument("--no-vis", action="store_true", help="不生成可视化")
    args = parser.parse_args()

    if args.quick:
        # 快速测试
        results = [run_single_experiment(
            game_name="prisoners_dilemma",
            network_name="fully_connected",
            agent_names=["DeepSeek", "GPT", "Claude", "TitForTat"],
            rounds=args.rounds,
            verbose=True
        )]
    else:
        # 完整实验
        results = run_full_experiment(
            games=["prisoners_dilemma", "snowdrift", "stag_hunt"],
            networks=["fully_connected", "small_world", "scale_free"],
            agent_names=["DeepSeek", "GPT", "Claude", "TitForTat"],
            rounds=args.rounds,
        )

    # 可视化
    if not args.no_vis:
        try:
            visualize_results(results)
        except Exception as e:
            print(f"可视化失败: {e}")

    # 生成报告
    generate_report(results)

    print("\n🎉 实验全部完成!")
