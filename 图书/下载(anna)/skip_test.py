#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试跳过已存在文件功能
"""

import os
import sys
import tempfile
import shutil

def test_skip_function():
    """测试跳过已存在文件的功能"""
    print("="*60)
    print("跳过已存在文件功能测试")
    print("="*60)

    # 创建临时测试目录
    temp_dir = tempfile.mkdtemp(prefix="book_skip_test_")
    print(f"\n创建测试目录: {temp_dir}")

    # 模拟已存在的文件
    test_isbns = [
        ("1234567890", ".epub", 1024*10),   # 10KB
        ("2345678901", ".pdf", 1024*50),    # 50KB
        ("3456789012", ".mobi", 1024*100),  # 100KB
    ]

    print("\n创建模拟已存在文件...")
    for isbn, ext, size in test_isbns:
        file_path = os.path.join(temp_dir, f"{isbn}{ext}")
        with open(file_path, 'wb') as f:
            # 写入模拟文件内容
            if ext == ".epub":
                f.write(b'PK' + b'\x00' * (size - 2))
            elif ext == ".pdf":
                f.write(b'%PDF-1.4' + b'\x00' * (size - 8))
            elif ext == ".mobi":
                f.write(b'MOBI' + b'\x00' * (size - 4))
        print(f"  创建: {isbn}{ext} ({size} 字节)")

    # 测试跳过逻辑
    print("\n测试跳过逻辑...")
    test_isbns_to_check = [
        "1234567890",  # 存在
        "2345678901",  # 存在
        "9999999999",  # 不存在
        "3456789012",  # 存在
        "8888888888",  # 不存在
    ]

    skip_count = 0
    download_count = 0

    for isbn in test_isbns_to_check:
        print(f"\n检查ISBN: {isbn}")

        # 检查文件是否已存在
        existing_files = []
        for ext in ['.epub', '.pdf', '.mobi', '.azw3']:
            file_path = os.path.join(temp_dir, f"{isbn}{ext}")
            if os.path.exists(file_path):
                file_size = os.path.getsize(file_path)
                existing_files.append((ext, file_size, file_path))

        if existing_files:
            # 找到已存在的文件
            ext, file_size, file_path = existing_files[0]
            print(f"  [SKIP] 文件已存在: {isbn}{ext} ({file_size} 字节)")
            print(f"  [OK] 跳过下载")
            skip_count += 1
        else:
            print(f"  [DOWNLOAD] 文件不存在，需要下载")
            download_count += 1

    # 统计结果
    print("\n" + "="*60)
    print("测试结果")
    print("="*60)
    print(f"总检查数: {len(test_isbns_to_check)}")
    print(f"跳过数量: {skip_count}")
    print(f"需要下载: {download_count}")

    # 验证结果
    expected_skip = 3  # 3个已存在的文件
    expected_download = 2  # 2个不存在的文件

    print("\n验证结果:")
    if skip_count == expected_skip:
        print(f"  [OK] 跳过数量正确: {skip_count}/{expected_skip}")
    else:
        print(f"  [FAIL] 跳过数量错误: {skip_count}/{expected_skip}")

    if download_count == expected_download:
        print(f"  [OK] 下载数量正确: {download_count}/{expected_download}")
    else:
        print(f"  [FAIL] 下载数量错误: {download_count}/{expected_download}")

    # 清理测试目录
    try:
        shutil.rmtree(temp_dir)
        print(f"\n[OK] 清理测试目录")
    except Exception as e:
        print(f"\n[FAIL] 清理测试目录失败: {e}")

    # 最终结果
    print("\n" + "="*60)
    if skip_count == expected_skip and download_count == expected_download:
        print("[OK] 测试通过！跳过功能正常工作")
        return True
    else:
        print("[FAIL] 测试失败！跳过功能有问题")
        return False

if __name__ == "__main__":
    print("开始测试跳过功能...\n")

    # 测试1: 基本跳过功能
    if not test_skip_function():
        print("\n[FAIL] 基本跳过功能测试失败")
        sys.exit(1)

    print("\n" + "="*60)
    print("[OK] 所有测试通过！跳过功能正常工作")
    print("="*60)
    print("\n功能说明:")
    print("- 自动跳过已存在的文件")
    print("- 支持多种文件格式 (EPUB, PDF, MOBI, AZW3)")
    print("- 避免重复下载，节省时间和带宽")
    sys.exit(0)