from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user
from app.extensions import db
from app.models import Book, BookDetail

detail_bp = Blueprint("book_detail", __name__)


def ensure_detail(book: Book) -> BookDetail:
    """确保每本书都有对应的详情记录"""
    if book.detail:
        return book.detail
    detail = BookDetail(book_id=book.book_id)
    db.session.add(detail)
    db.session.commit()
    db.session.refresh(detail)
    return detail


@detail_bp.route("/detail/<string:book_id>", methods=["GET"])
@login_required
def get_detail(book_id: str):
    book = Book.query.filter_by(book_id=book_id).first()
    if not book:
        return jsonify({"error": "图书不存在"}), 404

    detail = ensure_detail(book)
    return jsonify({"book": book.to_dict(), "detail": detail.to_dict()}), 200


@detail_bp.route("/detail/<string:book_id>", methods=["PUT"])
@login_required
def update_detail(book_id: str):
    if current_user.user_type != 0:
        return jsonify({"error": "仅管理员可以更新图书详情"}), 403

    book = Book.query.filter_by(book_id=book_id).first()
    if not book:
        return jsonify({"error": "图书不存在"}), 404

    detail = ensure_detail(book)
    data = request.get_json() or {}
    editable_fields = ["buy_count", "like_count", "read_count"]
    updated = False

    for field in editable_fields:
        if field in data:
            try:
                value = int(data[field])
            except (TypeError, ValueError):
                return jsonify({"error": f"{field} 必须为整数"}), 400
            if value < 0:
                return jsonify({"error": f"{field} 不能为负数"}), 400
            setattr(detail, field, value)
            updated = True

    if not updated:
        return jsonify({"message": "无变更", "detail": detail.to_dict()}), 200

    db.session.commit()
    return jsonify({"message": "更新成功", "detail": detail.to_dict()}), 200