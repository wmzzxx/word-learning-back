# ============================================================
# 语言学习后端 - 开发命令集
# 使用方式: make <命令>
# 查看帮助: make help
# ============================================================

.PHONY: help install dev run test lint format clean \
        migrate-up migrate-down migrate-create migrate-history \
        db-up db-down db-reset \
        shell repl deps-check

# ==================== 默认目标 ====================
.DEFAULT_GOAL := help

# ==================== 帮助 ====================
help: ## 显示所有可用命令
	@echo "语言学习后端 - 可用命令:"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-18s\033[0m %s\n", $$1, $$2}'

# ==================== 依赖管理 ====================
install: ## 安装所有依赖
	uv sync

deps-check: ## 检查依赖是否有更新
	uv pip list --outdated

# ==================== 开发运行 ====================
dev: ## 启动开发服务器（热重载，端口 5000）
	uv run uvicorn app.main:app \
		--host 0.0.0.0 \
		--port 5000 \
		--reload \
		--reload-dir app

run: ## 启动生产服务器（无热重载）
	uv run uvicorn app.main:app \
		--host 0.0.0.0 \
		--port 5000 \
		--workers 4

# ==================== 测试 ====================
test: ## 运行全部测试
	uv run pytest tests/ -v

test-cov: ## 运行测试并生成覆盖率报告
	uv run pytest tests/ -v --cov=app --cov-report=term-missing

test-watch: ## 监视模式运行测试
	uv run ptw -- tests/ -v

# ==================== 代码质量 ====================
lint: ## 代码检查（ruff）
	uv run ruff check app/ tests/

format: ## 代码格式化（ruff）
	uv run ruff format app/ tests/

typecheck: ## TypeScript 类型检查
	uv run mypy app/ --ignore-missing-imports

# ==================== 数据库迁移 ====================
migrate-up: ## 执行数据库迁移到最新版本
	uv run alembic upgrade head

migrate-down: ## 回滚最近一次迁移
	uv run alembic downgrade -1

migrate-create: ## 自动生成迁移文件（需提供 message 参数）
	@if [ -z "$(msg)" ]; then \
		echo "用法: make migrate-create msg='描述此次变更'"; \
		exit 1; \
	fi
	uv run alembic revision --autogenerate -m "$(msg)"

migrate-history: ## 查看迁移历史
	uv run alembic history

migrate-current: ## 查看当前数据库版本
	uv run alembic current

# ==================== 基础设施 ====================
db-up: ## 启动 PostgreSQL + Redis + Minio（Docker Compose）
	docker compose up -d postgres redis minio
	@echo "等待服务就绪..."
	@sleep 3
	@echo "PostgreSQL: localhost:5432"
	@echo "Redis:      localhost:6379"
	@echo "Minio:      localhost:9000 (API) / localhost:9001 (Console)"

db-down: ## 停止 Docker 服务
	docker compose down

db-reset: ## 重置数据库（删除数据 + 重建 + 迁移）
	docker compose down -v postgres
	docker compose up -d postgres
	@sleep 3
	uv run alembic upgrade head
	@echo "数据库已重置并迁移到最新版本"

# ==================== 交互环境 ====================
shell: ## 进入 Python 交互环境（已导入 app）
	uv run python -i -c "from app.main import app; from app.core.config import settings; print('app 和 settings 已导入')"

repl: ## 进入 IPython（如果已安装）
	uv run ipython -i -c "from app.main import app; from app.core.config import settings"

# ==================== 清理 ====================
clean: ## 清理临时文件和缓存
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	@echo "清理完成"

clean-all: clean ## 清理 + 删除虚拟环境
	rm -rf .venv
	@echo "虚拟环境已删除，运行 make install 重新安装"

# ==================== 快捷组合 ====================
setup: install migrate-up ## 全新安装：依赖 + 数据库迁移
	@echo ""
	@echo "========================================"
	@echo "  安装完成！运行 make dev 启动开发服务器"
	@echo "========================================"

fresh: clean-all install db-reset ## 完全重建：清理一切 → 安装 → 重置数据库 → 迁移
	@echo ""
	@echo "========================================"
	@echo "  项目已完全重建，运行 make dev 启动"
	@echo "========================================"
