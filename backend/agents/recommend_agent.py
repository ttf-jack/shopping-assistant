from typing import Any, Dict, List
from .base import BaseAgent


class RecommendAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="RecommendAgent",
            description="决策推荐Agent - 综合多维度信息生成个性化推荐清单"
        )

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        intent_tags = context.get("intent_tags", {})
        candidate_products = context.get("candidate_products", [])
        comparison_result = context.get("comparison_result", {})
        user_profile = context.get("user_profile", {})
        dialogue_history = context.get("dialogue_history", [])

        self.log(f"生成个性化推荐，共 {len(candidate_products)} 个候选商品")

        recommendations = self._generate_recommendations(
            intent_tags, candidate_products, comparison_result, user_profile, dialogue_history
        )

        context["recommendations"] = recommendations
        context["recommendation_count"] = len(recommendations)

        return context

    def _generate_recommendations(
        self,
        intent_tags: Dict[str, Any],
        candidates: List[Dict[str, Any]],
        comparison: Dict[str, Any],
        user_profile: Dict[str, Any],
        dialogue_history: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        if not candidates:
            return []

        user_preferences = user_profile.get("preferences", [])
        price_sensitivity = user_profile.get("price_sensitivity", "medium")
        quality_focus = intent_tags.get("quality_focus", False)
        recipient = intent_tags.get("recipient", "朋友")

        recommended_products = []
        used_ids = set()

        top_picks = self._select_top_picks(candidates, user_preferences, price_sensitivity, quality_focus, top=5)
        for product in top_picks:
            if product["id"] not in used_ids:
                product["recommendation_reason"] = self._generate_reason(product, intent_tags, user_profile)
                product["recommendation_level"] = "极力推荐"
                recommended_products.append(product)
                used_ids.add(product["id"])

        best_value = comparison.get("best_value", [])
        for product in best_value[:2]:
            if product["id"] not in used_ids:
                p = self._find_product_by_id(candidates, product["id"])
                if p:
                    p["recommendation_reason"] = "性价比超高，买到就是赚到！"
                    p["recommendation_level"] = "超值推荐"
                    recommended_products.append(p)
                    used_ids.add(p["id"])

        if recipient in ["妈妈", "爸爸", "长辈"]:
            quality = comparison.get("quality_choices", [])
            for product in quality[:2]:
                if product["id"] not in used_ids:
                    p = self._find_product_by_id(candidates, product["id"])
                    if p:
                        p["recommendation_reason"] = f"高品质礼物，送{recipient}有面子"
                        p["recommendation_level"] = "品质之选"
                        recommended_products.append(p)
                        used_ids.add(p["id"])

        if len(recommended_products) < 8:
            for product in candidates[:10]:
                if product["id"] not in used_ids:
                    product["recommendation_reason"] = "综合评分优秀，值得一看"
                    product["recommendation_level"] = "推荐"
                    recommended_products.append(product)
                    used_ids.add(product["id"])
                    if len(recommended_products) >= 8:
                        break

        return recommended_products[:8]

    def _select_top_picks(
        self,
        candidates: List[Dict[str, Any]],
        user_preferences: List[str],
        price_sensitivity: str,
        quality_focus: bool,
        top: int = 5
    ) -> List[Dict[str, Any]]:
        for p in candidates:
            p["final_score"] = p.get("match_score", 0)

            for pref in user_preferences:
                if pref in p.get("tags", []) or pref in p["name"]:
                    p["final_score"] += 5

            if price_sensitivity == "high" and p["price"] < 200:
                p["final_score"] += 10
            elif price_sensitivity == "low" and p["rating"] >= 4.8:
                p["final_score"] += 10

            if quality_focus and p["rating"] >= 4.8:
                p["final_score"] += 15

        sorted_products = sorted(candidates, key=lambda x: x["final_score"], reverse=True)
        return sorted_products[:top]

    def _find_product_by_id(self, candidates: List[Dict[str, Any]], product_id: int) -> Dict[str, Any]:
        for p in candidates:
            if p["id"] == product_id:
                return p
        return None

    def _generate_reason(self, product: Dict[str, Any], intent_tags: Dict[str, Any], user_profile: Dict[str, Any]) -> str:
        reasons = []
        recipient = intent_tags.get("recipient")
        scene = intent_tags.get("scene")
        style = intent_tags.get("style")

        if recipient:
            reasons.append(f"适合送给{recipient}")
        if scene and scene != "日常":
            reasons.append(f"{scene}场景适用")
        if style:
            reasons.append(f"风格：{style}")

        if product["rating"] >= 4.9:
            reasons.append("口碑极佳")
        elif product["rating"] >= 4.7:
            reasons.append("好评如潮")

        if product["sales"] > 5000:
            reasons.append(f"销量{product['sales']}+件")

        if not reasons:
            reasons.append("综合表现优秀")

        return "，".join(reasons)
