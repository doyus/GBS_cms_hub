@echo off
chcp 65001 >nul
title GBS CMS Hub 快速启动

echo ========================================
echo     GBS CMS Hub 快速启动脚本
echo ========================================
echo.

:: 激活虚拟环境
echo [1/3] 激活虚拟环境: solor01
call workon solor01
if errorlevel 1 (
    echo [错误] 虚拟环境激活失败
    pause
    exit /b 1
)
echo [√] 完成
echo.

:: 数据库迁移
echo [2/3] 数据库迁移...
python manage.py migrate >nul 2>&1
echo [√] 完成
echo.

:: 启动服务器
echo [3/3] 启动开发服务器...
echo.
echo ========================================
echo        服务器已启动
echo ========================================
echo 访问地址: http://127.0.0.1:8000/
echo 后台地址: http://127.0.0.1:8000/admin/
echo.
echo 按 Ctrl+C 停止
echo ========================================
echo.

python manage.py runserver

pause
