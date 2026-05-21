from typing import Any, Dict, List
from .base import BaseAgent


class CompareAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="CompareAgent",
            description="比价分析Agent - 对候选商品进行多维度对比分析"
        )

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        candidate_products = context.get("candidate_products", [])
        self.log(f"对 {len(candidate_products)} 个候选商品进行比价分析")

        if not candidate_products:
            context["comparison_result"] = None
            return context

        comparison_result = {
            "price_range": self._analyze_price_range(candidate_products),
            "top_rated": self._get_top_rated(candidate_products, top=3),
            "best_value": self._get_best_value(candidate_products, top=3),
            "hottest": self._get_hottest(candidate_products, top=3),
            "quality_choices": self._get_quality_choices(candidate_products),
            "price_segments": self._segment_by_price(candidate_products),
        }

        context["comparison_result"] = comparison_result
        self.log("比价分析完成")

        return context

    def _analyze_price_range(self, products: List[Dict[str, Any]]) -> Dict[str, Any]:
        prices = [p["price"] for p in products]
        return {
            "min": min(prices),
            "max": max(prices),
            "avg": round(sum(prices) / len(prices), 2),
            "median": sorted(prices)[len(prices) // 2],
        }

    def _get_top_rated(self, products: List[Dict[str, Any]], top: int = 3) -> List[Dict[str, Any]]:
        sorted_products = sorted(products, key=lambda x: x["rating"], reverse=True)
        return [{
            "id": p["id"],
            "name": p["name"],
            "rating": p["rating"],
            "price": p["price"],
            "reason": f"评分最高 {p['rating']} 分，口碑出众"
        } for p in sorted_products[:top]]

    def _get_best_value(self, products: List[Dict[str, Any]], top: int = 3) -> List[Dict[str, Any]]:
        for p in products:
            p["value_score"] = round((p["rating"] * 10 + p["sales"] / 1000) / p["price"] * 100, 2)
        sorted_products = sorted(products, key=lambda x: x["value_score"], reverse=True)
        return [{
            "id": p["id"],
            "name": p["name"],
            "value_score": p["value_score"],
            "price": p["price"],
            "rating": p["rating"],
            "sales": p["sales"],
            "reason": f"性价比之王，综合得分 {p['value_score']}"
        } for p in sorted_products[:top]]

    def _get_hottest(self, products: List[Dict[str, Any]], top: int = 3) -> List[Dict[str, Any]]:
        sorted_products = sorted(products, key=lambda x: x["sales"], reverse=True)
        return [{
            "id": p["id"],
            "name": p["name"],
            "sales": p["sales"],
            "price": p["price"],
            "reason": f"销量 {p['sales']} 件，热门之选"
        } for p in sorted_products[:top]]

    def _get_quality_choices(self, products: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        high_quality = [p for p in products if p["rating"] >= 4.8]
        if len(high_quality) >= 3:
            selected = high_quality[:3]
        else:
            selected = high_quality
        return [{
            "id": p["id"],
            "name": p["name"],
            "rating": p["rating"],
            "price": p["price"],
            "reason": "品质之选，差评率极低"
        } for p in selected]

    def _segment_by_price(self, products: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
        segments = {
            "budget": [],
            "mid_range": [],
            "premium": []
        }

        for p in products:
            if p["price"] < 100:
                segments["budget"].append({
                    "id": p["id"],
                    "name": p["name"],
                    "price": p["price"],
                    "rating": p["rating"],
                })
            elif p["price"] < 500:
                segments["mid_range"].append({
                    "id": p["id"],
                    "name": p["name"],
                    "price": p["price"],
                    "rating": p["rating"],
                })
            else:
                segments["premium"].append({
                    "id": p["id"],
                    "name": p["name"],
                    "price": p["price"],
                    "rating": p["rating"],
                })

        for segment in segments:
            segments[segment] = segments[segment][:3]

        return segments
