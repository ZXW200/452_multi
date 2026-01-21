"""
LLM 博弈策略 (修复版)
LLM Game Theory Strategy (Fixed Version)

修复：
1. total_payoff 实时更新
2. 性格子类有不同的 prompt
3. 保留 LLM 推理日志
"""

from typing import List, Tuple, Dict
from .games import Action, GameConfig, PRISONERS_DILEMMA


class LLMStrategy:
    """基于 LLM 的博弈策略"""

    name = "LLM Dynamic"
    description = "Use LLM for strategic decisions"
    description_cn = "使用大语言模型进行策略决策"

    PROMPT_TEMPLATE = """You are {agent_name} in a repeated game theory experiment.
{personality_prompt}

GAME: {game_name}
Payoff Matrix:
- Both Cooperate (C,C): You get {cc}, Opponent gets {cc}
- You Cooperate, Opponent Defects (C,D): You get {cd}, Opponent gets {dc}
- You Defect, Opponent Cooperates (D,C): You get {dc}, Opponent gets {cd}
- Both Defect (D,D): You get {dd}, Opponent gets {dd}

OPPONENT: {opponent_name}
- Their cooperation rate: {opp_coop_rate}%
- Recent pattern: {opp_pattern}

HISTORY (last {history_len} rounds):
{history_text}

YOUR STATUS:
- Current round: {current_round}
- Your total payoff so far: {total_payoff}
- Your cooperation rate: {my_coop_rate}%

TASK: Based on game theory principles and opponent's behavior, decide your action.

Provide your reasoning, then your decision in this EXACT format:
REASONING: [Your analysis in 2-3 sentences]
ACTION: [COOPERATE or DEFECT]"""

    def __init__(self,
                 agent_name: str = "LLM_Agent",
                 game_config: GameConfig = None,
                 provider: str = None,
                 personality: str = "neutral"):
        self.agent_name = agent_name
        self.game_config = game_config or PRISONERS_DILEMMA
        self.provider = provider
        self.personality = personality

        # 状态追踪
        self.total_payoff = 0
        self.my_actions: List[Action] = []

        # 决策日志（保存推理过程）
        self.decision_log: List[Dict] = []

        # 初始化 LLM
        self.llm = None
        try:
            from .llm_api import LLMClient
            self.llm = LLMClient(provider=provider)
        except Exception as e:
            print(f"LLM 初始化失败: {e}")

    def _get_personality_prompt(self) -> str:
        """根据性格返回不同的 prompt"""
        prompts = {
            "neutral": "You are a rational player who adapts based on opponent behavior.",

            "cooperative": """You value long-term cooperation and trust-building.
You believe mutual cooperation leads to the best outcomes for everyone.
You are willing to forgive occasional defections to maintain relationships.""",

            "competitive": """You are a strategic player focused on maximizing your own payoff.
You carefully analyze opponents to exploit their weaknesses.
You are not afraid to defect if it benefits you.""",

            "cautious": """You are risk-averse and prefer safe, predictable outcomes.
You are slow to trust and quick to protect yourself from exploitation.
You prefer to defect unless you have strong evidence the opponent will cooperate.""",

            "tit_for_tat_minded": """You believe in reciprocity - treat others as they treat you.
Start friendly, but respond in kind to defection.
Forgive quickly if opponent returns to cooperation.""",
        }
        return prompts.get(self.personality, prompts["neutral"])

    def choose_action(self,
                      history: List[Tuple[Action, Action]],
                      opponent_name: str = "Opponent") -> Action:
        """选择动作"""
        if self.llm is None:
            return self._fallback(history)

        try:
            prompt = self._build_prompt(history, opponent_name)
            response = self.llm.chat(prompt, temperature=0.3, max_tokens=200)
            action, reasoning = self._parse_response(response)

            # 记录日志
            self.decision_log.append({
                "round": len(history) + 1,
                "opponent": opponent_name,
                "reasoning": reasoning,
                "action": action.value,
                "total_payoff": self.total_payoff,
                "raw_response": response,
            })

            self.my_actions.append(action)
            return action

        except Exception as e:
            print(f"LLM 调用失败: {e}")
            return self._fallback(history)

    def update_payoff(self, payoff: float):
        """更新累计收益（由 simulation 调用）"""
        self.total_payoff += payoff

    def _fallback(self, history: List[Tuple[Action, Action]]) -> Action:
        """备用策略：TitForTat"""
        if not history:
            return Action.COOPERATE
        return history[-1][1]

    def _build_prompt(self, history: List[Tuple[Action, Action]], opponent_name: str) -> str:
        """构建 Prompt"""
        pm = self.game_config.payoff_matrix
        cc = pm[(Action.COOPERATE, Action.COOPERATE)][0]
        cd = pm[(Action.COOPERATE, Action.DEFECT)][0]
        dc = pm[(Action.DEFECT, Action.COOPERATE)][0]
        dd = pm[(Action.DEFECT, Action.DEFECT)][0]

        n = len(history) if history else 1
        my_coop = sum(1 for h in history if h[0] == Action.COOPERATE) if history else 0
        opp_coop = sum(1 for h in history if h[1] == Action.COOPERATE) if history else 0

        recent = history[-5:] if history else []
        history_text = "\n".join([
            f"  Round {len(history)-len(recent)+i+1}: You={'C' if h[0]==Action.COOPERATE else 'D'}, "
            f"{opponent_name}={'C' if h[1]==Action.COOPERATE else 'D'}"
            for i, h in enumerate(recent)
        ]) or "  No history yet (first round)"

        opp_pattern = self._analyze_opponent(history)

        return self.PROMPT_TEMPLATE.format(
            agent_name=self.agent_name,
            personality_prompt=self._get_personality_prompt(),
            game_name=self.game_config.name,
            cc=cc, cd=cd, dc=dc, dd=dd,
            opponent_name=opponent_name,
            opp_coop_rate=round(100*opp_coop/n, 1) if n > 0 else 50,
            opp_pattern=opp_pattern,
            history_len=len(recent),
            history_text=history_text,
            current_round=len(history) + 1,
            total_payoff=self.total_payoff,
            my_coop_rate=round(100*my_coop/n, 1) if n > 0 else 50,
        )

    def _analyze_opponent(self, history: List[Tuple[Action, Action]]) -> str:
        """分析对手行为模式"""
        if not history:
            return "Unknown (first interaction)"

        if len(history) < 3:
            opp_actions = [h[1] for h in history]
            coop_count = sum(1 for a in opp_actions if a == Action.COOPERATE)
            return f"Too few rounds ({coop_count}/{len(history)} cooperations)"

        recent = history[-5:]
        opp_actions = [h[1] for h in recent]

        if all(a == Action.COOPERATE for a in opp_actions):
            return "Always cooperating - likely 'Always Cooperate'"
        if all(a == Action.DEFECT for a in opp_actions):
            return "Always defecting - likely 'Always Defect'"

        # 检测 TitForTat
        if len(history) >= 3:
            is_tft = True
            for i in range(1, min(5, len(history))):
                if history[i][1] != history[i-1][0]:
                    is_tft = False
                    break
            if is_tft:
                return "Mirroring your moves - likely 'Tit-for-Tat'"

        coop_rate = sum(1 for a in opp_actions if a == Action.COOPERATE) / len(opp_actions)
        if coop_rate > 0.7:
            return f"Mostly cooperative ({coop_rate:.0%})"
        elif coop_rate < 0.3:
            return f"Mostly aggressive ({1-coop_rate:.0%} defection)"
        return f"Mixed strategy ({coop_rate:.0%} cooperation)"

    def _parse_response(self, response: str) -> Tuple[Action, str]:
        """解析 LLM 响应"""
        response_text = response.strip()
        reasoning = ""

        # 提取推理
        if "REASONING:" in response_text.upper():
            try:
                start = response_text.upper().find("REASONING:") + len("REASONING:")
                end = response_text.upper().find("ACTION:")
                if end > start:
                    reasoning = response_text[start:end].strip()
            except:
                pass

        # 提取动作
        response_upper = response_text.upper()
        if "ACTION:" in response_upper:
            after_action = response_upper.split("ACTION:")[-1].strip()
            first_word = after_action.split()[0] if after_action.split() else ""
            if "COOPERATE" in first_word:
                return Action.COOPERATE, reasoning
            elif "DEFECT" in first_word:
                return Action.DEFECT, reasoning

        if "DEFECT" in response_upper and "COOPERATE" not in response_upper:
            return Action.DEFECT, reasoning

        return Action.COOPERATE, reasoning

    def get_decision_log(self) -> List[Dict]:
        """获取决策日志"""
        return self.decision_log

    def reset(self):
        """重置状态"""
        self.total_payoff = 0
        self.my_actions = []
        self.decision_log = []


