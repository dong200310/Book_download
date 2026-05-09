"""
打包脚本 - 将GUI版批量图书下载系统打包为可执行文件
"""

import os
import sys
import subprocess

def install_requirements():
    """安装打包所需的依赖"""
    print("正在安装打包依赖...")

    requirements = [
        "pyinstaller>=5.0.0",
        "requests>=2.28.0",
    ]

    for req in requirements:
        print(f"安装 {req}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", req])

    print("✓ 依赖安装完成")

def build_exe():
    """打包为可执行文件"""

    print("开始打包...")

    # PyInstaller命令
    pyinstaller_cmd = [
        "pyinstaller",
        "--onefile",                    # 打包为单个exe文件
        "--windowed",                   # GUI程序，无控制台窗口
        "--name=批量图书下载器_GUI版",   # exe文件名
        "--clean",                      # 清理临时文件
        "--noconfirm",                  # 覆盖输出
        "batch_download_gui.py"
    ]

    # 如果有图标文件，添加图标
    if os.path.exists("icon.ico"):
        pyinstaller_cmd.insert(pyinstaller_cmd.index("--name=批量图书下载器_GUI版"), "--icon=icon.ico")

    try:
        subprocess.check_call(pyinstaller_cmd)
        print("✓ 打包完成！")
        print(f"可执行文件位置: dist/批量图书下载器_GUI版.exe")

    except subprocess.CalledProcessError as e:
        print(f"❌ 打包失败: {e}")
        return False

    return True

def main():
    print("=" * 60)
    print("批量图书下载系统（GUI版）- 打包工具")
    print("=" * 60)

    # 检查Python版本
    if sys.version_info < (3, 7):
        print("❌ 需要Python 3.7或更高版本")
        return

    print(f"✓ Python版本: {sys.version}")

    # 检查pathlib冲突
    try:
        import pathlib
        print("⚠️  检测到pathlib包可能与PyInstaller冲突")
        print("建议先执行: python -m pip uninstall pathlib -y")
    except:
        pass

    # 询问是否安装依赖
    install = input("是否安装/更新打包依赖？(y/n): ").lower()
    if install == 'y':
        install_requirements()

    # 开始打包
    print("\n开始打包过程...")
    if build_exe():
        print("\n" + "=" * 60)
        print("打包成功！")
        print("=" * 60)
        print("📁 可执行文件: dist/批量图书下载器_GUI版.exe")
        print("\n使用说明:")
        print("1. 将exe文件复制到任意文件夹")
        print("2. 准备CSV文件（包含isbn和title列）")
        print("3. 双击运行exe文件")
        print("4. 在GUI界面中配置参数:")
        print("   - 选择CSV文件路径")
        print("   - 选择下载目录")
        print("   - 配置Cookies和Headers（如需要）")
        print("   - 点击'开始下载'按钮")
        print("5. 查看下载进度和日志")
        print("\n功能特点:")
        print("- ✅ 图形界面操作简单")
        print("- ✅ 可配置Cookies和Headers")
        print("- ✅ 实时显示下载进度")
        print("- ✅ 智能书名匹配")
        print("- ✅ 支持停止/继续下载")
        print("- ✅ 保存成功的ISBN列表")
        print("=" * 60)

if __name__ == "__main__":
    main()
