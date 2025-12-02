#!/bin/bash

echo "🚀 正在启动项目..."

# 1. 启动后端 (在后台运行)
# 注意：你需要根据你 Conda 的安装位置调整 source 的路径
# 通常是 ~/anaconda3/etc/profile.d/conda.sh 或 ~/miniconda3/etc/profile.d/conda.sh
source ~/anaconda3/etc/profile.d/conda.sh 2>/dev/null || source ~/miniconda3/etc/profile.d/conda.sh

(cd backend && conda activate book_mgr && python run_server.py) &
BACKEND_PID=$!

# 2. 启动前端 (在后台运行)
(cd frontend && npm run dev) &
FRONTEND_PID=$!

# 3. 等待几秒让服务器初始化
sleep 5

# 4. 打开浏览器 (根据你的端口修改)
# macOS 使用 open，Linux 使用 xdg-open
if [[ "$OSTYPE" == "darwin"* ]]; then
    open "http://localhost:5173"
else
    xdg-open "http://localhost:5173"
fi

# 5. 捕捉退出信号 (Ctrl+C)，同时关闭前后端进程
trap "kill $BACKEND_PID $FRONTEND_PID; exit" SIGINT

echo "项目运行中... 按 Ctrl+C 停止所有服务"
wait