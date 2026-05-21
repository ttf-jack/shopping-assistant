from typing import Any, Dict, List
from .base import BaseAgent


class IntentAgent(BaseAgent):
    KEYWORD_SCENE = ["送", "给", "买给", "送给", "给"]
    KEYWORD_BUDGET = ["预算", "价格", "不超过", "不超过", "大概", "左右", "元", "块"]
    KEYWORD_STYLE = ["风格", "款式", "样子", "好看", "漂亮", "简约", "时尚"]
    KEYWORD_RECIPIENT = ["妈妈", "爸爸", "老公", "老婆", "男朋友", "女朋友", "闺蜜", "朋友", "长辈", "老师"]
    KEYWORD_QUALITY = ["质量", "品质", "好", "高级", "耐用"]
    KEYWORD_PRICE_SENSITIVE = ["便宜", "实惠", "划算", "省钱", "优惠", "打折", "经济"]

    def __init__(self):
        super().__init__(
            name="IntentAgent",
            description="意图理解Agent - 解析用户自然语言输入，提取结构化需求标签"
        )

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        user_input = context.get("user_input", "")
        self.log(f"解析用户输入: {user_input}")

        intent_tags = self._extract_intent(user_input)
        self.log(f"提取到标签: {intent_tags}")

        context["intent_tags"] = intent_tags
        context["intent_confidence"] = self._calculate_confidence(intent_tags)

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
            "quality_focus": False,
            "price_sensitive": False,
            "product_category": None,
            "preferences": []
        }

        for keyword in self.KEYWORD_RECIPIENT:
            if keyword in text:
                tags["recipient"] = keyword
                break

        for keyword in self.KEYWORD_SCENE:
            if keyword in text:
                tags["scene"] = self._infer_scene(text)
                break

        budget = self._extract_budget(text)
        if budget:
            tags["budget"] = budget

        for keyword in self.KEYWORD_STYLE:
            if keyword in text:
                tags["style"] = keyword
                break

        if any(k in text for k in self.KEYWORD_QUALITY):
            tags["quality_focus"] = True

        if any(k in text for k in self.KEYWORD_PRICE_SENSITIVE):
            tags["price_sensitive"] = True

        tags["product_category"] = self._infer_category(text)

        return tags

    def _infer_scene(self, text: str) -> str:
        scenes = {
            "生日": ["生日", "生日快乐", "诞辰"],
            "节日": ["节日", "过年", "中秋", "端午", "情人节", "七夕", "母亲节", "父亲节", "圣诞"],
            "纪念日": ["纪念日", "结婚纪念", "相识"],
            "日常": ["日常", "平常", "平时", "随便"],
            "探病": ["探病", "看望", "生病"],
            "乔迁": ["乔迁", "搬家", "新居"],
        }
        for scene, keywords in scenes.items():
            if any(k in text for k in keywords):
                return scene
        return "日常"

    def _extract_budget(self, text: str) -> Optional[Dict[str, Any]]:
        import re
        patterns = [
            r"预算\s*[:：]?\s*(\d+)\s*-?\s*(\d+)?\s*元",
            r"价格\s*[:：]?\s*(\d+)\s*-?\s*(\d+)?\s*元",
            r"(\d+)\s*元\s*左右",
            r"不超过\s*(\d+)\s*元",
            r"(\d+)\s*-\s*(\d+)\s*元",
            r"(\d+)块",
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                groups = match.groups()
                if len(groups) == 2 and groups[1]:
                    return {"min": int(groups[0]), "max": int(groups[1])}
                elif len(groups) == 1:
                    return {"min": 0, "max": int(groups[0])}
        return None

    def _infer_category(self, text: str) -> str:
        categories = {
            "礼物": ["礼物", "送人", "礼品"],
            "服饰": ["衣服", "服装", "裙子", "裤子", "T恤", "外套", "穿搭"],
            "数码": ["手机", "电脑", "平板", "耳机", "音箱", "相机", "数码"],
            "美妆": ["化妆品", "护肤品", "口红", "面膜", "美妆", "护肤"],
            "食品": ["零食", "食品", "特产", "小吃", "水果", "营养品"],
            "家居": ["家具", "家居", "收纳", "装饰", "摆件", "抱枕"],
            "运动": ["运动", "健身", "跑步", "瑜伽", "球类", "户外"],
            "图书": ["书", "图书", "书籍", "阅读"],
            "母婴": ["母婴", "奶粉", "尿裤", "玩具", "童装"],
            "茶叶": ["茶", "茶叶", "茶具", "茶杯"],
        }
        for category, keywords in categories.items():
            if any(k in text for k in keywords):
                return category
        return "通用"

    def _calculate_confidence(self, tags: Dict[str, Any]) -> float:
        score = 0.5
        if tags["recipient"]:
            score += 0.15
        if tags["scene"]:
            score += 0.1
        if tags["budget"]:
            score += 0.1
        if tags["style"]:
            score += 0.05
        if tags["product_category"]:
            score += 0.1
        return min(score, 1.0)

    def _is_ambiguous(self, tags: Dict[str, Any]) -> bool:
        required_fields = ["recipient", "product_category"]
        missing_count = sum(1 for field in required_fields if not tags.get(field) or tags.get(field) == "通用")
        return missing_count >= 1 and not tags.get("budget")

    def _generate_clarification_questions(self, tags: Dict[str, Any]) -> List[str]:
        questions = []
        if not tags.get("recipient") or tags.get("recipient") == "通用":
            questions.append("请问是送给谁的呢？（如：妈妈、朋友、同事）")
        if not tags.get("budget"):
            questions.append("您的预算大概是多少呢？（如：100元以内、200-500元）")
        if not tags.get("scene") or tags.get("scene") == "日常":
            questions.append("有什么特殊的场合需求吗？（如：生日、节日、日常送礼）")
        if not questions:
            questions.append("您还有其他什么特别的要求吗？")
        return questions
