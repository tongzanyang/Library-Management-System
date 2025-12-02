# 图书管理系统源码模块说明

## 项目结构
- `backend/` 后端服务（Flask + SQLAlchemy + Flask-Login）
- `frontend/` 前端管理界面（Vue 3 + Element Plus + Pinia + Vite）
- `start.bat` 本地启动辅助脚本

## 环境依赖安装
- 后端（Python 3.10+）：
  - `pip install flask flask-login flask-cors SQLAlchemy PyMySQL pyyaml`
  - 或使用 Conda：`conda create -n book_mgr python=3.10 && conda activate book_mgr`
- 前端（Node.js 18+）：
  - 在 `frontend` 执行 `npm install`
- 数据库：MySQL 8，创建数据库 `book_mgr`
  - 在 `backend/app/config.yml` 配置 `SQLALCHEMY_DATABASE_URI` 与 `CORS_ORIGINS`

## 后端模块
- `app/app.py` 应用工厂、配置加载、蓝图注册、CORS 与登录态初始化
- `app/config.yml` 可配置项（数据库连接、CORS 允许来源、密钥等）
- `app/extensions.py` 扩展实例（`db`、`login_manager`）
- `app/models/`
  - `user.py` 用户模型（`user_type`：0 管理员、1 普通用户）
  - `books.py` 图书模型（含 `detail` 关系、UTC 时间戳）
  - `book_detail.py` 图书详情模型（点赞、阅读、购买统计）
  - `login_history.py` 登录历史模型（访问编号、用户名、登录地址、用户类型、登录日期）
- `app/router/`
  - `auth.py` 登录、登出、当前用户、用户管理（分页、增删改）
  - `book.py` 图书管理（分页搜索排序、增删改）
  - `detail.py` 图书详情（查询、更新，管理员权限）
  - `system.py` 系统监控（登录历史分页、仪表盘概览）

## 前端模块
- `src/layouts/AdminLayout.vue` 管理后台布局与侧边导航
- `src/navigation/menu.ts` 菜单定义（支持子菜单：系统监控/登录历史）
- `src/router/index.ts` 路由定义与登录守卫、标题设置
- `src/stores/auth.ts` 登录态与会话检测
- `src/services/` HTTP 封装与各业务接口
  - `http.ts` Axios 实例（`VITE_API_BASE_URL`，`withCredentials`）
  - `auth.ts`、`book.ts`、`bookDetail.ts`、`loginHistory.ts`、`system.ts`
- `src/views/`
  - `dashboard/Dashboard.vue` 仪表盘（真实书籍数/用户数、最近登录历史、联系信息）
  - `users/UserList.vue` 用户管理（增删改、分页、搜索）
  - `books/BookList.vue` 图书管理（增删改、分页搜索排序、详情编辑）
  - `system/LoginHistory.vue` 登录历史（分页、搜索）

## 数据流与权限
- 前端通过 `axios` 统一请求，自动携带 `cookie/session`；401 时重置登录态。
- 后端通过 `Flask-Login` 管理会话，`@login_required` 保护接口；管理员接口校验 `current_user.user_type == 0`。
- 登录成功后记录登录历史（IP：`X-Forwarded-For` 优先，否则 `remote_addr`）。

## 接口总览
- 认证：`POST /auth/login`、`POST /auth/logout`、`GET /auth/me`
- 用户：`GET/POST /auth/users`、`PUT/DELETE /auth/users/:id`
- 图书：`GET /books/book_info`、`POST /books/book_add`、`PUT /books/book_update/:id`、`DELETE /books/book_delete/:id`
- 图书详情：`GET/PUT /book_detail/detail/:book_id`
- 系统监控：`GET /system/login_history`、`GET /system/overview`

## 启动与运行
- 单独启动后端：进入 `backend`，执行 `python run_server.py`（首次会自动建表）
- 单独启动前端：进入 `frontend`，执行 `npm run dev`，访问 `http://localhost:5173`
- 一键启动（含前后端）：在项目根目录执行 `start.bat`（Windows）或 `bash start.sh`（Linux/macOS）

## 部署建议
- 开发/内网：直接运行 `python run_server.py`
- 生产：建议 Nginx 反向代理 + WSGI（如 Gunicorn），并在 `config.yml` 设置正确的 `CORS_ORIGINS` 与 Cookie 安全属性（跨站点时 `SameSite=None`、`Secure=True`）
