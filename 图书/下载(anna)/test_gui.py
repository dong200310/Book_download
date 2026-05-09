#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
GUI程序调试工具 - 用于诊断"立即显示已完成"的问题
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os

def test_gui_issues():
    """测试GUI程序的常见问题"""

    print("="*60)
    print("GUI程序问题诊断")
    print("="*60)

    # 测试1: 检查CSV文件
    print("\n[测试1] 检查CSV文件...")
    csv_file = "cleaned_file.csv"
    if os.path.exists(csv_file):
        print(f"✓ CSV文件存在: {csv_file}")
        file_size = os.path.getsize(csv_file)
        print(f"  文件大小: {file_size} 字节")

        # 检查文件是否可读
        try:
            with open(csv_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            print(f"  ✓ 文件可读，共{len(lines)}行")
        except Exception as e:
            print(f"  ✗ 文件读取错误: {e}")
    else:
        print(f"✗ CSV文件不存在: {csv_file}")

    # 测试2: 检查下载目录
    print("\n[测试2] 检查下载目录...")
    download_dir = r"G:\图书测试（下载）"
    if os.path.exists(download_dir):
        print(f"✓ 下载目录存在: {download_dir}")
    else:
        print(f"✗ 下载目录不存在: {download_dir}")
        try:
            os.makedirs(download_dir, exist_ok=True)
            print(f"  ✓ 已创建下载目录")
        except Exception as e:
            print(f"  ✗ 创建目录失败: {e}")

    # 测试3: 测试Cookie解析
    print("\n[测试3] 测试Cookie解析...")
    test_cookie = """{
    '__ddg1_': 'test_value',
    '__ddgid_': 'test_value2',
}"""

    try:
        import ast
        cookies = ast.literal_eval(test_cookie)
        print(f"✓ Cookie解析成功: {cookies}")
    except Exception as e:
        print(f"✗ Cookie解析失败: {e}")

    # 测试4: 测试Header解析
    print("\n[测试4] 测试Header解析...")
    test_header = """{
    'accept': 'text/html',
    'user-agent': 'Mozilla',
}"""

    try:
        import ast
        headers = ast.literal_eval(test_header)
        print(f"✓ Header解析成功: {headers}")
    except Exception as e:
        print(f"✗ Header解析失败: {e}")

    # 测试5: 测试参数转换
    print("\n[测试5] 测试参数转换...")
    test_params = {
        "max_books": "",
        "download_interval": "5",
        "retry_count": "3",
        "book_timeout": "5"
    }

    try:
        max_books = int(test_params["max_books"]) if test_params["max_books"] else None
        interval = int(test_params["download_interval"])
        retry = int(test_params["retry_count"])
        timeout = int(test_params["book_timeout"])

        print(f"✓ 参数转换成功:")
        print(f"  max_books: {max_books}")
        print(f"  interval: {interval}")
        print(f"  retry: {retry}")
        print(f"  timeout: {timeout}")
    except Exception as e:
        print(f"✗ 参数转换失败: {e}")

    # 测试6: 检查线程问题
    print("\n[测试6] 测试线程功能...")
    import threading
    import time

    def test_thread():
        print("  [线程] 线程启动...")
        time.sleep(0.1)
        print("  [线程] 线程执行完成")

    thread = threading.Thread(target=test_thread, daemon=True)
    thread.start()
    thread.join(timeout=1.0)

    if thread.is_alive():
        print("✗ 线程超时（daemon=True可能导致问题）")
    else:
        print("✓ 线程正常执行完成")

    print("\n" + "="*60)
    print("诊断完成")
    print("="*60)

if __name__ == "__main__":
    test_gui_issues()

    # 测试实际的GUI程序启动
    print("\n是否启动GUI程序进行测试？(y/n): ", end="")
    choice = input().strip().lower()

    if choice == 'y':
        print("正在启动GUI程序...")
        try:
            # 导入GUI程序
            import sys
            import importlib.util

            spec = importlib.util.spec_from_file_location("batch_download_gui",
                                                          "batch_download_gui.py")
            gui_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(gui_module)

            # 启动GUI
            root = tk.Tk()
            app = gui_module.BookDownloadGUI(root)
            root.mainloop()

        except Exception as e:
            print(f"GUI启动失败: {e}")
            import traceback
            traceback.print_exc()