# ============================================================
# 不同性格的 LLM Agent
# ============================================================

class CooperativeLLM(LLMStrategy):
    """合作倾向 LLM"""
    name = "LLM Cooperative"
    description_cn = "合作倾向，重视信任"

    def __init__(self, agent_name: str = "Cooperative_LLM", **kwargs):
        super().__init__(agent_name=agent_name, personality="cooperative", **kwargs)


class CompetitiveLLM(LLMStrategy):
    """竞争倾向 LLM"""
    name = "LLM Competitive"
    description_cn = "竞争倾向，最大化收益"

    def __init__(self, agent_name: str = "Competitive_LLM", **kwargs):
        super().__init__(agent_name=agent_name, personality="competitive", **kwargs)


class CautiousLLM(LLMStrategy):
    """谨慎型 LLM"""
    name = "LLM Cautious"
    description_cn = "谨慎型，风险厌恶"

    def __init__(self, agent_name: str = "Cautious_LLM", **kwargs):
        super().__init__(agent_name=agent_name, personality="cautious", **kwargs)


class TitForTatLLM(LLMStrategy):
    """以牙还牙型 LLM"""
    name = "LLM TFT-minded"
    description_cn = "以牙还牙型，信奉互惠"

    def __init__(self, agent_name: str = "TFT_LLM", **kwargs):
        super().__init__(agent_name=agent_name, personality="tit_for_tat_minded", **kwargs)
