<div align="center">

# IntervAI

AI 面试辅助平台

![Vue](https://img.shields.io/badge/Vue-3.5-4FC08D?logo=vue.js&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.110-009688?logo=fastapi&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-8.0-4479A1?logo=mysql&logoColor=white)
![Redis](https://img.shields.io/badge/Redis-5.0-DC382D?logo=redis&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-1.3-1C3C3C?logo=langchain&logoColor=white)
![DeepSeek](https://img.shields.io/badge/DeepSeek-API-536DFE?logo=openai&logoColor=white)

*让普通人也有路可走。*

</div>

---

## 简介

IntervAI 是一个面向求职者的 **AI 模拟面试练习平台**。选择目标岗位和技术栈，上传简历，AI 面试官将进行多轮真实对话——追问、评价、改进建议，帮你在真正面试前做好准备。

## 功能

- **AI 模拟面试** — LangChain + DeepSeek 构建面试官角色，多轮追问，自动生成评价
- **流式对话** — SSE 实时逐字输出，ChatGPT 式交互体验
- **简历解析** — 上传 PDF / Word / Markdown，AI 围绕简历项目经历针对性提问
- **面试题库** — 题目 CRUD 管理，支持文件批量导入，AI 自动切割分类
- **报告中心** — 累计面试次数、总练习时长、最近面试时间线
- **岗位定制** — 前端 / 后端 / 数据分析 / 产品经理等多岗位，技术栈可多选

## 技术栈

| 层级 | 技术 | 说明 |
| :--- | :--- | :--- |
| 前端框架 | Vue 3 + Vite | Composition API，组件化开发 |
| 状态管理 | Pinia | Vue 3 官方推荐 |
| 路由 | Vue Router 4 | 嵌套路由 |
| UI 组件 | Element Plus | 统一 UI 风格 |
| HTTP | Axios + Fetch (SSE) | 拦截器封装 + 流式读取 |
| 后端框架 | FastAPI | 异步支持，自动 Swagger 文档 |
| ORM | SQLAlchemy 2.0 | 模型定义，启动自动建表 |
| 数据库 | MySQL 8.0 | 关系型数据存储 |
| 缓存 | Redis | 会话上下文缓存 |
| AI 编排 | LangChain | Prompt 模板 + 对话链管理 |
| AI 模型 | DeepSeek | 流式对话 / 试题切割 / 简历解析 |
| 文件解析 | PyMuPDF / python-docx | PDF / Word / Markdown 提取 |

## 项目结构

```
intervAI/
├── frontend/                  # Vue 3 前端
│   └── src/
│       ├── views/             # 页面组件
│       │   ├── Home.vue       #   首页
│       │   ├── Questions.vue  #   面试题库
│       │   ├── MockInterview.vue  # 模拟面试（核心）
│       │   ├── Reports.vue    #   报告中心
│       │   └── Help.vue       #   帮助与反馈
│       ├── router/            # 路由配置
│       ├── stores/            # Pinia 状态管理
│       ├── api/               # Axios 封装
│       ├── App.vue
│       └── main.js
├── backend/                   # FastAPI 后端
│   ├── models/                # ORM 模型
│   ├── routers/               # API 路由
│   ├── services/              # AI 服务 & 文件解析
│   ├── config.py              # 配置管理
│   ├── database.py            # 数据库引擎
│   └── main.py                # 应用入口
└── .env.example               # 环境变量模板
```

## 快速开始

### 环境要求

| 环境 | 版本 |
| :--- | :--- |
| Node.js | ≥ 18 |
| Python | ≥ 3.10 |
| MySQL | ≥ 8.0 |
| Redis | ≥ 5.0 |

### 1. 启动 MySQL & Redis

确保 MySQL 和 Redis 已运行（默认端口 `3306` / `6379`）。

### 2. 配置环境变量

```bash
cp .env.example .env
```

编辑 `.env`，填入配置：

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=intervai

REDIS_HOST=localhost
REDIS_PORT=6379

DEEPSEEK_API_KEY=sk-your-api-key
DEEPSEEK_MODEL=deepseek-chat
```

### 3. 启动后端

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

后端运行在 `http://localhost:8000`，启动时自动建表。  
Swagger 文档：`http://localhost:8000/docs`

### 4. 启动前端

```bash
cd frontend
npm install
npm run dev
```

前端运行在 `http://localhost:5173`，API 请求自动代理到后端。

## API

| 模块 | 方法 | 路径 | 说明 |
| :--- | :--- | :--- | :--- |
| 题库 | `GET` | `/api/questions` | 分页查询，支持筛选搜索 |
| 题库 | `POST` | `/api/questions` | 新增题目 |
| 题库 | `PUT` | `/api/questions/{id}` | 编辑题目 |
| 题库 | `DELETE` | `/api/questions/{id}` | 删除题目 |
| 题库 | `POST` | `/api/questions/import` | 上传文件，AI 切割预览 |
| 面试 | `POST` | `/api/interviews` | 创建面试，返回 AI 开场 |
| 面试 | `POST` | `/api/interviews/{id}/chat` | SSE 流式对话 |
| 面试 | `POST` | `/api/interviews/{id}/end` | 结束面试，AI 评价 |
| 面试 | `GET` | `/api/interviews/{id}/messages` | 对话历史 |
| 报告 | `GET` | `/api/reports/stats` | 累计统计 |
| 报告 | `GET` | `/api/reports/recent` | 最近 5 次面试 |

## License

[MIT](LICENSE)
