@echo off
chcp 65001 >nul
echo ========================================
echo GUI问题最终测试
echo ========================================
echo.

echo [步骤1] 运行编码测试...
python encoding_fix_test.py
if errorlevel 1 (
    echo 编码测试失败，请检查Python环境
    pause
    exit /b 1
)

echo.
echo [步骤2] 运行简单测试...
python simple_test.py
if errorlevel 1 (
    echo 简单测试失败
    pause
    exit /b 1
)

echo.
echo ========================================
echo 测试完成！
echo ========================================
echo.
echo 如果所有测试都通过，现在可以启动GUI程序：
echo.
echo 方法1: 双击 run_gui.bat
echo 方法2: python batch_download_gui.py
echo.
echo 注意：
echo - 如果程序立即显示"已完成"，可能是编码问题
echo - 请确保使用 run_gui.bat 启动程序
echo - 不要直接双击 .py 文件（可能有编码问题）
echo.

pause