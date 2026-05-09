#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
极简测试 - 快速定位GUI问题
"""

import os
import csv
import ast

print("="*60)
print("GUI问题快速定位")
print("="*60)

# 测试1: Cookie解析
print("\n[测试1] Cookie解析...")
test_cookie = """{
    '__ddg1_': 'test_value',
}"""
try:
    cookies = ast.literal_eval(test_cookie)
    print(f"✓ 成功: {cookies}")
except Exception as e:
    print(f"✗ 失败: {e}")

# 测试2: Header解析
print("\n[测试2] Header解析...")
test_header = """{
    'accept': 'text/html',
}"""
try:
    headers = ast.literal_eval(test_header)
    print(f"✓ 成功: {headers}")
except Exception as e:
    print(f"✗ 失败: {e}")

# 测试3: 参数转换
print("\n[测试3] 参数转换...")
try:
    max_books = int("") if "" else None
    interval = int("5")
    print(f"✓ 成功: max_books={max_books}, interval={interval}")
except Exception as e:
    print(f"✗ 失败: {e}")

# 测试4: CSV读取
print("\n[测试4] CSV读取...")
csv_file = "cleaned_file.csv"
if os.path.exists(csv_file):
    try:
        with open(csv_file, 'r', encoding='utf-8') as f:
            sample = f.read(1024)
            f.seek(0)

            try:
                delimiter = csv.Sniffer().sniff(sample).delimiter
            except:
                delimiter = ','

            reader = csv.reader(f, delimiter=delimiter)
            headers = next(reader, [])
            headers = [h.strip('﻿').strip() for h in headers]

            print(f"  CSV列: {headers}")
            print(f"✓ 成功读取CSV")

            # 查找ISBN列
            isbn_col = None
            for i, col in enumerate(headers):
                if 'isbn' in col.lower():
                    isbn_col = i
                    break

            if isbn_col is not None:
                print(f"  找到ISBN列: 第{isbn_col+1}列")
            else:
                print(f"  使用第一列作为ISBN列")

            # 读取第一行数据
            first_row = next(reader, None)
            if first_row:
                isbn = first_row[isbn_col if isbn_col is not None else 0].strip()
                print(f"  第一个ISBN: {isbn}")

    except Exception as e:
        print(f"✗ 失败: {e}")
        import traceback
        traceback.print_exc()
else:
    print(f"✗ CSV文件不存在: {csv_file}")

print("\n" + "="*60)
print("测试完成")
print("="*60)
print("\n如果以上所有测试都成功，问题可能在GUI的线程处理。")
print("建议：直接运行原始的命令行版本测试")
print("python batch_download.py")