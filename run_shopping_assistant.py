import re
import sys
import io
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

from typing import Any, Dict, List, Optional
from datetime import datetime


class BaseAgent:
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
        self.created_at = datetime.now()

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        raise NotImplementedError

    def log(self, message: str, level: str = "INFO"):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] [{self.name}] [{level}] {message}")


class IntentAgent(BaseAgent):
    KEYWORD_RECIPIENT = ["妈妈", "爸爸", "老公", "老婆", "男朋友", "女朋友", "闺蜜", "朋友", "长辈", "老师"]
    KEYWORD_SCENE = ["生日", "节日", "纪念日", "日常", "探病", "乔迁"]
    KEYWORD_PRICE_SENSITIVE = ["便宜", "实惠", "划算", "省钱", "优惠", "打折", "经济"]

    def __init__(self):
        super().__init__("IntentAgent", "意图理解Agent - 解析用户自然语言输入")

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        user_input = context.get("user_input", "")
        self.log(f"解析用户输入: {user_input}")

        intent_tags = self._extract_intent(user_input)
        context["intent_tags"] = intent_tags

        if self._is_ambiguous(intent_tags):
            context["needs_clarification"] = True
            context["clarification_questions"] = self._generate_clarification_questions(intent_tags)
        else:
            context["needs_clarification"] = False

        return context

    def _extract_intent(self, text: str) -> Dict[str, Any]:
        tags = {
            "original_text": text,
            "scene": None,
            "recipient": None,
            "budget": None,
            "style": None,
            "price_sensitive": False,
            "product_category": self._infer_category(text),
        }

        for keyword in self.KEYWORD_RECIPIENT:
            if keyword in text:
                tags["recipient"] = keyword
                break

        for keyword in self.KEYWORD_SCENE:
            if keyword in text:
                tags["scene"] = keyword
                break

        budget = self._extract_budget(text)
        if budget:
            tags["budget"] = budget

        if any(k in text for k in self.KEYWORD_PRICE_SENSITIVE):
            tags["price_sensitive"] = True

        return tags

    def _extract_budget(self, text: str) -> Optional[Dict[str, Any]]:
        patterns = [
            r"(\d+)\s*元\s*左右",
            r"不超过\s*(\d+)\s*元",
            r"预算\s*(\d+)\s*元",
            r"(\d+)\s*-\s*(\d+)\s*元",
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                groups = match.groups()
                if len(groups) == 2:
                    return {"min": int(groups[0]), "max": int(groups[1])}
                elif len(groups) == 1:
                    return {"min": 0, "max": int(groups[0])}
        return None

    def _infer_category(self, text: str) -> str:
        categories = {
            "礼物": ["礼物", "送人", "礼品"],
            "服饰": ["衣服", "裙子", "裤子"],
            "数码": ["手机", "电脑", "耳机"],
            "美妆": ["化妆品", "护肤品", "口红"],
            "食品": ["零食", "小吃", "水果"],
            "家居": ["家具", "收纳", "装饰"],
            "茶叶": ["茶", "茶叶", "茶杯"],
        }
        for category, keywords in categories.items():
            if any(k in text for k in keywords):
                return category
        return "通用"

    def _is_ambiguous(self, tags: Dict[str, Any]) -> bool:
        return not tags.get("recipient") and not tags.get("budget")

    def _generate_clarification_questions(self, tags: Dict[str, Any]) -> List[str]:
        questions = []
        if not tags.get("recipient"):
            questions.append("请问是送给谁的呢？（如：妈妈、朋友、同事）")
        if not tags.get("budget"):
            questions.append("您的预算大概是多少呢？（如：100元以内、200-500元）")
        if not questions:
            questions.append("您还有其他什么特别的要求吗？")
        return questions


class RetrievalAgent(BaseAgent):
    def __init__(self):
        super().__init__("RetrievalAgent", "商品检索Agent")
        self.products = [
            {"id": 1, "name": "【故宫文创】古风香薰蜡烛礼盒", "category": "家居", "price": 168, "sales": 856, "rating": 4.8, "tags": ["古风", "香氛", "礼盒"]},
            {"id": 2, "name": "SK-II护肤精华露神仙水", "category": "美妆", "price": 899, "sales": 12000, "rating": 4.9, "tags": ["护肤", "高端"]},
            {"id": 3, "name": "小米手环8 运动手环 NFC版", "category": "数码", "price": 299, "sales": 5000, "rating": 4.7, "tags": ["运动", "健康"]},
            {"id": 4, "name": "【三只松鼠】坚果礼盒", "category": "食品", "price": 89, "sales": 20000, "rating": 4.8, "tags": ["零食", "健康", "礼盒"]},
            {"id": 5, "name": "野兽派告白密码香氛礼盒", "category": "家居", "price": 259, "sales": 3200, "rating": 4.7, "tags": ["香氛", "礼盒", "浪漫"]},
            {"id": 6, "name": "飞利浦电动牙刷", "category": "个护", "price": 399, "sales": 8900, "rating": 4.8, "tags": ["口腔护理", "实用"]},
            {"id": 7, "name": "华为FreeBuds 5i 真无线耳机", "category": "数码", "price": 549, "sales": 6500, "rating": 4.7, "tags": ["耳机", "降噪"]},
            {"id": 8, "name": "【奥克斯】迷你加湿器", "category": "家居", "price": 59, "sales": 15000, "rating": 4.5, "tags": ["加湿器", "实用"]},
            {"id": 9, "name": "膳魔师保温杯", "category": "家居", "price": 178, "sales": 9800, "rating": 4.9, "tags": ["保温杯", "实用", "品质"]},
            {"id": 10, "name": "【故宫文创】翠玉白菜便签夹", "category": "家居", "price": 45, "sales": 2100, "rating": 4.6, "tags": ["文创", "精致"]},
            {"id": 11, "name": "LAMY狩猎者钢笔礼盒", "category": "文具", "price": 288, "sales": 4500, "rating": 4.7, "tags": ["钢笔", "礼品"]},
            {"id": 12, "name": "【百草味】零食大礼包", "category": "食品", "price": 68, "sales": 25000, "rating": 4.6, "tags": ["零食", "实惠"]},
            {"id": 13, "name": "施华洛世奇手链", "category": "饰品", "price": 699, "sales": 3800, "rating": 4.5, "tags": ["手链", "轻奢"]},
            {"id": 14, "name": "【蓓慈】全自动足浴盆", "category": "家居", "price": 299, "sales": 5600, "rating": 4.7, "tags": ["足浴盆", "养生"]},
            {"id": 15, "name": "Apple AirPods Pro 2代", "category": "数码", "price": 1799, "sales": 15000, "rating": 4.9, "tags": ["耳机", "苹果", "高端"]},
            {"id": 16, "name": "【网易严选】人体工学腰垫", "category": "家居", "price": 99, "sales": 7200, "rating": 4.7, "tags": ["腰垫", "办公"]},
            {"id": 17, "name": "【小罐茶】特级铁观音", "category": "茶叶", "price": 198, "sales": 3400, "rating": 4.8, "tags": ["茶叶", "清香"]},
            {"id": 18, "name": "【大英博物馆】安德森猫摆件", "category": "家居", "price": 139, "sales": 2800, "rating": 4.7, "tags": ["摆件", "文创"]},
        ]

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        intent_tags = context.get("intent_tags", {})
        self.log(f"根据意图标签检索商品: {intent_tags}")

        filtered_products = self._filter_products(intent_tags)
        context["candidate_products"] = filtered_products

        return context

    def _filter_products(self, intent_tags: Dict[str, Any]) -> List[Dict[str, Any]]:
        category = intent_tags.get("product_category", "通用")
        budget = intent_tags.get("budget")
        recipient = intent_tags.get("recipient")
        results = []

        for product in self.products:
            score = 0
            reasons = []

            if category != "通用" and product["category"] == category:
                score += 30
                reasons.append(f"匹配品类「{category}」")

            if recipient:
                if self._match_recipient(product, recipient):
                    score += 20
                    reasons.append(f"适合送给{recipient}")

            if budget:
                if budget.get("min", 0) <= product["price"] <= budget.get("max", 999999):
                    score += 25
                    reasons.append("在预算范围内")
                else:
                    continue

            if product["rating"] >= 4.8:
                score += 10
                reasons.append("口碑好")

            score += product["sales"] / 5000

            product_copy = product.copy()
            product_copy["match_score"] = round(score, 2)
            product_copy["match_reasons"] = reasons
            results.append(product_copy)

        results.sort(key=lambda x: x["match_score"], reverse=True)
        return results[:8]

    def _match_recipient(self, product: Dict[str, Any], recipient: str) -> bool:
        prefs = {
            "妈妈": ["护肤", "养生", "家居"],
            "爸爸": ["实用", "健康", "茶"],
            "女朋友": ["浪漫", "美妆", "首饰"],
            "男朋友": ["实用", "数码", "运动"],
            "闺蜜": ["美妆", "精致", "时尚"],
            "朋友": ["实用", "有趣"],
            "长辈": ["养生", "品质"],
            "老师": ["文创", "钢笔"],
        }.get(recipient, [])
        return any(p in product.get("tags", []) for p in prefs)

    def get_all_products(self) -> List[Dict[str, Any]]:
        return self.products


class RecommendAgent(BaseAgent):
    def __init__(self):
        super().__init__("RecommendAgent", "决策推荐Agent")

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        candidates = context.get("candidate_products", [])
        intent_tags = context.get("intent_tags", {})

        recommendations = []
        for p in candidates[:8]:
            p["recommendation_reason"] = self._generate_reason(p, intent_tags)
            recommendations.append(p)

        context["recommendations"] = recommendations
        return context

    def _generate_reason(self, product: Dict[str, Any], intent_tags: Dict[str, Any]) -> str:
        recipient = intent_tags.get("recipient", "朋友")
        reasons = [f"适合送给{recipient}"]

        if product["rating"] >= 4.9:
            reasons.append("口碑极佳")
        elif product["rating"] >= 4.7:
            reasons.append("好评如潮")

        if product["sales"] > 5000:
            reasons.append(f"销量{product['sales']}+")

        return "，".join(reasons)


class DialogueAgent(BaseAgent):
    def __init__(self):
        super().__init__("DialogueAgent", "对话交互Agent")

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        dialogue_state = context.get("dialogue_state", "init")

        if dialogue_state == "init":
            context["dialogue_response"] = self._get_greeting()
            context["dialogue_state"] = "awaiting_input"
        elif dialogue_state == "showing_recommendations":
            recommendations = context.get("recommendations", [])
            if recommendations:
                context["dialogue_response"] = self._format_recommendations(recommendations)
            else:
                context["dialogue_response"] = "抱歉，暂未找到合适的商品~"
        elif context.get("needs_clarification"):
            questions = context.get("clarification_questions", [])
            context["dialogue_response"] = "为了给你更精准的推荐，请帮我补充：\n" + "\n".join(f"• {q}" for q in questions)

        return context

    def _get_greeting(self) -> str:
        return """你好呀！🎁 我是智慧购物小助手

告诉我你想找什么，比如：
• "推荐送妈妈的生日礼物"
• "帮我找适合送闺蜜的礼物，预算200元"
• "有什么实用的父亲节礼物"

快来试试吧！"""

    def _format_recommendations(self, products: List[Dict[str, Any]]) -> str:
        if not products:
            return "抱歉，暂未找到合适的商品~ 😅"

        lines = ["✨ 为你精选了以下好物，快来看看吧！\n"]

        for i, p in enumerate(products, 1):
            tags = " | ".join(p.get("tags", [])[:3])
            lines.append(f"{i}. {p['name']}")
            lines.append(f"   💰 ¥{p['price']} | ⭐ {p['rating']} | 📦 已售{p['sales']}")
            lines.append(f"   🏷️ {tags}")
            lines.append(f"   💡 {p.get('recommendation_reason', '综合推荐')}\n")

        lines.append('\n👉 输入商品序号可以了解详情，或说"换一批"获取更多推荐~')
        return "\n".join(lines)


class AgentCoordinator:
    def __init__(self):
        self.intent_agent = IntentAgent()
        self.retrieval_agent = RetrievalAgent()
        self.recommend_agent = RecommendAgent()
        self.dialogue_agent = DialogueAgent()

    def process(self, user_input: str, feedback: str = "") -> Dict[str, Any]:
        context = {
            "user_input": user_input,
            "dialogue_state": "init",
            "feedback": feedback,
        }

        try:
            context = self.intent_agent.process(context)

            if not context.get("needs_clarification"):
                context = self.retrieval_agent.process(context)
                context = self.recommend_agent.process(context)

            context = self.dialogue_agent.process(context)

            if context.get("dialogue_state") == "awaiting_input" and context.get("needs_clarification"):
                context["dialogue_state"] = "awaiting_clarification"

        except Exception as e:
            context["dialogue_response"] = f"出了点小问题，请再试一次~ 😅 错误: {str(e)}"

        return context


def main():
    print("=" * 60)
    print("🛒 智慧购物小助手 - 多Agent协作电商导购系统")
    print("=" * 60)
    print()

    coordinator = AgentCoordinator()

    print(coordinator.dialogue_agent._get_greeting())
    print()

    while True:
        try:
            user_input = input("你: ").strip()

            if not user_input:
                continue

            if user_input.lower() in ["退出", "exit", "quit", "q"]:
                print("\n👋 再见！感谢使用智慧购物小助手~\n")
                break

            if user_input in ["换一批", "再来一些", "更多"]:
                user_input = "换一批推荐"

            result = coordinator.process(user_input)

            print()
            print(f"小助手: {result.get('dialogue_response', '...')}")
            print()

            recommendations = result.get("recommendations", [])
            if recommendations and not result.get("needs_clarification"):
                print("-" * 40)
                for i, p in enumerate(recommendations[:4], 1):
                    print(f"{i}. {p['name']} - ¥{p['price']}")
                print("-" * 40)
                print()

        except KeyboardInterrupt:
            print("\n\n👋 再见！\n")
            break
        except Exception as e:
            print(f"\n😅 出错了: {str(e)}\n")


if __name__ == "__main__":
    main()
