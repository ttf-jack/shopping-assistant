from typing import Any, Dict, List
from .base import BaseAgent


class DialogueAgent(BaseAgent):
    GREETING = "你好呀！我是你的智慧购物小助手~ 🎁\n\n告诉我你想找什么，或者直接说送礼对象和预算，我可以帮你推荐好物！"
    AMBIGUOUS_PROMPT = "为了给你更精准的推荐，帮我补充几个小问题吧："
    NO_RESULT = "抱歉，暂时没有找到完全符合条件的商品，让我给你推荐一些相似的好物吧~"
    RECOMMENDATION_READY = "为你精选了以下好物，快来看看吧！👇"
    CHANGE_BATCH_SUCCESS = "好的，为你换一批推荐~ 🔄"
    DONT_LIKE_UNDERSTAND = "好的，我明白了！帮你重新筛选中... 🔍"
    COMPARISON_PROMPT = "看到你还在纠结这两个商品，我来帮你对比一下："

    PRODUCT_CARD_TEMPLATE = """
✨ {name}
💰 价格：{price}元
⭐ 评分：{rating} | 📦 销量：{sales}
💡 {reason}
{match_tags}
"""

    def __init__(self):
        super().__init__(
            name="DialogueAgent",
            description="对话交互Agent - 负责与用户进行自然语言交互，提供友好的对话体验"
        )

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        dialogue_state = context.get("dialogue_state", "init")
        self.log(f"处理对话状态: {dialogue_state}")

        if dialogue_state == "init":
            context["dialogue_response"] = self.GREETING
            context["dialogue_state"] = "awaiting_input"

        elif dialogue_state == "awaiting_input":
            context = self._handle_user_input(context)

        elif dialogue_state == "awaiting_clarification":
            context = self._handle_clarification(context)

        elif dialogue_state == "showing_recommendations":
            context = self._handle_feedback(context)

        context["dialogue_history"] = context.get("dialogue_history", [])
        return context

    def _handle_user_input(self, context: Dict[str, Any]) -> Dict[str, Any]:
        user_input = context.get("user_input", "")
        needs_clarification = context.get("needs_clarification", False)
        clarification_questions = context.get("clarification_questions", [])

        if needs_clarification and clarification_questions:
            questions_text = "\n".join([f"• {q}" for q in clarification_questions])
            context["dialogue_response"] = f"{self.AMBIGUOUS_PROMPT}\n{questions_text}"
            context["dialogue_state"] = "awaiting_clarification"
        else:
            recommendations = context.get("recommendations", [])
            if recommendations:
                context["dialogue_response"] = self.RECOMMENDATION_READY
                context["dialogue_state"] = "showing_recommendations"
            else:
                context["dialogue_response"] = self.NO_RESULT
                context["dialogue_state"] = "showing_recommendations"

        return context

    def _handle_clarification(self, context: Dict[str, Any]) -> Dict[str, Any]:
        user_input = context.get("user_input", "")
        self.log(f"处理追问回复: {user_input}")

        intent_tags = context.get("intent_tags", {})
        intent_tags["supplemented"] = True

        context["dialogue_state"] = "showing_recommendations"
        context["dialogue_response"] = self.RECOMMENDATION_READY
        return context

    def _handle_feedback(self, context: Dict[str, Any]) -> Dict[str, Any]:
        feedback = context.get("user_feedback", "")

        if feedback == "change_batch":
            context["dialogue_response"] = self.CHANGE_BATCH_SUCCESS
            context["batch_index"] = context.get("batch_index", 0) + 1
        elif feedback == "dont_like":
            context["dialogue_response"] = self.DONT_LIKE_UNDERSTAND
            context["excluded_ids"] = context.get("excluded_ids", []) + [context.get("current_product_id", 0)]
        elif feedback == "compare":
            context["dialogue_response"] = self.COMPARISON_PROMPT
            context["dialogue_state"] = "comparing"
        else:
            context["dialogue_response"] = "还有什么可以帮你的吗？😊"

        return context

    def generate_product_cards(self, products: List[Dict[str, Any]], intent_tags: Dict[str, Any]) -> str:
        if not products:
            return "暂时没有找到合适的商品~"

        cards = []
        for i, product in enumerate(products, 1):
            tags_text = " | ".join(product.get("tags", [])[:3])
            match_text = " | ".join(product.get("match_reasons", [])) if product.get("match_reasons") else "综合推荐"

            card = self.PRODUCT_CARD_TEMPLATE.format(
                name=product["name"],
                price=product["price"],
                rating=product["rating"],
                sales=product["sales"],
                reason=product.get("recommendation_reason", match_text),
                match_tags=f"🏷️ {tags_text}" if tags_text else ""
            )
            cards.append(f"{i}. {card}")

        return "\n".join(cards)

    def generate_comparison_text(self, product1: Dict[str, Any], product2: Dict[str, Any]) -> str:
        comparison = f"""
📊 商品对比

{'='*50}
│                    {product1['name'][:15]}... │    vs    │ {product2['name'][:15]}... │
{'='*50}
│ 💰 价格：{product1['price']:>5}元         │    💰    │ {product2['price']:>5}元          │
│ ⭐ 评分：{product1['rating']:>5}           │    ⭐    │ {product2['rating']:>5}            │
│ 📦 销量：{product1['sales']:>10}      │    📦    │ {product2['sales']:>10}         │
│ 🏷️ 标签：{product1.get('tags', [])[0] if product1.get('tags') else '无':>10}       │    🏷️    │ {product2.get('tags', ['无'])[0]:>10}          │
{'='*50}

💡 选购建议：
"""
        if product1["price"] < product2["price"] and product1["rating"] >= product2["rating"]:
            comparison += f"• {product1['name']}价格更实惠，性价比更高\n"
        if product1["rating"] > product2["rating"]:
            comparison += f"• {product1['name']}口碑更好，品质更有保障\n"
        if product1["sales"] > product2["sales"]:
            comparison += f"• {product1['name']}销量更高，更多人选择\n"

        comparison += f"\n综合来看，{'推荐选择第一款' if product1['rating'] >= product2['rating'] and product1['price'] <= product2['price'] else '推荐选择第二款'}~"
        return comparison
