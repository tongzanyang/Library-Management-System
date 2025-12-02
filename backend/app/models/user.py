# models/user.py 或 models.py
from datetime import datetime
from flask_login import UserMixin
from app.extensions import db
from werkzeug.security import generate_password_hash, check_password_hash
import secrets
import string


class User(db.Model, UserMixin):
    __tablename__ = "users"

    id = db.Column(db.String(12), primary_key=True, unique=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    # 新增字段：0=管理员，1=普通用户
    user_type = db.Column(db.Integer, default=1, nullable=False)  # 默认普通用户
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<User id={self.id} username={self.username} type={'admin' if self.user_type == 0 else 'user'}>"

    @staticmethod
    def generate_random_id(length=12):
        import secrets
        import string
        alphabet = string.ascii_uppercase + string.digits
        return ''.join(secrets.choice(alphabet) for _ in range(length))

    def __init__(self, **kwargs):
        if 'id' not in kwargs:
            kwargs['id'] = self.generate_random_id()
        super(User, self).__init__(**kwargs)

    def set_password(self, password):
        """设置密码（加密存储）"""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """验证密码是否正确"""
        return check_password_hash(self.password_hash, password)