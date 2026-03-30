"""
Web管理模块
提供REST API和前端静态文件服务
"""

import os
from flask import Flask, send_from_directory
from flask_cors import CORS


def create_app() -> Flask:
    """创建Flask应用"""
    
    # 确定前端构建目录
    frontend_dir = os.path.join(os.path.dirname(__file__), 'frontend', 'dist')
    
    app = Flask(__name__, 
                static_folder=frontend_dir,
                static_url_path='')
    
    # 配置
    app.config["SECRET_KEY"] = "news-crawler-secret-key"
    app.config["JSON_AS_ASCII"] = False
    
    # 全局CORS
    CORS(app)
    
    # 注册API蓝图
    from web.views import api_bp
    app.register_blueprint(api_bp, url_prefix="/api")
    
    # 前端路由 - 所有非API请求都返回index.html（支持Vue Router的history模式）
    @app.route("/", defaults={"path": ""})
    @app.route("/<path:path>")
    def serve_vue(path):
        """服务Vue前端"""
        # API请求不走这里
        if path.startswith("api/"):
            return {"success": False, "error": "Not found"}, 404
        
        # 静态文件直接返回
        file_path = os.path.join(frontend_dir, path)
        if path and os.path.exists(file_path) and os.path.isfile(file_path):
            return send_from_directory(frontend_dir, path)
        
        # 其他所有请求返回index.html
        index_path = os.path.join(frontend_dir, 'index.html')
        if os.path.exists(index_path):
            return send_from_directory(frontend_dir, 'index.html')
        else:
            return "Frontend not built. Please run 'npm run build' in web/frontend", 404
    
    return app
