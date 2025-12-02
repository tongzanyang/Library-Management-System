# @Version  : 1.0
# @Author   : 故河
from datetime import datetime, timezone
import string
import secrets
from app.extensions import db

"""
1.创建数据模型，记录点赞量，阅读量，购买数
"""

class BookDetail(db.Model):
    __tablename__ = "book_detail"
    detail_id = db.Column(db.String(12), primary_key=True, unique=True)
    book_id = db.Column(db.String(12), db.ForeignKey("books.book_id"), nullable=False, unique=True)
    buy_count = db.Column(db.Integer, default=0)
    like_count = db.Column(db.Integer, default=0)
    read_count = db.Column(db.Integer, default=0)
    book = db.relationship("Book", back_populates="detail")

    # 使用带时区的 UTC 时间（最佳实践）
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
    def generate_detail_id(length=12):
        alphabet = string.ascii_uppercase + string.digits
        return "".join(secrets.choice(alphabet) for _ in range(length))

    def __init__(self, **kwargs):
        if "detail_id" not in kwargs:
            kwargs["detail_id"] = self.generate_detail_id()
        super(BookDetail, self).__init__(**kwargs)
        self.book_id = kwargs.get("book_id")
        self.buy_count = kwargs.get("buy_count", 0)
        self.like_count = kwargs.get("like_count", 0)
        self.read_count = kwargs.get("read_count", 0)

    def to_dict(self):
        return {
            "detail_id": self.detail_id,
            "book_id": self.book_id,
            "buy_count": self.buy_count,
            "like_count": self.like_count,
            "read_count": self.read_count,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    def __repr__(self):
        return "<BookDetail %r>" % self.book_id
