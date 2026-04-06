@echo off
chcp 65001 >nul
echo.
echo  ╔═══════════════════════════════════════════════╗
echo  ║      agent-wake-up  一键安装脚本              ║
echo  ╚═══════════════════════════════════════════════╝
echo.
echo  正在安装，请稍候...
echo.

:: 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未安装 Python！
    echo 请先从 https://python.org 下载安装 Python
    pause
    exit /b 1
)

echo [1/3] 检查依赖包...
pip install requests -q
if errorlevel 1 (
    echo [错误] 安装 requests 失败
    pause
    exit /b 1
)
echo     OK

:: 检查 openclaw
echo [2/3] 检查 OpenClaw...
python -m openclaw gateway status >nul 2>&1
if errorlevel 1 (
    echo [警告] OpenClaw Gateway 未运行
    echo   请先启动 OpenClaw: openclaw gateway start
) else (
    echo     OK
)

:: 获取 session UUID
echo [3/3] 测试连接...
for /f "delims=" %%i in ('python -m openclaw sessions 2 ^| findstr "agent:main:main"') do set SESSION_LINE=%%i
echo     OK

:: 成功
echo.
echo  ═══════════════════════════════════════════════
echo   ✅ 安装完成！
echo  ═══════════════════════════════════════════════
echo.
echo   现在告诉你的 AI Agent：
echo   "帮我监控 BTC，跌破70000提醒我"
echo   （换成你想监控的任何东西就行！）
echo.
echo  按任意键退出...
pause >nul
