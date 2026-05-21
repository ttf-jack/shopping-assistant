from typing import Any, Dict, List
from .base import BaseAgent


class RetrievalAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="RetrievalAgent",
            description="商品检索Agent - 基于用户意图标签从商品库中筛选候选商品"
        )
        self._init_mock_products()

    def _init_mock_products(self):
        self.products = [
            {"id": 1, "name": "【故宫文创】古风香薰蜡烛礼盒", "category": "家居", "price": 168, "sales": 856, "rating": 4.8, "tags": ["古风", "香氛", "礼盒", "精致"], "image_url": "/images/product_1.jpg"},
            {"id": 2, "name": "SK-II护肤精华露神仙水 230ml", "category": "美妆", "price": 899, "sales": 12000, "rating": 4.9, "tags": ["护肤", "高端", "明星产品"], "image_url": "/images/product_2.jpg"},
            {"id": 3, "name": "小米手环8 运动手环 NFC版", "category": "数码", "price": 299, "sales": 5000, "rating": 4.7, "tags": ["运动", "健康", "智能"], "image_url": "/images/product_3.jpg"},
            {"id": 4, "name": "【三只松鼠】坚果礼盒 1526g", "category": "食品", "price": 89, "sales": 20000, "rating": 4.8, "tags": ["零食", "坚果", "健康", "礼盒"], "image_url": "/images/product_4.jpg"},
            {"id": 5, "name": "野兽派THE BEAST 告白密码香氛礼盒", "category": "家居", "price": 259, "sales": 3200, "rating": 4.7, "tags": ["香氛", "礼盒", "浪漫"], "image_url": "/images/product_5.jpg"},
            {"id": 6, "name": "飞利浦电动牙刷HX6730", "category": "个护", "price": 399, "sales": 8900, "rating": 4.8, "tags": ["电动牙刷", "口腔护理", "实用"], "image_url": "/images/product_6.jpg"},
            {"id": 7, "name": "华为FreeBuds 5i 真无线耳机", "category": "数码", "price": 549, "sales": 6500, "rating": 4.7, "tags": ["耳机", "降噪", "无线"], "image_url": "/images/product_7.jpg"},
            {"id": 8, "name": "【奥克斯】迷你加湿器 USB供电", "category": "家居", "price": 59, "sales": 15000, "rating": 4.5, "tags": ["加湿器", "实用", "小巧"], "image_url": "/images/product_8.jpg"},
            {"id": 9, "name": "膳魔师THERMOS保温杯 JNL-501", "category": "家居", "price": 178, "sales": 9800, "rating": 4.9, "tags": ["保温杯", "实用", "品质"], "image_url": "/images/product_9.jpg"},
            {"id": 10, "name": "【故宫文创】翠玉白菜便签夹", "category": "家居", "price": 45, "sales": 2100, "rating": 4.6, "tags": ["文创", "精致", "有趣"], "image_url": "/images/product_10.jpg"},
            {"id": 11, "name": "LAMY狩猎者钢笔 礼盒装", "category": "文具", "price": 288, "sales": 4500, "rating": 4.7, "tags": ["钢笔", "办公", "礼品"], "image_url": "/images/product_11.jpg"},
            {"id": 12, "name": "【百草味】零食大礼包 约30包", "category": "食品", "price": 68, "sales": 25000, "rating": 4.6, "tags": ["零食", "大礼包", "实惠"], "image_url": "/images/product_12.jpg"},
            {"id": 13, "name": "施华洛世奇 SWAROVSKI 手链 蓝色", "category": "饰品", "price": 699, "sales": 3800, "rating": 4.5, "tags": ["手链", "轻奢", "精致"], "image_url": "/images/product_13.jpg"},
            {"id": 14, "name": "【蓓慈】全自动足浴盆 BF501", "category": "家居", "price": 299, "sales": 5600, "rating": 4.7, "tags": ["足浴盆", "养生", "实用"], "image_url": "/images/product_14.jpg"},
            {"id": 15, "name": "Apple AirPods Pro 2代", "category": "数码", "price": 1799, "sales": 15000, "rating": 4.9, "tags": ["耳机", "苹果", "高端"], "image_url": "/images/product_15.jpg"},
            {"id": 16, "name": "【五芳斋】粽子礼盒 端午节", "category": "食品", "price": 128, "sales": 8000, "rating": 4.6, "tags": ["粽子", "节日", "礼盒"], "image_url": "/images/product_16.jpg"},
            {"id": 17, "name": " Dyson戴森吹风机 HD15", "category": "个护", "price": 2699, "sales": 4200, "rating": 4.9, "tags": ["吹风机", "高端", "护发"], "image_url": "/images/product_17.jpg"},
            {"id": 18, "name": "【网易严选】人体工学腰垫", "category": "家居", "price": 99, "sales": 7200, "rating": 4.7, "tags": ["腰垫", "办公", "舒适"], "image_url": "/images/product_18.jpg"},
            {"id": 19, "name": "【小罐茶】特级铁观音 20g", "category": "茶叶", "price": 198, "sales": 3400, "rating": 4.8, "tags": ["茶叶", "铁观音", "清香"], "image_url": "/images/product_19.jpg"},
            {"id": 20, "name": "【大英博物馆】盖亚·安德森猫摆件", "category": "家居", "price": 139, "sales": 2800, "rating": 4.7, "tags": ["摆件", "文创", "可爱"], "image_url": "/images/product_20.jpg"},
            {"id": 21, "name": "【九阳】破壁机 Y1 降噪款", "category": "家电", "price": 1299, "sales": 4100, "rating": 4.8, "tags": ["破壁机", "健康", "实用"], "image_url": "/images/product_21.jpg"},
            {"id": 22, "name": "【欧舒丹】护手霜礼盒 4支装", "category": "美妆", "price": 360, "sales": 6500, "rating": 4.8, "tags": ["护手霜", "护肤", "礼盒"], "image_url": "/images/product_22.jpg"},
            {"id": 23, "name": "【野兽派】玫瑰永生花 音乐盒", "category": "家居", "price": 499, "sales": 1900, "rating": 4.6, "tags": ["永生花", "浪漫", "礼品"], "image_url": "/images/product_23.jpg"},
            {"id": 24, "name": "【雅诗兰黛】小棕瓶精华 50ml", "category": "美妆", "price": 899, "sales": 9800, "rating": 4.8, "tags": ["精华", "抗老", "护肤"], "image_url": "/images/product_24.jpg"},
            {"id": 25, "name": "【小米】米家空气净化器4 Lite", "category": "家电", "price": 599, "sales": 7800, "rating": 4.6, "tags": ["空气净化", "健康", "实用"], "image_url": "/images/product_25.jpg"},
        ]

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        intent_tags = context.get("intent_tags", {})
        user_profile = context.get("user_profile", {})
        self.log(f"根据意图标签检索商品: {intent_tags}")

        filtered_products = self._filter_products(intent_tags, user_profile)
        self.log(f"初步筛选出 {len(filtered_products)} 个候选商品")

        context["candidate_products"] = filtered_products
        context["candidate_count"] = len(filtered_products)

        return context

    def _filter_products(self, intent_tags: Dict[str, Any], user_profile: Dict[str, Any]) -> List[Dict[str, Any]]:
        category = intent_tags.get("product_category", "通用")
        budget = intent_tags.get("budget")
        recipient = intent_tags.get("recipient")
        style = intent_tags.get("style")
        price_sensitive = intent_tags.get("price_sensitive", False)
        quality_focus = intent_tags.get("quality_focus", False)
        preferences = user_profile.get("preferences", [])
        price_sensitivity = user_profile.get("price_sensitivity", "medium")

        results = []

        for product in self.products:
            score = 0
            reasons = []

            if category != "通用" and self._match_category(product, category):
                score += 30
                reasons.append(f"匹配品类「{category}」")

            if recipient:
                if self._match_recipient(product, recipient):
                    score += 20
                    reasons.append(f"适合送给{recipient}")

            if budget:
                if budget.get("min", 0) <= product["price"] <= budget.get("max", 999999):
                    score += 25
                    reasons.append(f"在预算范围内")
                else:
                    continue
            else:
                score += 10

            if style and style in product.get("tags", []):
                score += 10
                reasons.append(f"符合「{style}」风格")

            for pref in preferences:
                if pref in product.get("tags", []) or pref in product["name"]:
                    score += 5

            if price_sensitive or price_sensitivity == "high":
                if product["price"] < 200:
                    score += 10
                    reasons.append("价格实惠")
            elif quality_focus or price_sensitivity == "low":
                if product["rating"] >= 4.8:
                    score += 10
                    reasons.append("高品质保证")

            score += product["sales"] / 10000
            score += (product["rating"] - 4.0) * 10

            product_with_score = product.copy()
            product_with_score["match_score"] = round(score, 2)
            product_with_score["match_reasons"] = reasons
            results.append(product_with_score)

        results.sort(key=lambda x: x["match_score"], reverse=True)
        return results[:20]

    def _match_category(self, product: Dict[str, Any], category: str) -> bool:
        if product["category"] == category:
            return True
        category_keywords = {
            "礼物": ["礼盒", "礼品", "精致", "浪漫"],
            "茶叶": ["茶", "茶杯", "茶具"],
        }
        keywords = category_keywords.get(category, [])
        return any(k in product["name"] or k in product.get("tags", []) for k in keywords)

    def _match_recipient(self, product: Dict[str, Any], recipient: str) -> bool:
        recipient_preferences = {
            "妈妈": ["护肤", "养生", "健康", "家居", "实用"],
            "爸爸": ["实用", "健康", "茶", "酒"],
            "女朋友": ["浪漫", "精致", "美妆", "首饰"],
            "男朋友": ["实用", "数码", "运动", "游戏"],
            "闺蜜": ["美妆", "精致", "可爱", "时尚"],
            "朋友": ["实用", "有趣", "创意"],
            "长辈": ["养生", "健康", "实用", "品质"],
            "老师": ["文创", "精致", "品质", "钢笔"],
        }
        prefs = recipient_preferences.get(recipient, [])
        return any(p in product.get("tags", []) or p in product["name"] for p in prefs)

    def get_all_products(self) -> List[Dict[str, Any]]:
        return self.products
