"""
测试登录功能的脚本
用于验证用户登录是否正常工作
"""
from app.app import create_app
from app.models import User
from app.extensions import db

def test_login():
    app = create_app()
    with app.app_context():
        # 查询所有用户
        users = User.query.all()
        print(f"\n数据库中的用户数量: {len(users)}")
        
        if not users:
            print("❌ 数据库中没有用户，请先运行 create_admin.py 创建管理员账号")
            return
        
        print("\n用户列表:")
        for u in users:
            print(f"  - ID: {u.id}")
            print(f"    用户名: {u.username}")
            print(f"    邮箱: {u.email}")
            print(f"    类型: {'管理员' if u.user_type == 0 else '普通用户'}")
            print(f"    密码哈希: {u.password_hash[:20]}...")
            
            # 测试密码验证
            test_password = "t04241003+"
            if u.username == "Guhe":
                is_valid = u.check_password(test_password)
                print(f"    密码验证 ('{test_password}'): {'✅ 正确' if is_valid else '❌ 错误'}")
            print()

if __name__ == "__main__":
    test_login()

