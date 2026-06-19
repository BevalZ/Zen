# 悟 / Zen — Backend (FastAPI + pgvector)

后端骨架：薄客户端架构下承载 危机检测 → 两段式检索 → 模式映照/深入/归纳 的全部逻辑。
对应 `../PRD.md` 与 `../DETAILS.md`。

## 特性
- **零外部依赖也能跑**：未配置 DeepSeek / embedding 端点时自动启用 **dev stub**，便于本地跑通内容流程。
- **零留存**：无任何用户数据表；「深入」多轮上下文仅在内存中带 TTL，用完即弃（生产建议换 Redis）。
- 配置（额度/价格/热线/危机词）集中在 `runtime_config` 与 `crisis_hotlines` 表，可热更新。

## 快速开始
```bash
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                 # 按需填 DeepSeek / embedding，留空则走 stub

# 启动 Postgres + pgvector（任选其一）
docker run -d --name zen-pg -e POSTGRES_PASSWORD=zen -e POSTGRES_DB=zen -p 5432:5432 pgvector/pgvector:pg16

# 建表 + 灌入运行时配置/热线
psql "postgresql://postgres:zen@localhost:5432/zen" -f sql/001_init.sql

# 灌入 30 张样板语料（自动生成 embedding）
python -m app.seed.load_seed

# 启动
uvicorn app.main:app --reload
```

打开 http://localhost:8000/docs 试 `/api/insight`。

## 主要接口
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/insight` | 一念：输入困惑 → 危机判定 / 经典+映照+引导问 |
| POST | `/api/deepen` | 深入：多轮苏格拉底追问 |
| POST | `/api/deepen/synthesize` | 收：归纳收束 |
| GET | `/api/meta/hotlines` | 危机热线清单 |
| GET | `/api/meta/config` | 公开配置（额度等） |
| GET | `/health` | 健康检查 |

> ⚠️ 上线前务必核实 `crisis_hotlines` 中的号码有效性（见 DETAILS §2.3）。
