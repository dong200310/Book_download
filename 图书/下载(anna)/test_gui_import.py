#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试GUI导入 - 验证编码修复是否有效
"""

import sys
import os

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_gui_import():
    """测试GUI模块导入"""
    print("="*60)
    print("GUI导入测试")
    print("="*60)

    print(f"\nPython版本: {sys.version}")
    print(f"平台: {sys.platform}")
    print(f"stdout: {sys.stdout}")
    print(f"stderr: {sys.stderr}")

    try:
        print("\n[测试1] 导入GUI模块...")
        import batch_download_gui
        print("[OK] GUI模块导入成功")

        print("\n[测试2] 检查GUI类...")
        if hasattr(batch_download_gui, 'BookDownloadGUI'):
            print("[OK] BookDownloadGUI类存在")
        else:
            print("[FAIL] BookDownloadGUI类不存在")
            return False

        print("\n[测试3] 检查必要的函数...")
        required_functions = [
            'main',
            'BookDownloadGUI'
        ]

        for func in required_functions:
            if hasattr(batch_download_gui, func):
                print(f"  [OK] {func} 存在")
            else:
                print(f"  [FAIL] {func} 不存在")
                return False

        print("\n" + "="*60)
        print("[OK] 所有测试通过")
        print("="*60)
        return True

    except Exception as e:
        print(f"\n[FAIL] 导入失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_gui_creation():
    """测试GUI创建（不显示窗口）"""
    try:
        print("\n[测试4] 创建GUI实例...")
        import batch_download_gui
        import tkinter as tk

        # 创建隐藏的根窗口
        root = tk.Tk()
        root.withdraw()  # 隐藏窗口

        # 创建GUI实例
        app = batch_download_gui.BookDownloadGUI(root)
        print("[OK] GUI实例创建成功")

        # 销毁窗口
        root.destroy()
        print("[OK] GUI实例销毁成功")

        return True
    except Exception as e:
        print(f"[FAIL] GUI创建失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("开始GUI测试...\n")

    # 测试1: 导入模块
    if not test_gui_import():
        print("\n[FAIL] 导入测试失败")
        sys.exit(1)

    # 测试2: 创建GUI
    if not test_gui_creation():
        print("\n[FAIL] 创建测试失败")
        sys.exit(1)

    print("\n" + "="*60)
    print("[OK] 所有测试通过！GUI程序可以正常使用")
    print("="*60)
    print("\n现在可以运行GUI程序：")
    print("  python batch_download_gui.py")
    print("  或者")
    print("  run_gui.bat")
    sys.exit(0)