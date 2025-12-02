@echo off
echo ==========================================
echo       正在启动全栈项目 (Book Mgr)
echo ==========================================

:: 1. 启动后端 (在新窗口中运行)
:: 注意：使用 call conda 确保在脚本中能正确激活环境
start "Backend Server" cmd /k "cd backend && call conda activate book_mgr && python run_server.py"

:: 2. 启动前端 (在新窗口中运行)
start "Frontend Client" cmd /k "cd frontend && npm run dev"

:: 3. 等待服务启动 (延迟 5 秒)
echo 正在等待服务启动...
timeout /t 5 >nul

:: 4. 自动打开浏览器 (请修改为你前端显示的实际端口，如 3000, 5173, 8080)
start http://localhost:5173

echo 项目启动成功！
exit