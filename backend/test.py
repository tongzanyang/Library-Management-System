# @Version  : 1.0
# @Author   : 故河
from werkzeug.security import generate_password_hash, check_password_hash


def set_password(password):
    """设置密码（加密存储）"""
    password_hash = generate_password_hash(password)
    return password_hash


def check_password(password_hash, password):
    """验证密码是否正确"""
    return check_password_hash(password_hash, password)


if __name__ == '__main__':
    password = "tzy123"
    password_hash = set_password(password)
    print("加密后的密码",password_hash)
    print("二次加密", set_password(password))