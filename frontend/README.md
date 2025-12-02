# 前端说明（Vue 3 + Element Plus）

## 技术栈
- Vue 3（组合式 API）
- Element Plus（UI 组件）
- Pinia（状态管理）
- Vite（构建，当前使用 rolldown-vite）

## 环境与安装
- Node.js 18+（推荐 20+）
- 安装依赖：在 `frontend` 目录执行 `npm install`

## 开发与构建
- 开发：`npm run dev`（默认端口 `5173`）
- 构建：`npm run build`（TypeScript 检查后生成 `dist/`）
- 预览：`npm run preview`
- 接口基地址：通过环境变量 `VITE_API_BASE_URL`（默认 `http://localhost:5000`），见 `src/services/http.ts`

## 目录结构
- `src/main.ts` 应用入口，注册 Pinia、Router、Element Plus
- `src/router/index.ts` 路由与守卫（标题设置、会话检查、权限）
- `src/layouts/AdminLayout.vue` 管理后台布局与侧边导航（支持子菜单）
- `src/navigation/menu.ts` 菜单配置（含系统监控/登录历史）
- `src/stores/auth.ts` 登录态、初始化与重置
- `src/services/` 请求封装与接口
  - `http.ts` Axios 实例（`withCredentials`、401 自动重置）
  - `auth.ts`、`book.ts`、`bookDetail.ts`、`loginHistory.ts`、`system.ts`
- `src/types/` 类型定义（`book.ts`、`bookDetail.ts`、`user.ts`、`loginHistory.ts`、`system.ts`）
- `src/views/`
  - `dashboard/Dashboard.vue` 仪表盘：真实书籍数/用户数、最近登录历史、联系信息
  - `users/UserList.vue` 用户管理：分页搜索、增删改、表单抽屉
  - `books/BookList.vue` 图书管理：分页搜索排序、增删改、详情抽屉与编辑
  - `system/LoginHistory.vue` 登录历史：分页与搜索

## 交互逻辑
- 登录成功后后端写入登录历史；前端通过 `/system/overview` 拉取统计与最近登录。
- 菜单“系统监控”仅管理员可见；路由守卫检查 `requiresAdmin`。
- 所有操作按钮统一增加图标，操作列保持单行不换行。

## 接口使用示例
- 登录：
  - `auth.login(payload)` → `POST /auth/login`
- 图书列表：
  - `book.listBooks({ page, size, keyword, sort_by, order })` → `GET /books/book_info`
- 图书详情：
  - `bookDetail.fetchBookDetail(bookId)` → `GET /book_detail/detail/:bookId`
  - `bookDetail.updateBookDetail(bookId, { read_count, like_count, buy_count })` → `PUT /book_detail/detail/:bookId`
- 系统概览：
  - `system.fetchOverview()` → `GET /system/overview`

## 运行与联调
- 确保后端已运行并允许跨域（`CORS_ORIGINS` 包含 `http://localhost:5173`）
- 启动前端：`npm run dev`，访问 `http://localhost:5173`
- 登录后访问仪表盘，验证统计数据与最近登录历史展示正常
