# 智慧购物小助手

多 Agent 协作的智能电商导购系统，通过自然语言理解用户送礼需求，自动匹配商品并给出个性化推荐。

## 功能特性

- **自然语言理解** — 输入"推荐送妈妈的生日礼物，预算300元"，自动识别收礼人、场景、预算
- **智能商品检索** — 根据意图标签从商品库中筛选，综合评分、销量、品类匹配度排序
- **节日识别** — 支持父亲节、母亲节、教师节、情人节等节日，自动推断送礼对象
- **个性化推荐** — 为每个商品生成推荐理由，支持"换一批"和商品对比
- **追问澄清** — 信息不足时主动追问收礼人和预算，而非盲目推荐

## 系统架构

```
用户输入
  │
  ▼
┌─────────────┐     ┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│ IntentAgent │ ──▶ │RetrievalAgent│ ──▶ │RecommendAgent│ ──▶ │DialogueAgent │
│  意图解析    │     │   商品检索    │     │   决策推荐    │     │   对话交互    │
└─────────────┘     └──────────────┘     └──────────────┘     └──────────────┘
```

| Agent | 职责 |
|-------|------|
| IntentAgent | 解析用户输入，提取收礼人、场景、预算、品类等意图标签 |
| RetrievalAgent | 根据意图标签筛选商品，计算匹配分数并排序 |
| RecommendAgent | 为候选商品生成推荐理由 |
| DialogueAgent | 组装回复内容，管理对话状态 |

## 快速开始

### 方式一：Web 服务（推荐）

```bash
python shopping_server.py
```

浏览器打开 http://localhost:8080 即可使用。

### 方式二：命令行交互

```bash
python run_shopping_assistant.py
```

## 项目结构

```
shopping_assistant/
├── shopping_server.py          # Web 服务（含内嵌前端页面）
├── run_shopping_assistant.py   # 命令行交互版本
├── backend/                    # Django 后端（扩展版本）
│   ├── agents/                 # Agent 实现
│   ├── api/                    # API 接口
│   └── shopping_assistant/     # Django 配置
├── frontend/                   # Vue 3 前端（扩展版本）
│   ├── src/
│   └── package.json
└── render.yaml                 # 部署配置
```

## 使用示例

```
你: 推荐送妈妈的生日礼物，预算300元

小助手: 为你精选了以下好物，快来看看吧！

1. 蓓慈全自动足浴盆
   💰 ¥299 | ⭐ 4.7 | 📦 已售5600
   💡 适合送给妈妈，好评如潮，销量5600+

2. 膳魔师保温杯
   💰 ¥178 | ⭐ 4.9 | 📦 已售9800
   💡 适合送给妈妈，口碑极佳，销量9800+
```

## 技术栈

- **后端**: Python（标准库 http.server / Django）
- **前端**: Vue 3 + Vite + Axios
- **部署**: 支持 Render / PythonAnywhere 等平台

## License

MIT
