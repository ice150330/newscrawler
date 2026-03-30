"""
Web管理模块
提供可视化界面管理爬虫
"""

from flask import Flask
from flask_cors import CORS


def create_app() -> Flask:
    """创建Flask应用"""
    
    app = Flask(__name__, 
                template_folder="templates",
                static_folder="static")
    
    # 配置
    app.config["SECRET_KEY"] = "news-crawler-secret-key"
    app.config["JSON_AS_ASCII"] = False
    
    # 跨域支持
    CORS(app)
    
    # 注册蓝图
    from web.views import main_bp, api_bp
    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp, url_prefix="/api")
    
    return app
