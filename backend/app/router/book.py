# @Version  : 1.0
# @Author   : 故河
from flask import Blueprint, jsonify, request
from flask_login import login_required
from sqlalchemy import or_
from app.extensions import db
from app.models import Book

# 创建蓝图
book_bp = Blueprint('books', __name__)


"""
1.展示图书信息表所有数据接口开发（支持分页、搜索、排序）
2.新增图书信息接口开发
3.修改图书信息接口开发
4.删除图书信息接口开发
"""


@book_bp.route('/book_info', methods=['GET'])
@login_required
def list_books():
    """获取图书列表，支持分页、搜索、排序"""
    page = request.args.get("page", default=1, type=int)
    size = request.args.get("size", default=10, type=int)
    keyword = request.args.get("keyword", default="", type=str)
    sort_by = request.args.get("sort_by", default="created_at", type=str)  # 排序字段
    order = request.args.get("order", default="desc", type=str)  # asc 或 desc

    query = Book.query

    # 搜索功能：支持按书名、作者搜索
    if keyword:
        like_pattern = f"%{keyword.strip()}%"
        query = query.filter(
            or_(
                Book.book_name.ilike(like_pattern),
                Book.author.ilike(like_pattern),
            )
        )

    # 排序
    sort_column = getattr(Book, sort_by, None)
    if sort_column is None:
        sort_column = Book.created_at

    if order.lower() == "asc":
        query = query.order_by(sort_column.asc())
    else:
        query = query.order_by(sort_column.desc())

    # 分页
    pagination = query.paginate(page=page, per_page=size, error_out=False)

    return jsonify(
        {
            "items": [book.to_dict() for book in pagination.items],
            "total": pagination.total,
            "page": page,
            "size": size,
        }
    ), 200


@book_bp.route('/book_add', methods=['POST'])
@login_required
def add_book():
    data = request.get_json()

    book_name = data.get('book_name')
    author = data.get('author')
    price = data.get('price')
    remark = data.get('remark')

    if not all([book_name, author]):
        return jsonify({"error": "书名，作者为必填项"}), 400

    # 价格验证
    try:
        if price is not None:
            price = float(price)
            if price < 0:
                return jsonify({"error": "价格不能为负数"}), 400
    except (ValueError, TypeError):
        return jsonify({"error": "价格格式不正确"}), 400

    # 检查图书是否已存在（可选，根据业务需求决定是否允许同名图书）
    # if Book.query.filter_by(book_name=book_name).first():
    #     return jsonify({"error": "图书已存在"}), 400

    new_book = Book(book_name=book_name, author=author, price=price, remark=remark)
    db.session.add(new_book)
    db.session.commit()

    return jsonify({
        "message": "图书添加成功",
        "book": new_book.to_dict()
    }), 201


@book_bp.route('/book_update/<string:book_id>', methods=['PUT'])
@login_required
def update_book(book_id):  # 参数名改为 book_id
    # 获取 JSON 数据
    data = request.get_json()
    if not isinstance(data, dict):
        return jsonify({"error": "请求体必须是 JSON 对象"}), 400

    # 根据 book_id 查询图书
    target_book = Book.query.filter_by(book_id=book_id).first()

    if not target_book:
        return jsonify({"error": "图书不存在"}), 404

    # 禁止修改 book_id
    if "book_id" in data:
        return jsonify({"error": "图书 ID 不可修改"}), 400

    # 验证必填字段
    if "book_name" in data and not data["book_name"]:
        return jsonify({"error": "书名不能为空"}), 400
    if "author" in data and not data["author"]:
        return jsonify({"error": "作者不能为空"}), 400
    
    # 可更新字段
    updatable_fields = ["book_name", "author", "price", "remark"]
    
    # 价格验证
    if "price" in data:
        try:
            price_value = float(data["price"])
            if price_value < 0:
                return jsonify({"error": "价格不能为负数"}), 400
            data["price"] = price_value
        except (ValueError, TypeError):
            return jsonify({"error": "价格格式不正确"}), 400
    
    has_update = False
    for field in updatable_fields:
        if field in data and data[field] != getattr(target_book, field):
            setattr(target_book, field, data[field])
            has_update = True

    # 如果没有变化，也可以选择跳过 commit（可选）
    if not has_update:
        return jsonify({"message": "无变更", "book": target_book.to_dict()}), 200

    db.session.commit()
    return jsonify({
        "message": "更新成功",
        "book": target_book.to_dict()
    }), 200



@book_bp.route('/book_delete/<string:book_id>', methods=['DELETE'])
@login_required
def delete_book(book_id):
    target_book = Book.query.filter_by(book_id=book_id).first()
    if not target_book:
        return jsonify({"error": "图书不存在"}), 404
    db.session.delete(target_book)
    db.session.commit()
    return jsonify({"message": "删除成功"}), 200


