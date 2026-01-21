#!/usr/bin/env python3
"""
博弈论仿真主程序
Game Theory Simulation Main Program

Usage:
    python run_simulation.py                    # 运行默认实验
    python run_simulation.py --help             # 显示帮助
    python run_simulation.py --interactive      # 交互模式
"""

import argparse
import sys
import os

# 添加路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from game_theory import (
    GAME_REGISTRY,
    STRATEGY_REGISTRY,
    NETWORK_REGISTRY,
    create_simulation,
    run_quick_experiment,
)


def print_banner():
    """打印Banner"""
    banner = """
    ╔══════════════════════════════════════════════════════════╗
    ║     🎮 Game Theory Multi-Agent Simulation System 🎮      ║
    ║         博弈论多智能体仿真系统                                ║
    ╚══════════════════════════════════════════════════════════╝
    """
    print(banner)


def print_options():
    """打印可用选项"""
    print("\n📋 Available Games (博弈类型):")
    for name, game in GAME_REGISTRY.items():
        print(f"   - {name:20s}: {game.description_cn}")
    
    print("\n📋 Available Strategies (策略):")
    for name, strategy_cls in STRATEGY_REGISTRY.items():
        s = strategy_cls() if name not in ['llm'] else None
        desc = s.description_cn if s else "基于LLM的动态策略"
        print(f"   - {name:25s}: {desc}")
    
    print("\n📋 Available Networks (网络拓扑):")
    for name in NETWORK_REGISTRY.keys():
        print(f"   - {name}")


def run_preset_experiment(preset: str):
    """运行预设实验"""
    presets = {
        "classic": {
            "desc": "经典策略对抗 (5种经典策略)",
            "strategies": ["tit_for_tat", "always_cooperate", "always_defect", "random", "pavlov"],
            "game": "prisoners_dilemma",
            "network": "fully_connected",
            "rounds": 100,
        },
        "cooperative": {
            "desc": "合作倾向测试",
            "strategies": ["tit_for_tat", "tit_for_two_tats", "always_cooperate", "pavlov", "gradual"],
            "game": "prisoners_dilemma",
            "network": "small_world",
            "rounds": 100,
        },
        "competitive": {
            "desc": "竞争环境测试",
            "strategies": ["always_defect", "suspicious_tit_for_tat", "grim_trigger", "random", "tit_for_tat"],
            "game": "prisoners_dilemma",
            "network": "scale_free",
            "rounds": 100,
        },
        "snowdrift": {
            "desc": "雪堆博弈实验",
            "strategies": ["tit_for_tat", "always_cooperate", "always_defect", "pavlov", "random"],
            "game": "snowdrift",
            "network": "fully_connected",
            "rounds": 100,
        },
    }
    
    if preset not in presets:
        print(f"❌ Unknown preset: {preset}")
        print(f"   Available presets: {list(presets.keys())}")
        return None
    
    config = presets[preset]
    print(f"\n🚀 Running preset: {preset}")
    print(f"   {config['desc']}")
    
    results = run_quick_experiment(
        strategies=config["strategies"],
        game_type=config["game"],
        network_type=config["network"],
        rounds=config["rounds"],
        verbose=True,
    )
    
    return results


def interactive_mode():
    """交互模式"""
    print_banner()
    print_options()
    
    while True:
        print("\n" + "="*60)
        print("Commands:")
        print("  1. Run preset experiment (运行预设实验)")
        print("  2. Custom experiment (自定义实验)")
        print("  3. Show options (显示选项)")
        print("  4. Exit (退出)")
        print("="*60)
        
        choice = input("\nEnter choice (1-4): ").strip()
        
        if choice == "1":
            print("\nAvailable presets: classic, cooperative, competitive, snowdrift")
            preset = input("Enter preset name: ").strip()
            results = run_preset_experiment(preset)
            
            if results:
                save = input("\nSave results? (y/n): ").strip().lower()
                if save == 'y':
                    sim = create_simulation()  # 临时创建来保存
                    # TODO: 实现保存逻辑
                    print("Results would be saved here...")
        
        elif choice == "2":
            print("\n--- Custom Experiment Setup ---")
            
            # 选择博弈类型
            print(f"Available games: {list(GAME_REGISTRY.keys())}")
            game_type = input("Game type [prisoners_dilemma]: ").strip() or "prisoners_dilemma"
            
            # 选择网络类型
            print(f"Available networks: {list(NETWORK_REGISTRY.keys())}")
            network_type = input("Network type [fully_connected]: ").strip() or "fully_connected"
            
            # 选择Agent数量和策略
            num_agents = int(input("Number of agents [5]: ").strip() or "5")
            
            print(f"Available strategies: {list(STRATEGY_REGISTRY.keys())}")
            strategies = []
            for i in range(num_agents):
                s = input(f"  Agent_{i} strategy [tit_for_tat]: ").strip() or "tit_for_tat"
                strategies.append(s)
            
            # 轮数
            rounds = int(input("Number of rounds [100]: ").strip() or "100")
            
            # 运行
            results = run_quick_experiment(
                strategies=strategies,
                game_type=game_type,
                network_type=network_type,
                rounds=rounds,
                verbose=True,
            )
        
        elif choice == "3":
            print_options()
        
        elif choice == "4":
            print("\nGoodbye! 再见！")
            break
        
        else:
            print("Invalid choice. Please enter 1-4.")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="Game Theory Multi-Agent Simulation System"
    )
    parser.add_argument(
        "--interactive", "-i",
        action="store_true",
        help="Run in interactive mode"
    )
    parser.add_argument(
        "--preset", "-p",
        type=str,
        choices=["classic", "cooperative", "competitive", "snowdrift"],
        help="Run a preset experiment"
    )
    parser.add_argument(
        "--strategies", "-s",
        type=str,
        nargs="+",
        help="List of strategies for agents"
    )
    parser.add_argument(
        "--game", "-g",
        type=str,
        default="prisoners_dilemma",
        choices=list(GAME_REGISTRY.keys()),
        help="Game type"
    )
    parser.add_argument(
        "--network", "-n",
        type=str,
        default="fully_connected",
        choices=list(NETWORK_REGISTRY.keys()),
        help="Network topology"
    )
    parser.add_argument(
        "--rounds", "-r",
        type=int,
        default=100,
        help="Number of rounds"
    )
    parser.add_argument(
        "--quiet", "-q",
        action="store_true",
        help="Quiet mode (less output)"
    )
    
    args = parser.parse_args()
    
    if args.interactive:
        interactive_mode()
    elif args.preset:
        print_banner()
        run_preset_experiment(args.preset)
    else:
        print_banner()
        
        strategies = args.strategies or [
            "tit_for_tat", "always_cooperate", "always_defect", "random", "pavlov"
        ]
        
        print(f"\n🎯 Running simulation with:")
        print(f"   Game: {args.game}")
        print(f"   Network: {args.network}")
        print(f"   Strategies: {strategies}")
        print(f"   Rounds: {args.rounds}")
        
        results = run_quick_experiment(
            strategies=strategies,
            game_type=args.game,
            network_type=args.network,
            rounds=args.rounds,
            verbose=not args.quiet,
        )


if __name__ == "__main__":
    main()
