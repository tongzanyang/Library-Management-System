from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user
from app.extensions import db
from app.models import LoginHistory, User, Book

system_bp = Blueprint("system", __name__)


@system_bp.route("/login_history", methods=["GET"])
@login_required
def list_login_history():
    if current_user.user_type != 0:
        return jsonify({"error": "仅管理员可查看登录历史"}), 403

    page = request.args.get("page", default=1, type=int)
    size = request.args.get("size", default=10, type=int)
    keyword = request.args.get("keyword", default="", type=str)

    query = LoginHistory.query

    if keyword:
        like = f"%{keyword.strip()}%"
        query = query.filter(LoginHistory.username.ilike(like))

    pagination = query.order_by(LoginHistory.login_time.desc()).paginate(page=page, per_page=size, error_out=False)

    return jsonify({
        "items": [item.to_dict() for item in pagination.items],
        "total": pagination.total,
        "page": page,
        "size": size,
    }), 200


@system_bp.route("/overview", methods=["GET"])
@login_required
def overview():
    book_count = Book.query.count()
    user_count = User.query.count()
    recent = (
        LoginHistory.query.order_by(LoginHistory.login_time.desc()).limit(5).all()
    )
    return jsonify({
        "book_count": book_count,
        "user_count": user_count,
        "recent_logins": [
            {
                "visit_id": r.visit_id,
                "username": r.username,
                "ip_address": r.ip_address,
                "user_type": r.user_type,
                "login_time": r.login_time.isoformat() if r.login_time else None,
            }
            for r in recent
        ],
    }), 200
