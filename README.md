# 悟 / Zen

> 一款面向中国大陆的极简哲学开导 App。界面中心一个「悟」字，用户写下此刻的困惑，得到一句东西方经典哲学的映照与引导，并可层层深入、自悟。

## 文档
- [`PRD.md`](PRD.md) — 产品需求规格（20 项核心决策、卡片 schema、路线图）
- [`DETAILS.md`](DETAILS.md) — 待定项细化（免费额度 / 危机检测 + 热线 / 订阅价 / 语料规范 / DeepSeek prompt 模板 / 全局配置）

## 仓库结构
```
Zen/
├── PRD.md          # 产品规格
├── DETAILS.md      # 细化规格
└── backend/        # FastAPI + pgvector 后端骨架（详见 backend/README.md）
```
未来新增：`app/`（Flutter 客户端）。

## 后端快速开始
见 [`backend/README.md`](backend/README.md)。核心特性：
- **薄客户端架构**：危机检测 → 两段式检索 → 模式映照/深入/归纳 全在后端
- **零留存**：不存任何用户私密困惑；深入多轮上下文仅内存 + TTL
- **零外部依赖也能跑**：未配置 DeepSeek / embedding 时自动启用 dev stub
- 内置 30 张校验过的样板语料（道家 / 禅宗 / 斯多葛 / 存在主义）

## 技术栈
| 层 | 选型 |
|----|------|
| 客户端 | Flutter（双端，待开发） |
| 后端 | Python + FastAPI |
| 数据/向量 | PostgreSQL + pgvector |
| LLM | DeepSeek |
| Embedding | bge-m3 / bge-large-zh（境内） |

## ⚠️ 上线前须核实
- 危机热线号码有效性（见 `DETAILS.md` §2.3）
- 生成式 AI 服务备案须落企业主体（个人开发者无法完成）
