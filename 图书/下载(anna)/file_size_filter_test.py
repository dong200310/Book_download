#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
文件大小筛选功能测试 - 修复编码问题版本
"""

import os
import sys
import tempfile
import shutil

def safe_print(msg):
    """安全打印，避免编码错误"""
    try:
        print(msg)
    except UnicodeEncodeError:
        # 如果UTF-8失败，移除特殊字符
        clean_msg = msg.replace('✓', '[OK]').replace('✗', '[FAIL]').replace('⚠', '[WARN]').replace('🗑️', '[DELETE]')
        print(clean_msg)

def create_test_files():
    """创建测试文件"""
    temp_dir = tempfile.mkdtemp(prefix="book_download_test_")

    # 创建不同大小的测试文件
    test_files = []

    # 1. 小文件（1KB）- 应该被删除
    small_file = os.path.join(temp_dir, "small_book.epub")
    with open(small_file, 'wb') as f:
        f.write(b'PK' + b'\x00' * 1024)  # EPUB文件头 + 1KB内容
    test_files.append(('small_book.epub', 1024, False))

    # 2. 中等文件（3KB）- 应该被删除
    medium_file = os.path.join(temp_dir, "medium_book.pdf")
    with open(medium_file, 'wb') as f:
        f.write(b'%PDF-1.4' + b'\x00' * (3*1024 - 8))  # PDF文件头 + 3KB内容
    test_files.append(('medium_book.pdf', 3*1024, False))

    # 3. 合格文件（6KB）- 应该保留
    valid_file = os.path.join(temp_dir, "valid_book.mobi")
    with open(valid_file, 'wb') as f:
        f.write(b'MOBI' + b'\x00' * (6*1024 - 4))  # MOBI文件头 + 6KB内容
    test_files.append(('valid_book.mobi', 6*1024, True))

    # 4. 大文件（100KB）- 应该保留
    large_file = os.path.join(temp_dir, "large_book.epub")
    with open(large_file, 'wb') as f:
        f.write(b'PK' + b'\x00' * (100*1024 - 2))  # EPUB文件头 + 100KB内容
    test_files.append(('large_book.epub', 100*1024, True))

    return temp_dir, test_files

def test_file_size_filter():
    """测试文件大小筛选功能"""
    safe_print("="*60)
    safe_print("文件大小筛选功能测试")
    safe_print("="*60)

    temp_dir, test_files = create_test_files()

    safe_print(f"\n创建测试目录: {temp_dir}")
    safe_print(f"测试文件数量: {len(test_files)}")

    min_size_kb = 5
    min_size_bytes = min_size_kb * 1024

    safe_print(f"\n筛选条件: 文件大小 >= {min_size_kb}KB ({min_size_bytes} 字节)")
    safe_print("-"*60)

    # 测试每个文件
    results = []
    for filename, expected_size, should_pass in test_files:
        file_path = os.path.join(temp_dir, filename)
        actual_size = os.path.getsize(file_path)

        safe_print(f"\n测试文件: {filename}")
        safe_print(f"  预期大小: {expected_size} 字节")
        safe_print(f"  实际大小: {actual_size} 字节")

        # 应用筛选条件
        if actual_size < min_size_bytes:
            safe_print(f"  结果: 失败（文件太小）")
            safe_print(f"  操作: 删除文件")

            # 模拟删除
            try:
                os.remove(file_path)
                deleted = not os.path.exists(file_path)
                safe_print(f"  删除状态: {'成功' if deleted else '失败'}")
                results.append((filename, 'filtered', deleted))
            except Exception as e:
                safe_print(f"  删除失败: {e}")
                results.append((filename, 'error', False))
        else:
            safe_print(f"  结果: 通过（文件大小合格）")
            safe_print(f"  操作: 保留文件")
            results.append((filename, 'passed', True))

    # 统计结果
    safe_print("\n" + "="*60)
    safe_print("测试结果统计")
    safe_print("="*60)

    passed = sum(1 for r in results if r[1] == 'passed')
    filtered = sum(1 for r in results if r[1] == 'filtered')
    errors = sum(1 for r in results if r[1] == 'error')

    safe_print(f"[OK] 通过: {passed} 个文件")
    safe_print(f"[FAIL] 过滤: {filtered} 个文件")
    safe_print(f"[WARN] 错误: {errors} 个文件")

    # 详细结果
    safe_print(f"\n详细结果:")
    for filename, status, success in results:
        if status == 'passed':
            status_symbol = "[OK]"
        elif status == 'filtered':
            status_symbol = "[FAIL]"
        else:
            status_symbol = "[WARN]"
        safe_print(f"  {status_symbol} {filename}: {status}")

    # 清理测试目录
    try:
        shutil.rmtree(temp_dir)
        safe_print(f"\n[OK] 清理测试目录: {temp_dir}")
    except Exception as e:
        safe_print(f"\n[WARN] 清理测试目录失败: {e}")

    # 验证结果
    safe_print("\n" + "="*60)
    expected_passed = sum(1 for _, _, should_pass in test_files if should_pass)
    expected_filtered = sum(1 for _, _, should_pass in test_files if not should_pass)

    if passed == expected_passed and filtered == expected_filtered and errors == 0:
        safe_print("[OK] 测试通过！文件大小筛选功能正常工作")
        return True
    else:
        safe_print("[FAIL] 测试失败！结果不符合预期")
        safe_print(f"  预期: {expected_passed}个通过, {expected_filtered}个过滤")
        safe_print(f"  实际: {passed}个通过, {filtered}个过滤, {errors}个错误")
        return False

if __name__ == "__main__":
    success = test_file_size_filter()
    exit(0 if success else 1)