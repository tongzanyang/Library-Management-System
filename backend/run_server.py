# @Version  : 1.0
# @Author   : 故河
from app.app import create_app, db
app = create_app()

# 创建表（仅开发阶段临时使用）
with app.app_context():
    db.create_all()  # 创建所有表
    print("数据库表已同步！")

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)