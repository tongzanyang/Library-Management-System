# @Version  : 1.0
# @Author   : 故河
import yaml
import pymysql
from flask import Flask

app = Flask(__name__)

# 读取配置文件
config = yaml.safe_load(open('test.yml', 'r', encoding='utf-8'))

# 2.pymysql方法来进行连接
def get_db_connection():
    db = pymysql.connect(
        host=config["database"]["host"],
        user=config["database"]["username"],
        password=config["database"]['password'],
        database=config["database"]["db"],
        charset=config["database"]["charset"]
    )
    # 返回连接对象
    return db

db = get_db_connection()

cursor = db.cursor()
sql = input("请输入SQL指令：")
cursor.execute(sql)
print(cursor.fetchall())
cursor.close()
db.close()
print(config)


@app.route('/api/add', methods=['POST'])
def insert():
    pass


data = {"name": ["tzy", "lz", "sbj", "tcc", "tzy", "tyx"]}

with open("test.yml", "a", encoding="utf-8") as f:
    yaml.dump(data, f, allow_unicode=True, default_flow_style=False, indent=4)
    print("写入成功")