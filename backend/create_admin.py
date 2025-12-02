# create_admin.py
"""
独立执行：python create_admin.py
用于单独创建管理员账号
"""

from app.app import create_app
from app.models import User
from app.extensions import db


def create_admin():
    app = create_app()
    with app.app_context():
        username = "admin"
        email = "admin@qq.com"
        password = "123.com"

        # 检查管理员是否存在
        # existing_admin = User.query.filter_by(user_type=0).first()
        # if existing_admin:
        #     print(f"❌ 管理员已存在: {existing_admin.username} ({existing_admin.email})")
        #     return

        if User.query.filter_by(username=username).first():
            print(f"❌ 用户名 '{username}' 已存在")
            return

        if User.query.filter_by(email=email).first():
            print(f"❌ 邮箱 '{email}' 已被注册")
            return

        # 创建管理员
        admin_user = User(
            username=username,
            email=email,
            user_type=0
        )
        admin_user.set_password(password)  # 用模型方法加密
        db.session.add(admin_user)
        db.session.commit()

        print("✅ 管理员创建成功")
        print(f"   用户名: {username}")
        print(f"   邮箱: {email}")
        print(f"   初始密码: {password}")


if __name__ == "__main__":
    create_admin()
