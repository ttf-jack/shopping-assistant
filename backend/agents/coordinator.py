from typing import Any, Dict, Optional
from .base import BaseAgent
from .intent_agent import IntentAgent
from .retrieval_agent import RetrievalAgent
from .compare_agent import CompareAgent
from .recommend_agent import RecommendAgent
from .dialogue_agent import DialogueAgent


class AgentCoordinator(BaseAgent):
    def __init__(self):
        super().__init__(
            name="AgentCoordinator",
            description="Agent协调器 - 协调多个Agent协作，完成用户购物咨询任务"
        )
        self.intent_agent = IntentAgent()
        self.retrieval_agent = RetrievalAgent()
        self.compare_agent = CompareAgent()
        self.recommend_agent = RecommendAgent()
        self.dialogue_agent = DialogueAgent()

        self.agents = {
            "intent": self.intent_agent,
            "retrieval": self.retrieval_agent,
            "compare": self.compare_agent,
            "recommend": self.recommend_agent,
            "dialogue": self.dialogue_agent,
        }

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        self.log("=" * 60)
        self.log("开始协调多Agent协作")
        self.log("=" * 60)

        try:
            context = self.intent_agent.process(context)
            self.log("✅ 意图理解完成")

            context = self.retrieval_agent.process(context)
            self.log("✅ 商品检索完成")

            context = self.compare_agent.process(context)
            self.log("✅ 比价分析完成")

            context = self.recommend_agent.process(context)
            self.log("✅ 决策推荐完成")

            context = self.dialogue_agent.process(context)
            self.log("✅ 对话交互完成")

            self.log("=" * 60)
            self.log("多Agent协作流程完成")
            self.log("=" * 60)

        except Exception as e:
            self.log(f"❌ Agent协作过程出现错误: {str(e)}", "ERROR")
            context["error"] = str(e)

        return context

    def get_agent_info(self) -> Dict[str, Any]:
        return {
            "coordinator": self.get_info(),
            "agents": {name: agent.get_info() for name, agent in self.agents.items()},
        }

    def get_recommendations_with_dialogue(self, user_input: str, user_profile: Optional[Dict[str, Any]] = None, feedback: str = "") -> Dict[str, Any]:
        context = {
            "user_input": user_input,
            "user_profile": user_profile or {},
            "dialogue_state": "init",
            "dialogue_history": [],
            "user_feedback": feedback,
        }

        context = self.process(context)

        recommendations = context.get("recommendations", [])
        dialogue_response = context.get("dialogue_response", "")

        return {
            "success": True,
            "dialogue_response": dialogue_response,
            "dialogue_state": context.get("dialogue_state", "init"),
            "recommendations": recommendations[:8],
            "intent_tags": context.get("intent_tags", {}),
            "comparison": context.get("comparison_result", {}),
            "needs_clarification": context.get("needs_clarification", False),
            "clarification_questions": context.get("clarification_questions", []),
        }

    def get_welcome_message(self) -> str:
        return self.dialogue_agent.GREETING

    def get_all_products(self):
        return self.retrieval_agent.get_all_products()
