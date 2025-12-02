# app/__init__.py
from flask import Flask, jsonify
from flask_cors import CORS
from app.extensions import db, login_manager
# 引入模型
from app.models.user import User
from app.models.books import Book
from app import config  # 如果有配置文件
# 导入蓝图
from app.router.auth import auth_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(config)

    # 初始化扩展
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'

    CORS(
        app,
        resources={r"/auth/*": {"origins": app.config.get("CORS_ORIGINS", ["http://localhost:5173"])}},
        supports_credentials=True,
    )

    # 用户加载器
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(user_id)

    @login_manager.unauthorized_handler
    def unauthorized():
        return jsonify({"error": "未登录或登录已过期"}), 401

    # 注册蓝图
    app.register_blueprint(auth_bp, url_prefix='/auth')

    return app