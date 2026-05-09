@echo off
chcp 65001 >nul
echo ========================================
echo 跳过已存在文件功能 - 快速指南
echo ========================================
echo.

echo 📋 功能说明
echo -------------
echo 自动检测并跳过已下载的文件，避免重复下载
echo - 根据ISBN检测文件是否存在
echo - 支持多种格式: EPUB, PDF, MOBI, AZW3
echo - 显示跳过统计信息
echo.

echo 🎯 主要优势
echo -------------
echo 1. 节省时间 - 不重复下载已有文件
echo 2. 节省资源 - 减少网络请求和服务器负载
echo 3. 断点续传 - 支持中断后继续下载
echo 4. 增量更新 - 定期运行只下载新书
echo.

echo 📊 使用示例
echo -------------
echo 下载日志:
echo   📖 [1/100] 处理: 某某书籍 (ISBN: 1234567890)
echo     ⏭️  文件已存在: 1234567890.epub (1048576 字节)
echo     ✓ 跳过下载
echo.

echo 统计信息:
echo   📚 总书籍数: 100 本
echo   ✅ 成功: 50 本
echo   ❌ 失败: 10 本
echo   ⏭️  跳过: 40 本 (已存在)
echo.

echo 🧪 测试功能
echo -------------
echo 运行测试脚本验证功能：
echo   python skip_test.py
echo.

echo 🔧 修改的文件
echo -------------
echo [1] batch_download.py - 命令行版
echo [2] batch_download_gui.py - GUI版
echo.

echo 🚀 立即使用
echo -------------
echo 方法1: 使用命令行版
echo   python batch_download.py
echo.
echo 方法2: 使用GUI版
echo   run_gui.bat
echo.

echo 💡 使用建议
echo -------------
echo 1. 首次下载: 正常运行，下载所有书籍
echo 2. 再次运行: 自动跳过已下载的书籍
echo 3. 定期更新: 定期运行，只下载新增书籍
echo 4. 断点续传: 中断后重新运行，继续下载
echo.

echo 📖 详细说明
echo -------------
echo 查看 "跳过已存在文件功能说明.txt"
echo.

pause