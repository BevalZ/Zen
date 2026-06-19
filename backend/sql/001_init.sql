-- 悟 / Zen — 初始化 schema (PostgreSQL + pgvector)
-- 对应 PRD §6 卡片 schema、DETAILS §7 配置表、§2.3 热线
-- 注意：本库不存任何用户私密困惑（零留存）。仅存语料 + 配置 + 热线。

CREATE EXTENSION IF NOT EXISTS vector;

-- ============ 经典卡片（核心资产） ============
-- 敏感级别
DO $$ BEGIN
  CREATE TYPE sensitivity_level AS ENUM ('low', 'mid', 'high');
EXCEPTION WHEN duplicate_object THEN null; END $$;

CREATE TABLE IF NOT EXISTS classic_cards (
    id              TEXT PRIMARY KEY,              -- e.g. zhuangzi-xiaoyaoyou-001
    school          TEXT NOT NULL,                 -- 道家/禅宗/斯多葛/存在主义
    source          TEXT NOT NULL,                 -- 出处
    author          TEXT NOT NULL,
    translator      TEXT,                          -- 西方必填译者；文言为 NULL
    original        TEXT NOT NULL,                 -- 中文呈现的原文
    paraphrase      TEXT NOT NULL,                 -- 白话释义（点击原文展开）
    themes          TEXT[] NOT NULL DEFAULT '{}',  -- 哲学主题标签
    life_situations TEXT[] NOT NULL DEFAULT '{}',  -- 现代处境
    emotions        TEXT[] NOT NULL DEFAULT '{}',  -- 情绪标签
    mode_fit        TEXT[] NOT NULL DEFAULT '{}',  -- 适配人格模式
    sensitivity     sensitivity_level NOT NULL DEFAULT 'low',
    enabled         BOOLEAN NOT NULL DEFAULT TRUE, -- 一键下线开关
    verified_by     TEXT,                          -- 出处核对来源
    embedding       vector(1024),                  -- 与 EMBEDDING_DIM 一致
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- 向量近邻索引（cosine）。语料量小时 IVFFlat 即可。
CREATE INDEX IF NOT EXISTS idx_cards_embedding
    ON classic_cards USING ivfflat (embedding vector_cosine_ops) WITH (lists = 20);
CREATE INDEX IF NOT EXISTS idx_cards_enabled ON classic_cards (enabled);
CREATE INDEX IF NOT EXISTS idx_cards_themes  ON classic_cards USING gin (themes);

-- ============ 运行时配置（热更新，对应 DETAILS §7） ============
CREATE TABLE IF NOT EXISTS runtime_config (
    key         TEXT PRIMARY KEY,
    value       JSONB NOT NULL,
    description TEXT,
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

INSERT INTO runtime_config (key, value, description) VALUES
  ('free_daily_insights',   '3',    '免费每日一念次数'),
  ('member_daily_insights', '50',   '会员每日软顶'),
  ('ad_reward_per_video',   '1',    '每条激励视频+次数'),
  ('ad_max_videos_per_day', '5',    '每日激励视频上限'),
  ('ad_balance_cap',        '15',   '心念余额累计上限'),
  ('free_deepen_lifetime',  '1',    '免费深入终身次数'),
  ('free_record_cap',       '20',   '免费悟·录条数'),
  ('deepen_max_turns',      '20',   '深入硬上限轮数'),
  ('deepen_synth_hint_turn','4',    '第几轮起提议归纳'),
  ('retrieval_top_k',       '5',    '检索召回数'),
  ('price',  '{"monthly":18,"quarterly":45,"yearly":98,"lifetime":198}', '订阅价(元)'),
  ('trial_days',            '7',    '免费试用天数')
ON CONFLICT (key) DO NOTHING;

-- ============ 危机热线（热更新，对应 DETAILS §2.3） ============
-- ⚠️ 号码须上线前逐一核实有效性
CREATE TABLE IF NOT EXISTS crisis_hotlines (
    id         SERIAL PRIMARY KEY,
    name       TEXT NOT NULL,
    phone      TEXT NOT NULL,
    note       TEXT,
    priority   INT NOT NULL DEFAULT 100,  -- 越小越靠前
    enabled    BOOLEAN NOT NULL DEFAULT TRUE
);

INSERT INTO crisis_hotlines (name, phone, note, priority) VALUES
  ('全国统一心理援助热线', '12356', '国家卫健委推广，须核实当地覆盖', 10),
  ('紧急情况（生命危险）', '120',   '立即拨打', 20),
  ('报警',                 '110',   '紧急', 21),
  ('北京心理危机研究与干预中心', '010-82951332', '24小时，须核实', 30),
  ('希望24热线',           '400-161-9995', '须核实', 40)
ON CONFLICT DO NOTHING;
