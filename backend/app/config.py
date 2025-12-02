# 配置信息

DEBUG = True
SECRET_KEY = 't04241003+'
# mysql 数据库连接信息
SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:t04241003%2B@localhost:3306/book_mgr'
SQLALCHEMY_TRACK_MODIFICATIONS = False

# 允许跨域的前端地址
CORS_ORIGINS = ["http://localhost:5173"]