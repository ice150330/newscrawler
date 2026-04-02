"""
FastAPI 后端 API 模块
提供 REST API 服务（纯API，无Web界面）
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from database.models import init_database
from api.routes import stats, spiders, articles, sentiment, keywords, analysis, system


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时初始化数据库
    init_database()
    print("[OK] Database initialized")
    yield
    # 关闭时的清理工作
    print("[OK] Server shutdown")


def create_app() -> FastAPI:
    """创建 FastAPI 应用"""
    app = FastAPI(title="新闻舆情分析系统 API", version="1.0.0", lifespan=lifespan)

    # 配置 CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # 注册 API 路由
    app.include_router(stats.router, prefix="/api", tags=["统计"])
    app.include_router(spiders.router, prefix="/api", tags=["爬虫"])
    app.include_router(articles.router, prefix="/api", tags=["文章"])
    app.include_router(sentiment.router, prefix="/api", tags=["情感分析"])
    app.include_router(keywords.router, prefix="/api", tags=["关键词"])
    app.include_router(analysis.router, prefix="/api", tags=["分析任务"])
    app.include_router(system.router, prefix="/api", tags=["系统状态"])

    # 根路由 - API信息
    @app.get("/")
    async def root():
        """API 根路径"""
        return {
            "name": "新闻舆情分析系统 API",
            "version": "1.0.0",
            "docs": "/docs",
        }

    return app


# 创建应用实例（用于 uvicorn 直接导入）
app = create_app()
