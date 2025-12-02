# 后端说明（Flask）

## 技术栈
- Flask、Flask-Login（会话与权限）
- SQLAlchemy（ORM）
- PyMySQL（MySQL 驱动）
- Flask-CORS（跨域）

## 配置
- 文件：`app/config.yml`
  - `SQLALCHEMY_DATABASE_URI` 数据库连接
  - `CORS_ORIGINS` 允许的前端来源（如 `http://localhost:5173`）
  - `SECRET_KEY`、`DEBUG` 等
- 应用工厂：`app/app.py` 从 `config.yml` 读取，初始化扩展并注册蓝图。

## 环境依赖安装
- Python 3.10+
- 数据库：MySQL 8（或兼容版本）
- 安装依赖（示例使用 pip）：
  - `pip install flask flask-login flask-cors SQLAlchemy PyMySQL pyyaml`
  - 如使用 Conda，可执行：`conda create -n book_mgr python=3.10 && conda activate book_mgr`
    然后 `pip install` 上述依赖

## 数据库准备
- 创建数据库：`book_mgr`
- 在 `app/config.yml` 中配置 `SQLALCHEMY_DATABASE_URI`，示例：
  - `mysql+pymysql://root:<urlencoded_password>@localhost:3306/book_mgr`
  - 带有特殊字符的密码需要 URL 编码（如 `+` 编码为 `%2B`）
- 初次启动时 `run_server.py` 会执行 `db.create_all()` 创建所需表：`users`、`books`、`book_detail`、`login_history`

## 启动与运行
- 开发模式：
  - 进入 `backend` 目录，激活环境后执行：`python run_server.py`
  - 监听端口：`http://localhost:5000`
- Windows 一键启动（含前端）：在项目根目录运行 `start.bat`
- Linux/macOS 一键启动（含前端）：在项目根目录运行 `bash start.sh`

## 部署方法（示例）
- 基础部署：直接使用 `python run_server.py`（开发/内网）
- 生产建议：使用 WSGI/网关层（如 Gunicorn + Nginx）或容器化
  - 容器化建议：将 `backend` 构建为镜像，暴露 5000 端口，前置 Nginx 处理 HTTPS 与反向代理
  - 跨域：在生产环境中将 `app/config.yml` 的 `CORS_ORIGINS` 指定为前端正式域名
  - Cookie/SameSite：如跨站点需要设置 `SESSION_COOKIE_SAMESITE=None` 且 `SESSION_COOKIE_SECURE=True`

## 模型
- `User`（`app/models/user.py`）
  - 字段：`id`、`username`、`email`、`password_hash`、`user_type`（0/1）、时间戳
- `Book`（`app/models/books.py`）
  - 字段：`book_id`、`book_name`、`author`、`price`、`remark`、`created_at/updated_at`
  - 关系：`detail`（一对一，`BookDetail`）
- `BookDetail`（`app/models/book_detail.py`）
  - 字段：`detail_id`、`book_id`、`buy_count`、`like_count`、`read_count`、时间戳
- `LoginHistory`（`app/models/login_history.py`）
  - 字段：`visit_id`（UUID）、`username`、`ip_address`、`user_type`、`login_time`

## 路由
- 认证（`app/router/auth.py`）
  - `POST /auth/login` 登录，成功后记录 `LoginHistory`
  - `POST /auth/logout` 退出登录
  - `GET /auth/me` 当前用户信息
  - 用户管理（管理员）：`GET/POST /auth/users`、`PUT/DELETE /auth/users/:id`
- 图书（`app/router/book.py`）
  - `GET /books/book_info` 分页/搜索/排序
  - `POST /books/book_add` 新增
  - `PUT /books/book_update/:book_id` 修改
  - `DELETE /books/book_delete/:book_id` 删除
- 图书详情（`app/router/detail.py`）
  - `GET /book_detail/detail/:book_id` 获取（自动确保存在详情）
  - `PUT /book_detail/detail/:book_id` 更新（管理员）
- 系统监控（`app/router/system.py`）
  - `GET /system/login_history` 登录历史分页/搜索（管理员）
  - `GET /system/overview` 仪表盘概览（书籍数、用户数、最近登录）

## 接口说明（摘要）
- 认证
  - `POST /auth/login` 请求体：`{ username, password }`；响应：`{ message, user }`
  - `POST /auth/logout` 响应：`{ message }`
  - `GET /auth/me` 响应：`{ user }`
- 用户管理（管理员）
  - `GET /auth/users?page&size&keyword` 响应：`{ items, total, page, size }`
  - `POST /auth/users` 请求体：`{ username, email, password, user_type }`
  - `PUT /auth/users/:id` 请求体：部分字段更新
  - `DELETE /auth/users/:id` 响应：`{ message }`
- 图书
  - `GET /books/book_info?page&size&keyword&sort_by&order`
  - `POST /books/book_add` 请求体：`{ book_name, author, price, remark }`
  - `PUT /books/book_update/:book_id` 请求体：部分字段更新
  - `DELETE /books/book_delete/:book_id`
- 图书详情
  - `GET /book_detail/detail/:book_id` 响应：`{ book, detail }`
  - `PUT /book_detail/detail/:book_id` 请求体：`{ buy_count, like_count, read_count }`（非负整数）
- 系统监控
  - `GET /system/login_history?page&size&keyword`
  - `GET /system/overview` 响应：`{ book_count, user_count, recent_logins }`

## 权限与会话
- 登录接口成功后 `login_user(user, remember=True)` 建立会话；所有受保护接口标注 `@login_required`。
- 管理员权限判断统一使用 `current_user.user_type == 0`。

## 运行检查
- 首次运行后端时，观察控制台输出“数据库表已同步！”
- 利用 `POST /auth/login` 登录后，访问 `GET /system/overview` 验证统计数与最近登录是否正常返回
