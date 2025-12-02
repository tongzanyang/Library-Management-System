# @Version  : 1.0
# @Author   : 故河
from datetime import datetime
from flask import Blueprint, request, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from sqlalchemy import or_
from hashlib import md5
from app.extensions import db
from app.models import User, LoginHistory

# 创建蓝图
auth_bp = Blueprint("auth", __name__)


# md5加密方法
def md5_hash(text: str) -> str:
    return md5(text.encode("utf-8")).hexdigest()


def serialize_user(user: User) -> dict:
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "user_type": user.user_type,
        "created_at": user.created_at.isoformat() if isinstance(user.created_at, datetime) else None,
        "updated_at": user.updated_at.isoformat() if isinstance(user.updated_at, datetime) else None,
    }


def require_admin():
    """辅助函数：检查是否为管理员"""
    if current_user.user_type != 0:
        return jsonify({"error": "权限不足，仅管理员可操作"}), 403
    return None


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json() or {}
    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"error": "用户名和密码不能为空"}), 400

    user = User.query.filter_by(username=username).first()
    if not user:
        return jsonify({"error": "用户名或密码错误"}), 401
    
    if not user.check_password(password):
        return jsonify({"error": "用户名或密码错误"}), 401
    
    # 登录用户，remember=True 可以让登录状态保持更久
    login_user(user, remember=True)
    try:
        ip = request.headers.get("X-Forwarded-For", request.remote_addr) or ""
        db.session.add(LoginHistory(username=user.username, ip_address=str(ip), user_type=user.user_type))
        db.session.commit()
    except Exception:
        db.session.rollback()
    return jsonify({"message": "登录成功", "user": serialize_user(user)}), 200


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    return jsonify({"message": "已退出登录"}), 200


@auth_bp.route("/me", methods=["GET"])
@login_required
def me():
    return jsonify({"user": serialize_user(current_user)}), 200


@auth_bp.route("/users", methods=["GET"])
@login_required
def list_users():
    admin_check = require_admin()
    if admin_check:
        return admin_check

    page = request.args.get("page", default=1, type=int)
    size = request.args.get("size", default=10, type=int)
    keyword = request.args.get("keyword", default="", type=str)

    query = User.query
    if keyword:
        like_pattern = f"%{keyword.strip()}%"
        query = query.filter(
            or_(
                User.username.ilike(like_pattern),
                User.email.ilike(like_pattern),
                User.id.ilike(like_pattern),
            )
        )

    pagination = query.order_by(User.created_at.desc()).paginate(page=page, per_page=size, error_out=False)

    return jsonify(
        {
            "items": [serialize_user(user) for user in pagination.items],
            "total": pagination.total,
            "page": page,
            "size": size,
        }
    ), 200


@auth_bp.route("/users", methods=["POST"])
@login_required
def register():
    admin_check = require_admin()
    if admin_check:
        return admin_check

    data = request.get_json() or {}

    username = data.get("username")
    password = data.get("password")
    email = data.get("email")
    user_type = data.get("user_type", 1)

    if not all([username, password, email]):
        return jsonify({"error": "用户名、密码、邮箱为必填项"}), 400

    try:
        user_type = int(user_type)
        if user_type not in (0, 1):
            raise ValueError
    except (ValueError, TypeError):
        return jsonify({"error": "user_type 必须为 0 或 1"}), 400

    if User.query.filter_by(username=username).first():
        return jsonify({"error": "用户名已存在"}), 400
    if User.query.filter_by(email=email).first():
        return jsonify({"error": "邮箱已被注册"}), 400

    new_user = User(username=username, email=email, user_type=user_type)
    new_user.set_password(password)
    db.session.add(new_user)
    db.session.commit()

    return jsonify({"message": "用户创建成功", "user": serialize_user(new_user)}), 201


@auth_bp.route("/users/<string:user_id>", methods=["PUT"])
@login_required
def update_user(user_id):
    target_user = User.query.filter_by(id=user_id).first_or_404()

    if current_user.user_type != 0 and current_user.id != target_user.id:
        return jsonify({"error": "无权修改他人信息"}), 403

    data = request.get_json() or {}

    if "user_type" in data:
        if current_user.user_type != 0:
            return jsonify({"error": "无权修改用户类型"}), 403
        try:
            ut = int(data["user_type"])
            if ut not in (0, 1):
                raise ValueError
            target_user.user_type = ut
        except (ValueError, TypeError):
            return jsonify({"error": "user_type 必须为 0 或 1"}), 400

    if "username" in data and data["username"] and data["username"] != target_user.username:
        if User.query.filter(User.username == data["username"], User.id != user_id).first():
            return jsonify({"error": "用户名已被占用"}), 400
        target_user.username = data["username"]

    if "email" in data and data["email"] and data["email"] != target_user.email:
        if User.query.filter(User.email == data["email"], User.id != user_id).first():
            return jsonify({"error": "邮箱已被占用"}), 400
        target_user.email = data["email"]

    if "password" in data and data["password"]:
        target_user.set_password(data["password"])

    db.session.commit()
    return jsonify({"message": "更新成功", "user": serialize_user(target_user)}), 200


@auth_bp.route("/users/<string:user_id>", methods=["DELETE"])
@login_required
def delete_user(user_id):
    admin_check = require_admin()
    if admin_check:
        return admin_check

    user = User.query.filter_by(id=user_id).first_or_404()

    if user.id == current_user.id:
        return jsonify({"error": "不能删除当前登录用户"}), 400

    db.session.delete(user)
    db.session.commit()
    return jsonify({"message": "删除成功"}), 200
