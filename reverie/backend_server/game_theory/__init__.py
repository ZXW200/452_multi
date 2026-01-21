"""
博弈论多智能体仿真模块
Game Theory Multi-Agent Simulation Module

基于Stanford Generative Agents改造
Based on Stanford Generative Agents
"""

from .games import (
    Action,
    GameConfig,
    PRISONERS_DILEMMA,
    SNOWDRIFT,
    STAG_HUNT,
    HARMONY,
    GAME_REGISTRY,
    get_payoff,
    get_payoff_description,
    action_from_string,
)

from .strategies import (
    Strategy,
    AlwaysCooperate,
    AlwaysDefect,
    RandomStrategy,
    TitForTat,
    TitForTwoTats,
    GrimTrigger,
    Pavlov,
    SuspiciousTitForTat,
    GradualStrategy,
    ProbabilisticCooperator,
    LLMStrategy,
    STRATEGY_REGISTRY,
    create_strategy,
)

from .network import (
    InteractionNetwork,
    FullyConnectedNetwork,
    RingNetwork,
    GridNetwork,
    StarNetwork,
    SmallWorldNetwork,
    ScaleFreeNetwork,
    RandomNetwork,
    NETWORK_REGISTRY,
    create_network,
    visualize_network,
)

from .simulation import (
    AgentState,
    GameSimulation,
    create_simulation,
    run_quick_experiment,
)


__version__ = "0.1.0"
__author__ = "Game Theory Simulation Project"

__all__ = [
    # Games
    "Action",
    "GameConfig", 
    "PRISONERS_DILEMMA",
    "SNOWDRIFT",
    "STAG_HUNT", 
    "HARMONY",
    "GAME_REGISTRY",
    "get_payoff",
    "get_payoff_description",
    "action_from_string",
    
    # Strategies
    "Strategy",
    "AlwaysCooperate",
    "AlwaysDefect",
    "RandomStrategy",
    "TitForTat",
    "TitForTwoTats",
    "GrimTrigger",
    "Pavlov",
    "SuspiciousTitForTat",
    "GradualStrategy",
    "ProbabilisticCooperator",
    "LLMStrategy",
    "STRATEGY_REGISTRY",
    "create_strategy",
    
    # Networks
    "InteractionNetwork",
    "FullyConnectedNetwork",
    "RingNetwork",
    "GridNetwork",
    "StarNetwork",
    "SmallWorldNetwork",
    "ScaleFreeNetwork",
    "RandomNetwork",
    "NETWORK_REGISTRY",
    "create_network",
    "visualize_network",
    
    # Simulation
    "AgentState",
    "GameSimulation",
    "create_simulation",
    "run_quick_experiment",
]
