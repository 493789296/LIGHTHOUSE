# Lighthouse · 灯塔交易平台

灯塔交易平台 Python 后端（量化单体架构：数据 → 因子 → 模型 → 研判 → 信号 → 交易执行）。

由 `python-scaffold` 生成，四层单体架构：`launcher / core / apis / modules`，本地零中间件即可启动。已注入 7 个量化领域模块：`data / factors / models / research / trade / news / signal`。

## 快速开始

```bash
python3 -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
make dev
```

打开 http://localhost:18302/docs（OpenAPI）与 http://localhost:18302/health。

## 一键脚本

```bash
bin/lighthouse.sh start|stop|restart|status|logs
```

## 可选能力开关

`conf/config.yaml` 中 `app.db / app.cache / app.mq / app.job` 默认全部关闭；
需要时开启开关并在 `.env` 填入凭据（模板中只有开发占位值）：

- `app.db.enabled` → SQLAlchemy 2.0 + Alembic 迁移（`make migrate`）
- `app.cache.enabled` → Redis 客户端与分布式锁
- `app.mq.enabled` → Kafka 生产/消费封装
- `app.job.enabled` → APScheduler 定时任务

## 目录

```
lighthouse/
├── launcher/   启动装配、CLI、配置入口
├── core/       配置/日志/TraceId/统一响应/错误码/基础设施
├── apis/       Pydantic 契约与路由
└── modules/    领域模块（demo 为示例）
conf/           分层配置（base / dev / prod）
migrations/     Alembic 迁移
bin/            启停脚本
deploy/         Dockerfile 与可选 infra compose
tests/          pytest 用例
```
