@echo off
chcp 65001 >nul
echo ========================================
echo 图书下载器打包工具
echo ========================================
echo.

echo [1/3] 检查PyInstaller...
python -c "import PyInstaller; print('✓ PyInstaller已安装')" 2>nul
if errorlevel 1 (
    echo ✗ PyInstaller未安装，正在安装...
    python -m pip install pyinstaller
)

echo.
echo [2/3] 开始打包程序...
echo 这可能需要几分钟时间，请耐心等待...
echo.

pyinstaller --onefile --windowed --name=图书下载器 --clean --noconfirm batch_download_gui.py

if errorlevel 1 (
    echo.
    echo ❌ 打包失败！
    pause
    exit /b 1
)

echo.
echo [3/3] 打包完成！
echo.
echo ========================================
echo ✓ 打包成功！
echo ========================================
echo.
echo 📁 可执行文件位置: dist\图书下载器.exe
echo.
echo 使用说明:
echo 1. 在dist文件夹中找到"图书下载器.exe"
echo 2. 将exe文件复制到任意文件夹即可使用
echo 3. 准备CSV文件（包含ISBN和标题列）
echo 4. 双击运行程序，在界面中配置参数
echo.
pause