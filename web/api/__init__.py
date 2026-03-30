"""
FastAPI Web 管理模块
提供 REST API 和前端静态文件服务
"""

import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from database.models import init_database
from web.api.routes import stats, spiders, articles, sentiment, keywords
from fastapi.responses import HTMLResponse


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时初始化数据库
    init_database()
    print("Database initialized")
    yield
    # 关闭时的清理工作
    print("Server shutdown")


def create_app() -> FastAPI:
    """创建 FastAPI 应用"""
    
    # 确定前端构建目录
    frontend_dir = os.path.join(
        os.path.dirname(__file__), '..', 'frontend', 'dist'
    )
    
    app = FastAPI(
        title="新闻舆情分析系统 API",
        description="基于 FastAPI 的新闻爬虫与舆情分析后端服务",
        version="1.0.0",
        lifespan=lifespan
    )
    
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
    
    # 挂载静态文件（前端构建产物）
    if os.path.exists(frontend_dir):
        app.mount("/assets", StaticFiles(directory=os.path.join(frontend_dir, "assets")), name="assets")
    
    # 根路由 - 返回前端页面
    @app.get("/", response_class=HTMLResponse)
    async def root():
        """返回前端页面"""
        index_path = os.path.join(frontend_dir, "index.html")
        if os.path.exists(index_path):
            with open(index_path, "r", encoding="utf-8") as f:
                return f.read()
        return {"message": "新闻舆情分析系统 API", "docs": "/docs"}
    
    # 处理前端路由刷新（Vue Router history 模式）
    @app.get("/{full_path:path}", response_class=HTMLResponse)
    async def catch_all(full_path: str):
        """捕获所有非 API 请求，返回前端页面"""
        # 排除 API 路径和静态资源
        if full_path.startswith("api/") or full_path.startswith("assets/"):
            return {"detail": "Not found"}
        
        index_path = os.path.join(frontend_dir, "index.html")
        if os.path.exists(index_path):
            with open(index_path, "r", encoding="utf-8") as f:
                return f.read()
        return {"message": "新闻舆情分析系统 API", "docs": "/docs"}
    
    # API 信息
    @app.get("/api")
    async def api_info():
        """API 信息"""
        return {
            "name": "新闻舆情分析系统 API",
            "version": "1.0.0",
            "docs": "/docs",
            "redoc": "/redoc"
        }
    
    return app


# 创建应用实例（用于 uvicorn 直接导入）
app = create_app()
