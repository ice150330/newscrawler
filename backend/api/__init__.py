"""
FastAPI 后端 API
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from database.models import init_database
from api.routes import stats, spiders, articles, sentiment, keywords, analysis, system, mining, enhanced_analysis


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期"""
    init_database()
    yield


def create_app() -> FastAPI:
    app = FastAPI(title="新闻舆情分析系统 API", version="1.0.0", lifespan=lifespan)

    # CORS - 允许前端访问
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # API 路由
    app.include_router(stats.router, prefix="/api")
    app.include_router(spiders.router, prefix="/api")
    app.include_router(articles.router, prefix="/api")
    app.include_router(sentiment.router, prefix="/api")
    app.include_router(keywords.router, prefix="/api")
    app.include_router(analysis.router, prefix="/api")
    app.include_router(system.router, prefix="/api")
    app.include_router(mining.router, prefix="/api")
    app.include_router(enhanced_analysis.router, prefix="/api")

    @app.get("/")
    async def root():
        return {"name": "新闻舆情分析系统 API", "version": "1.0.0", "docs": "/docs"}

    return app


app = create_app()
