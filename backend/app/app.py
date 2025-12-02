# @Version  : 1.0
# @Author   : 故河

import importlib
import os
from flask import Flask
from flask_login import LoginManager
from app.models import User, Book
from app.extensions import db
from app import config
from flask_cors import CORS
# 导入蓝图
from app.router.book import book_bp
from app.router.auth import auth_bp
from app.router.detail import detail_bp
from app.router.system import system_bp
import yaml

# 创建登录管理对象
login_manager = LoginManager()
login_manager.login_view = "auth.login"

# def create_app():
#     app = Flask(__name__)
#     app.config.from_object(config)
#     db.init_app(app)
#
#     login_manager.init_app(app)
#
#     @login_manager.user_loader
#     def load_user(user_id):
#         return User.query.filter_by(id=user_id).first()
#
#     # 注册蓝图
#     app.register_blueprint(auth_bp, url_prefix='/auth')
#     app.register_blueprint(book_bp, url_prefix='/books')
#
#     return app

def create_app(config_path=None):
    app = Flask(__name__)

    # 默认配置路径（在 app 目录下）
    if config_path is None:
        # 获取 app 目录的绝对路径
        app_dir = os.path.dirname(os.path.abspath(__file__))
        config_path = os.path.join(app_dir, 'config.yml')
        # 如果环境变量指定了路径，则使用环境变量
        if os.getenv('APP_CONFIG'):
            config_path = os.getenv('APP_CONFIG')

    # 从 YAML 文件加载配置
    with open(config_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)

    app.config.update(config)
    
    # 配置 Session Cookie，确保跨域时能正常工作
    # 注意：SameSite=None 需要 Secure=True，但开发环境可能没有 HTTPS
    # 如果前端和后端在同一域名下，可以使用 'Lax'
    app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'  # 开发环境使用 Lax，生产环境跨域时用 None
    app.config['SESSION_COOKIE_SECURE'] = False  # 开发环境设为 False，生产环境应设为 True（HTTPS）
    app.config['SESSION_COOKIE_HTTPONLY'] = True

    # 初始化扩展
    db.init_app(app)
    login_manager.init_app(app)
    
    # 配置 CORS，支持 credentials（cookie/session）
    CORS(
        app,
        origins=app.config.get('CORS_ORIGINS', []),
        supports_credentials=True,  # 允许携带 cookie
        allow_headers=['Content-Type', 'Authorization'],
    )

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(user_id)  # user_id 是字符串类型，不需要转换
    
    @login_manager.unauthorized_handler
    def unauthorized():
        """处理未授权请求"""
        from flask import jsonify
        return jsonify({"error": "未登录或登录已过期，请重新登录"}), 401

    # 注册蓝图
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(book_bp, url_prefix='/books')
    app.register_blueprint(detail_bp, url_prefix='/book_detail')
    app.register_blueprint(system_bp, url_prefix='/system')

    return app
