# @Version  : 1.0
# @Author   : 故河
# app/models/book.py
from datetime import datetime, timezone
import string
import secrets
from app.extensions import db


class Book(db.Model):
    __tablename__ = "books"

    book_id = db.Column(db.String(12), primary_key=True, unique=True)
    book_name = db.Column(db.String(100), nullable=False)
    author = db.Column(db.String(50), nullable=False)
    price = db.Column(db.Numeric(precision=10, scale=2), nullable=False)
    remark = db.Column(db.Text)
    detail = db.relationship(
        "BookDetail",
        back_populates="book",
        uselist=False,
        cascade="all, delete-orphan",
    )

    # 使用带时区的 UTC 时间（最佳实践）
    # created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    # updated_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc),onupdate=lambda: datetime.now(timezone.utc))
    # 创建时间：插入时自动设为当前 UTC 时间
    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # 更新时间：插入时设为当前时间，每次更新记录时自动刷新
    updated_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    @staticmethod
    def generate_book_id(length=12):
        alphabet = string.ascii_uppercase + string.digits
        return ''.join(secrets.choice(alphabet) for _ in range(length))

    def __init__(self, **kwargs):
        if 'book_id' not in kwargs:
            kwargs['book_id'] = self.generate_book_id()
        super(Book, self).__init__(**kwargs)

    def __repr__(self):
        return f"<Book {self.book_id}: {self.book_name} by {self.author}>"

    def to_dict(self):
        return {
            "book_id": self.book_id,
            "book_name": self.book_name,
            "author": self.author,
            "price": float(self.price),
            "remark": self.remark,
            # 转为 ISO 8601 字符串，前端可直接 new Date() 解析
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }