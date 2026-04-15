@echo off
chcp 65001 >nul
title GBS CMS Hub 启动脚本

echo ========================================
echo       GBS CMS Hub 一键启动脚本
echo ========================================
echo.

:: 设置虚拟环境名称
set VENV_NAME=solor01

:: 检查 workon 命令是否可用
where workon >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到 workon 命令，请确保已安装 virtualenvwrapper-win
    echo.
    echo 安装命令: pip install virtualenvwrapper-win
    echo.
    pause
    exit /b 1
)

:: 激活虚拟环境
echo [1/5] 正在激活虚拟环境: %VENV_NAME%
call workon %VENV_NAME%
if errorlevel 1 (
    echo [错误] 虚拟环境 "%VENV_NAME%" 不存在
    echo.
    echo 请先创建虚拟环境: mkvirtualenv %VENV_NAME%
    echo.
    pause
    exit /b 1
)
echo [√] 虚拟环境已激活
echo.

:: 检查 Python 是否可用
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 虚拟环境中未找到 Python
    pause
    exit /b 1
)

:: 检查 requirements.txt 是否存在
if not exist "requirements.txt" (
    echo [错误] 未找到 requirements.txt 文件
    pause
    exit /b 1
)

:: 安装依赖
echo [2/5] 正在检查并安装依赖...
pip install -r requirements.txt -q
if errorlevel 1 (
    echo [警告] 依赖安装可能存在问题，请检查网络连接
) else (
    echo [√] 依赖安装完成
)
echo.

:: 检查 manage.py 是否存在
if not exist "manage.py" (
    echo [错误] 未找到 manage.py 文件，请确保在项目根目录运行此脚本
    pause
    exit /b 1
)

:: 数据库迁移
echo [3/5] 正在执行数据库迁移...
python manage.py migrate
if errorlevel 1 (
    echo [错误] 数据库迁移失败
    pause
    exit /b 1
)
echo [√] 数据库迁移完成
echo.

:: 创建默认用户
echo [4/5] 正在创建默认数据（部门、分类、用户）...
if exist "create_default_users.py" (
    python create_default_users.py
    echo [√] 默认数据创建完成
) else (
    echo [提示] 未找到 create_default_users.py，跳过默认数据创建
)
echo.

:: 启动开发服务器
echo [5/5] 正在启动开发服务器...
echo.
echo ========================================
echo        服务器启动成功！
echo ========================================
echo.
echo 访问地址:
echo   - 前台首页: http://127.0.0.1:8000/
echo   - 后台管理: http://127.0.0.1:8000/admin/
echo.
echo 默认账号:
echo   - 超级管理员: admin / admin123
echo   - 部门管理员: deptadmin / deptadmin123
echo   - 编辑: editor / editor123
echo   - 审核员: reviewer / reviewer123
echo   - 访客: visitor / visitor123
echo.
echo 按 Ctrl+C 停止服务器
echo ========================================
echo.

:: 启动开发服务器
python manage.py runserver

pause
