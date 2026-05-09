@echo off
chcp 65001 >nul
echo ========================================
echo 图书下载器启动脚本
echo ========================================
echo.

echo [1/2] 检查Python环境...
python --version
if errorlevel 1 (
    echo 错误: Python未安装或不在PATH中
    pause
    exit /b 1
)

echo.
echo [2/2] 启动GUI程序...
echo.

REM 设置UTF-8编码
set PYTHONIOENCODING=utf-8

REM 启动GUI程序
python batch_download_gui.py

if errorlevel 1 (
    echo.
    echo 程序异常退出
    pause
)