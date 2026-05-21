#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
智慧购物小助手 - 多Agent协作电商导购系统
运行方式: python shopping_server.py
然后访问: http://localhost:8080
"""

import re
import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from typing import Any, Dict, List, Optional
from datetime import datetime


class IntentAgent:
    def __init__(self):
        self.name = "IntentAgent"
        self.recipient_keywords = ["妈妈", "爸爸", "老公", "老婆", "男朋友", "女朋友", "闺蜜", "朋友", "长辈", "老师"]
        self.scene_keywords = ["生日", "节日", "纪念日", "日常", "探病", "乔迁"]
        self.festival_recipient_map = {
            "父亲节": "爸爸",
            "母亲节": "妈妈",
            "教师节": "老师",
            "情人节": "女朋友",
            "七夕": "女朋友",
            "妇女节": "妈妈",
            "重阳节": "长辈",
            "圣诞节": "朋友",
            "春节": "长辈",
        }
        self.price_keywords = ["便宜", "实惠", "划算", "省钱", "优惠", "打折", "经济"]

    def process(self, context):
        user_input = context.get("user_input", "")
        intent_tags = self._extract_intent(user_input)
        context["intent_tags"] = intent_tags
        
        if not intent_tags.get("recipient") and not intent_tags.get("budget"):
            context["needs_clarification"] = True
            context["clarification_questions"] = self._get_questions(intent_tags)
        else:
            context["needs_clarification"] = False
        return context

    def _extract_intent(self, text):
        tags = {
            "original_text": text,
            "scene": None,
            "recipient": None,
            "budget": None,
            "price_sensitive": False,
            "product_category": self._infer_category(text),
        }
        
        for kw in self.recipient_keywords:
            if kw in text:
                tags["recipient"] = kw
                break

        if not tags["recipient"]:
            for festival, recipient in self.festival_recipient_map.items():
                if festival in text:
                    tags["recipient"] = recipient
                    tags["scene"] = "节日"
                    break

        for kw in self.scene_keywords:
            if kw in text:
                tags["scene"] = kw
                break
        
        budget = self._extract_budget(text)
        if budget:
            tags["budget"] = budget
        
        if any(k in text for k in self.price_keywords):
            tags["price_sensitive"] = True
        
        return tags

    def _extract_budget(self, text):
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

    def _infer_category(self, text):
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

    def _get_questions(self, tags):
        questions = []
        if not tags.get("recipient"):
            questions.append("请问是送给谁的呢？（如：妈妈、朋友、同事）")
        if not tags.get("budget"):
            questions.append("您的预算大概是多少呢？（如：100元以内、200-500元）")
        if not questions:
            questions.append("您还有其他什么特别的要求吗？")
        return questions


class RetrievalAgent:
    def __init__(self):
        self.name = "RetrievalAgent"
        self.products = [
            {"id": 1, "name": "故宫文创古风香薰蜡烛礼盒", "category": "家居", "price": 168, "sales": 856, "rating": 4.8, "tags": ["古风", "香氛", "礼盒"]},
            {"id": 2, "name": "SK-II护肤精华露神仙水", "category": "美妆", "price": 899, "sales": 12000, "rating": 4.9, "tags": ["护肤", "高端"]},
            {"id": 3, "name": "小米手环8 运动手环", "category": "数码", "price": 299, "sales": 5000, "rating": 4.7, "tags": ["运动", "健康"]},
            {"id": 4, "name": "三只松鼠坚果礼盒", "category": "食品", "price": 89, "sales": 20000, "rating": 4.8, "tags": ["零食", "健康", "礼盒"]},
            {"id": 5, "name": "野兽派告白密码香氛礼盒", "category": "家居", "price": 259, "sales": 3200, "rating": 4.7, "tags": ["香氛", "礼盒", "浪漫"]},
            {"id": 6, "name": "飞利浦电动牙刷", "category": "个护", "price": 399, "sales": 8900, "rating": 4.8, "tags": ["口腔护理", "实用"]},
            {"id": 7, "name": "华为FreeBuds 5i耳机", "category": "数码", "price": 549, "sales": 6500, "rating": 4.7, "tags": ["耳机", "降噪"]},
            {"id": 8, "name": "奥克斯迷你加湿器", "category": "家居", "price": 59, "sales": 15000, "rating": 4.5, "tags": ["加湿器", "实用"]},
            {"id": 9, "name": "膳魔师保温杯", "category": "家居", "price": 178, "sales": 9800, "rating": 4.9, "tags": ["保温杯", "实用", "品质"]},
            {"id": 10, "name": "故宫文创翠玉白菜便签夹", "category": "家居", "price": 45, "sales": 2100, "rating": 4.6, "tags": ["文创", "精致"]},
            {"id": 11, "name": "LAMY狩猎者钢笔礼盒", "category": "文具", "price": 288, "sales": 4500, "rating": 4.7, "tags": ["钢笔", "礼品"]},
            {"id": 12, "name": "百草味零食大礼包", "category": "食品", "price": 68, "sales": 25000, "rating": 4.6, "tags": ["零食", "实惠"]},
            {"id": 13, "name": "施华洛世奇手链", "category": "饰品", "price": 699, "sales": 3800, "rating": 4.5, "tags": ["手链", "轻奢"]},
            {"id": 14, "name": "蓓慈全自动足浴盆", "category": "家居", "price": 299, "sales": 5600, "rating": 4.7, "tags": ["足浴盆", "养生"]},
            {"id": 15, "name": "Apple AirPods Pro 2", "category": "数码", "price": 1799, "sales": 15000, "rating": 4.9, "tags": ["耳机", "苹果", "高端"]},
            {"id": 16, "name": "网易严选人体工学腰垫", "category": "家居", "price": 99, "sales": 7200, "rating": 4.7, "tags": ["腰垫", "办公"]},
            {"id": 17, "name": "小罐茶特级铁观音", "category": "茶叶", "price": 198, "sales": 3400, "rating": 4.8, "tags": ["茶叶", "清香"]},
            {"id": 18, "name": "大英博物馆安德森猫摆件", "category": "家居", "price": 139, "sales": 2800, "rating": 4.7, "tags": ["摆件", "文创"]},
        ]

    def process(self, context):
        intent_tags = context.get("intent_tags", {})
        filtered = self._filter_products(intent_tags)
        context["candidate_products"] = filtered
        return context

    def _filter_products(self, intent_tags):
        category = intent_tags.get("product_category", "通用")
        budget = intent_tags.get("budget")
        recipient = intent_tags.get("recipient")
        results = []

        for product in self.products:
            score = 0
            reasons = []

            if category != "通用" and product["category"] == category:
                score += 30
                reasons.append("匹配品类")

            if recipient:
                if self._match_recipient(product, recipient):
                    score += 20
                    reasons.append("适合送给" + recipient)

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

    def _match_recipient(self, product, recipient):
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

    def get_all_products(self):
        return self.products


class RecommendAgent:
    def __init__(self):
        self.name = "RecommendAgent"

    def process(self, context):
        candidates = context.get("candidate_products", [])
        intent_tags = context.get("intent_tags", {})

        recommendations = []
        for p in candidates[:8]:
            p["recommendation_reason"] = self._generate_reason(p, intent_tags)
            recommendations.append(p)

        context["recommendations"] = recommendations
        return context

    def _generate_reason(self, product, intent_tags):
        recipient = intent_tags.get("recipient", "朋友")
        reasons = ["适合送给" + recipient]

        if product["rating"] >= 4.9:
            reasons.append("口碑极佳")
        elif product["rating"] >= 4.7:
            reasons.append("好评如潮")

        if product["sales"] > 5000:
            reasons.append("销量" + str(product["sales"]) + "+")

        return "，".join(reasons)


class DialogueAgent:
    def __init__(self):
        self.name = "DialogueAgent"

    def process(self, context):
        dialogue_state = context.get("dialogue_state", "init")

        if dialogue_state == "init":
            context["dialogue_response"] = self._get_greeting()
            context["dialogue_state"] = "awaiting_input"
        elif context.get("needs_clarification"):
            questions = context.get("clarification_questions", [])
            context["dialogue_response"] = "为了给你更精准的推荐，请帮我补充：\n" + "\n".join("* " + q for q in questions)
        else:
            recommendations = context.get("recommendations", [])
            if recommendations:
                context["dialogue_response"] = self._format_recommendations(recommendations)
            else:
                context["dialogue_response"] = "抱歉，暂未找到合适的商品~"

        return context

    def _get_greeting(self):
        return """你好呀！我是智慧购物小助手

