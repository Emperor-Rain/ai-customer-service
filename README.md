# ⚡ AI智能客服系统

基于 Python + FastAPI 的多模型AI智能客服系统，支持 DeepSeek / 智谱GLM / 通义千问 等多家大模型 API，提供流式对话、Prompt模板管理、对话历史等功能。

![Python](https://img.shields.io/badge/Python-3.9+-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi)
![License](https://img.shields.io/badge/License-MIT-green)

## ✨ 功能特性

- **多模型支持** — DeepSeek、智谱GLM、通义千问，一键切换
- **流式输出** — SSE打字机效果，实时查看生成内容
- **Prompt模板** — 预置客服/技术支持场景模板，支持自定义
- **对话历史** — SQLite持久化存储，随时回溯
- **暗色科技风** — 沉浸式聊天界面，观感舒适
- **OpenAI兼容** — 统一调用接口，方便扩展新模型

## 🚀 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/your-username/ai-customer-service.git
cd ai-customer-service
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置API Key

```bash
cp .env.example .env
# 编辑 .env 填入你的API Key
```

> 至少配置一个模型的API Key即可运行

### 4. 启动服务

```bash
python main.py
```

访问 http://localhost:8000 即可使用

## 📁 项目结构

```
ai-customer-service/
├── main.py                   # FastAPI入口
├── config.py                 # 配置管理
├── models/
│   ├── llm_client.py         # 大模型统一调用客户端
│   └── schemas.py            # 数据模型
├── services/
│   ├── chat_service.py       # 对话核心逻辑
│   ├── prompt_service.py     # Prompt模板管理
│   └── history_service.py    # 对话历史管理
├── routers/
│   ├── chat.py               # 聊天API
│   ├── prompts.py            # 模板API
│   └── history.py            # 历史API
├── static/
│   ├── index.html            # 聊天页面
│   ├── css/style.css         # 暗色科技风样式
│   └── js/app.js             # 前端交互
├── data/prompts/             # Prompt模板
└── tests/
```

## 🔌 API接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /api/chat | 流式聊天（SSE） |
| GET | /api/models | 可用模型列表 |
| GET | /api/prompts | 模板列表 |
| POST | /api/prompts | 创建模板 |
| PUT | /api/prompts/{id} | 更新模板 |
| DELETE | /api/prompts/{id} | 删除模板 |
| GET | /api/history | 会话列表 |
| GET | /api/history/{id} | 会话详情 |
| DELETE | /api/history/{id} | 删除会话 |

## 🛠 技术栈

- **后端**: Python 3.9 + FastAPI + Uvicorn
- **前端**: 原生 HTML/CSS/JS
- **数据存储**: SQLite (aiosqlite)
- **大模型**: DeepSeek / 智谱GLM / 通义千问 (OpenAI兼容接口)
- **流式输出**: SSE (sse-starlette)

## 📄 License

MIT License