告诉我你想找什么，比如：
* 推荐送妈妈的生日礼物
* 帮我找适合送闺蜜的礼物，预算200元
* 有什么实用的父亲节礼物

快来试试吧！"""

    def _format_recommendations(self, products):
        lines = ["为你精选了以下好物，快来看看吧！"]
        for i, p in enumerate(products, 1):
            tags = " | ".join(p.get("tags", [])[:3])
            lines.append(str(i) + ". " + p["name"])
            lines.append("   价格：" + str(p["price"]) + "元 | 评分：" + str(p["rating"]) + " | 销量：" + str(p["sales"]))
            lines.append("   标签：" + tags)
            lines.append("   推荐理由：" + (p.get("recommendation_reason", "综合推荐")))
        lines.append("\n输入商品序号可以了解详情，或说'换一批'获取更多推荐~")
        return "\n".join(lines)


class AgentCoordinator:
    def __init__(self):
        self.intent_agent = IntentAgent()
        self.retrieval_agent = RetrievalAgent()
        self.recommend_agent = RecommendAgent()
        self.dialogue_agent = DialogueAgent()

    def process(self, user_input, feedback=""):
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

        except Exception as e:
            context["dialogue_response"] = "出了点小问题，请再试一次~"

        return context


class ShoppingHandler(BaseHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        self.coordinator = AgentCoordinator()
        super().__init__(*args, **kwargs)

    def _send_response(self, data, status=200, content_type="application/json"):
        self.send_response(status)
        self.send_header("Content-Type", content_type + "; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        if content_type == "application/json":
            self.wfile.write(json.dumps(data, ensure_ascii=False).encode("utf-8"))
        else:
            self.wfile.write(data.encode("utf-8"))

    def do_OPTIONS(self):
        self._send_response({}, 200)

    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            self._send_response(self._get_html(), content_type="text/html")
        elif self.path == "/api/products":
            products = self.coordinator.retrieval_agent.get_all_products()
            self._send_response({"code": 200, "data": products})
        elif self.path == "/api/welcome":
            welcome = self.coordinator.dialogue_agent._get_greeting()
            self._send_response({"code": 200, "data": {"message": welcome}})
        else:
            self._send_response({"code": 404, "message": "Not Found"}, 404)

    def do_POST(self):
        if self.path == "/api/chat":
            try:
                content_length = int(self.headers.get("Content-Length", 0))
                body = self.rfile.read(content_length).decode("utf-8")
                data = json.loads(body)
                user_input = data.get("user_input", "")
                feedback = data.get("feedback", "")

                result = self.coordinator.process(user_input, feedback)

                response = {
                    "code": 200,
                    "data": {
                        "dialogue_response": result.get("dialogue_response", ""),
                        "recommendations": result.get("recommendations", []),
                        "needs_clarification": result.get("needs_clarification", False),
                        "clarification_questions": result.get("clarification_questions", []),
                        "intent_tags": result.get("intent_tags", {}),
                    }
                }
                self._send_response(response)
            except Exception as e:
                self._send_response({"code": 500, "message": str(e)}, 500)
        else:
            self._send_response({"code": 404, "message": "Not Found"}, 404)

    def _get_html(self):
        return """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>智慧购物小助手</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            flex-direction: column;
        }
        .header {
            background: rgba(255,255,255,0.95);
            padding: 1rem 2rem;
            box-shadow: 0 2px 20px rgba(0,0,0,0.1);
            text-align: center;
        }
        .header h1 {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-size: 1.8rem;
        }
        .main {
            flex: 1;
            max-width: 800px;
            margin: 0 auto;
            padding: 2rem;
            width: 100%;
        }
        .chat-container {
            background: rgba(255,255,255,0.95);
            border-radius: 20px;
            padding: 1.5rem;
            box-shadow: 0 10px 40px rgba(0,0,0,0.1);
            min-height: 400px;
            display: flex;
            flex-direction: column;
        }
        .messages {
            flex: 1;
            overflow-y: auto;
            margin-bottom: 1rem;
        }
        .message {
            margin-bottom: 1rem;
            max-width: 80%;
        }
        .message.user { margin-left: auto; }
        .message.bot { margin-right: auto; }
        .message-content {
            padding: 1rem 1.5rem;
            border-radius: 18px;
            line-height: 1.6;
        }
        .message.user .message-content {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border-bottom-right-radius: 4px;
        }
        .message.bot .message-content {
            background: #f0f0f0;
            color: #333;
            border-bottom-left-radius: 4px;
        }
        .input-container {
            display: flex;
            gap: 1rem;
            padding-top: 1rem;
            border-top: 1px solid #eee;
        }
        .input-field {
            flex: 1;
            padding: 0.75rem 1.5rem;
            border: 2px solid #e0e0e0;
            border-radius: 25px;
            font-size: 1rem;
            outline: none;
        }
        .input-field:focus { border-color: #667eea; }
        .send-btn {
            padding: 0.75rem 2rem;
            border: none;
            border-radius: 25px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            font-size: 1rem;
            cursor: pointer;
        }
        .send-btn:disabled { opacity: 0.6; cursor: not-allowed; }
        .recommendations {
            background: rgba(255,255,255,0.95);
            border-radius: 20px;
            padding: 1.5rem;
            margin-top: 1.5rem;
            box-shadow: 0 10px 40px rgba(0,0,0,0.1);
        }
        .product-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
            gap: 1rem;
        }
        .product-card {
            background: white;
            border-radius: 12px;
            padding: 1rem;
            border: 1px solid #eee;
            cursor: pointer;
        }
        .product-card:hover { border-color: #667eea; }
        .product-name { font-weight: bold; margin-bottom: 0.5rem; }
        .product-meta { font-size: 0.9rem; color: #666; margin-bottom: 0.5rem; }
        .product-reason { font-size: 0.85rem; color: #888; }
        .product-tags { display: flex; flex-wrap: wrap; gap: 0.25rem; margin-top: 0.5rem; }
        .tag {
            font-size: 0.75rem;
            padding: 0.2rem 0.5rem;
            background: #f0f0f0;
            border-radius: 4px;
            color: #666;
        }
        .quick-queries {
            display: flex;
            flex-wrap: wrap;
            gap: 0.75rem;
            margin-bottom: 1rem;
        }
        .quick-btn {
            padding: 0.5rem 1rem;
            border: 1px solid #667eea;
            border-radius: 20px;
            background: white;
            color: #667eea;
            font-size: 0.9rem;
            cursor: pointer;
        }
        .quick-btn:hover {
            background: #667eea;
            color: white;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>🛒 智慧购物小助手</h1>
        <p style="color: #666; font-size: 0.9rem;">多Agent协作的智能导购系统</p>
    </div>

    <div class="main">
        <div class="chat-container">
            <div class="messages" id="messages">
                <div class="message bot">
                    <div class="message-content" id="typing">正在加载...</div>
                </div>
            </div>
            
            <div class="quick-queries">
                <button class="quick-btn" onclick="sendMsg('推荐送妈妈的生日礼物')">送妈妈生日礼物</button>
                <button class="quick-btn" onclick="sendMsg('帮我找适合送闺蜜的礼物，预算200元')">送闺蜜礼物</button>
                <button class="quick-btn" onclick="sendMsg('有什么实用的父亲节礼物')">父亲节礼物</button>
                <button class="quick-btn" onclick="sendMsg('200元以内送老师的礼物')">送老师礼物</button>
            </div>

            <div class="input-container">
                <input type="text" id="inputField" class="input-field" placeholder="输入你想找的商品..." onkeyup="handleKeyup(event)">
                <button class="send-btn" id="sendBtn" onclick="sendMsg()">发送</button>
            </div>
        </div>

        <div class="recommendations" id="recommendations" style="display: none;">
            <h3>✨ 为你推荐</h3>
            <div class="product-grid" id="productGrid"></div>
        </div>
    </div>

    <script>
        const messagesDiv = document.getElementById('messages');
        const inputField = document.getElementById('inputField');
        const sendBtn = document.getElementById('sendBtn');
        const recommendations = document.getElementById('recommendations');
        const productGrid = document.getElementById('productGrid');
        const typing = document.getElementById('typing');

        async function loadWelcome() {
            try {
                const res = await fetch('/api/welcome');
                const data = await res.json();
                typing.textContent = data.data.message;
            } catch (e) {
                typing.textContent = '你好呀！我是智慧购物小助手，告诉我你想找什么~';
            }
        }

        async function sendMsg(text) {
            const userInput = text || inputField.value.trim();
            if (!userInput) return;

            inputField.value = '';
            sendBtn.disabled = true;

            addMessage('user', userInput);
            recommendations.style.display = 'none';

            try {
                const res = await fetch('/api/chat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ user_input: userInput })
                });
                const data = await res.json();

                if (data.code === 200) {
                    addMessage('bot', data.data.dialogue_response);

                    if (data.data.recommendations && data.data.recommendations.length > 0) {
                        showRecommendations(data.data.recommendations);
                    }
                }
            } catch (e) {
                addMessage('bot', '抱歉，出了点小问题，请再试一次~');
            } finally {
                sendBtn.disabled = false;
            }
        }

        function addMessage(role, content) {
            const messageDiv = document.createElement('div');
            messageDiv.className = 'message ' + role;
            const contentDiv = document.createElement('div');
            contentDiv.className = 'message-content';
            contentDiv.innerHTML = content.replace(/\\n/g, '<br>');
            messageDiv.appendChild(contentDiv);
            messagesDiv.appendChild(messageDiv);
            messagesDiv.scrollTop = messagesDiv.scrollHeight;
        }

        function showRecommendations(products) {
            productGrid.innerHTML = '';
            
            products.forEach(product => {
                const card = document.createElement('div');
                card.className = 'product-card';
                card.innerHTML = `
                    <div class="product-name">${product.name}</div>
                    <div class="product-meta">
                        <span style="color: #e91e63; font-weight: bold;">¥${product.price}</span>
                        <span style="margin-left: 1rem;">评分：${product.rating}</span>
                        <span style="margin-left: 1rem;">销量：${product.sales}</span>
                    </div>
                    <div class="product-reason">${product.recommendation_reason || '综合推荐'}</div>
                    <div class="product-tags">
                        ${product.tags.slice(0, 3).map(tag => '<span class=\"tag\">' + tag + '</span>').join('')}
                    </div>
                `;
                card.onclick = () => sendMsg('我想了解「' + product.name + '」');
                productGrid.appendChild(card);
            });

            recommendations.style.display = 'block';
        }

        function handleKeyup(event) {
            if (event.key === 'Enter') {
                sendMsg();
            }
        }

        loadWelcome();
    </script>
</body>
</html>
"""


def main():
    import os
    port = int(os.environ.get("PORT", 8080))
    server_address = ('0.0.0.0', port)
    httpd = HTTPServer(server_address, ShoppingHandler)
    print("智慧购物小助手服务器启动")
    print(f"访问地址: http://localhost:{port}")
    print("按 Ctrl+C 停止服务器")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n服务器已停止")
        httpd.server_close()


if __name__ == "__main__":
    main()
