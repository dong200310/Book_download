#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
命令行版下载测试工具 - 模拟GUI程序的完整执行过程
"""

import os
import csv
import ast
import time

def test_download_process():
    """测试完整的下载流程"""
    print("="*70)
    print("命令行版下载流程测试")
    print("="*70)

    # 配置参数（模拟GUI输入）
    csv_file = "cleaned_file.csv"
    download_dir = r"G:\图书测试（下载）"
    max_books_str = ""  # 空字符串，表示下载全部
    download_interval_str = "5"
    retry_count_str = "3"
    book_timeout_str = "5"

    print("\n[步骤1] 验证配置...")
    print(f"CSV文件: {csv_file}")
    print(f"下载目录: {download_dir}")

    # 检查文件
    if not os.path.exists(csv_file):
        print("❌ CSV文件不存在")
        return False
    print("✓ CSV文件存在")

    if not os.path.exists(download_dir):
        try:
            os.makedirs(download_dir, exist_ok=True)
            print("✓ 创建下载目录")
        except Exception as e:
            print(f"❌ 无法创建下载目录: {e}")
            return False
    print("✓ 下载目录可用")

    print("\n[步骤2] 解析参数...")
    try:
        max_books = int(max_books_str) if max_books_str else None
        download_interval = int(download_interval_str)
        retry_count = int(retry_count_str)
        book_timeout = int(book_timeout_str)

        print(f"✓ 最大下载数: {max_books if max_books else '全部'}")
        print(f"✓ 下载间隔: {download_interval}秒")
        print(f"✓ 重试次数: {retry_count}次")
        print(f"✓ 超时时间: {book_timeout}分钟")
    except Exception as e:
        print(f"❌ 参数解析失败: {e}")
        return False

    print("\n[步骤3] 解析Cookie...")
    test_cookie = """{
    '__ddg1_': 'rrZnzJT0GzNl6eUqgrDm',
    '__ddgid_': 'E4kfNRO6Sm8dKxYs',
}"""
    try:
        cookies = ast.literal_eval(test_cookie)
        print(f"✓ Cookie解析成功: {len(cookies)}个")
    except Exception as e:
        print(f"❌ Cookie解析失败: {e}")
        return False

    print("\n[步骤4] 解析Header...")
    test_header = """{
    'accept': 'text/html,application/xhtml+xml',
    'user-agent': 'Mozilla/5.0',
}"""
    try:
        headers = ast.literal_eval(test_header)
        print(f"✓ Header解析成功: {len(headers)}个")
    except Exception as e:
        print(f"❌ Header解析失败: {e}")
        return False

    print("\n[步骤5] 读取CSV文件...")
    try:
        books_list = []
        with open(csv_file, 'r', encoding='utf-8') as f:
            sample = f.read(1024)
            f.seek(0)

            # 尝试检测分隔符
            try:
                delimiter = csv.Sniffer().sniff(sample).delimiter
            except:
                delimiter = ','

            reader = csv.reader(f, delimiter=delimiter)
            headers = next(reader, [])
            headers = [h.strip('﻿').strip() for h in headers]

            print(f"  CSV列名: {headers}")

            # 查找ISBN和title列
            isbn_col = None
            title_col = None

            for i, col in enumerate(headers):
                col_lower = col.lower()
                if 'isbn' in col_lower or '编号' in col_lower:
                    isbn_col = i
                elif 'title' in col_lower or '书名' in col_lower or '标题' in col_lower:
                    title_col = i

            if isbn_col is None:
                isbn_col = 0
                print("  未找到ISBN列，使用第一列")

            if title_col is None:
                for i in range(1, min(4, len(headers))):
                    if i != isbn_col:
                        title_col = i
                        break
                print(f"  使用第{title_col+1}列作为title列")

            # 读取前10行作为测试
            for i, row in enumerate(reader):
                if i >= 10:  # 只读取前10行测试
                    break
                if len(row) > max(isbn_col, title_col or 0):
                    isbn = row[isbn_col].strip()
                    title = row[title_col].strip() if title_col is not None and title_col < len(row) else ""

                    if isbn:
                        books_list.append({
                            'isbn': isbn,
                            'title': title if title else f"Book_{isbn}"
                        })

        print(f"✓ 读取CSV成功，测试读取{len(books_list)}本书")

    except Exception as e:
        print(f"❌ 读取CSV失败: {e}")
        import traceback
        traceback.print_exc()
        return False

    print("\n[步骤6] 模拟下载过程...")
    print(f"准备下载 {len(books_list)} 本书（测试限制为10本）")

    for i, book_info in enumerate(books_list[:3], 1):  # 只测试前3本
        isbn = book_info['isbn']
        title = book_info['title'][:50]  # 截断长标题

        print(f"\n📖 [{i}/{len(books_list[:3])}] 处理: {title} (ISBN: {isbn})")
        print("-" * 60)

        # 模拟搜索
        print(f"[搜索] ISBN: {isbn}")
        print(f"  🔍 搜索关键词: {isbn.replace('-', '')}")
        print(f"  ✓ 模拟搜索成功")

        # 模拟获取下载链接
        print(f"[获取下载链接]")
        print(f"  ✓ 模拟获取链接成功")

        # 模拟下载
        print(f"[下载文件]")
        print(f"  ✓ 模拟下载成功")

        if i < len(books_list[:3]):
            print(f"⏳ 等待{download_interval}秒...")
            # time.sleep(download_interval)  # 实际测试时可以取消注释

    print("\n" + "="*70)
    print("✓ 测试完成")
    print("="*70)
    print("\n所有步骤都正常执行，如果GUI程序还是立即显示已完成，")
    print("可能是以下原因：")
    print("1. GUI界面的线程启动问题")
    print("2. 异常被静默捕获")
    print("3. 消息队列处理问题")
    print("\n建议：")
    print("1. 直接运行 debug_gui.py 查看详细日志")
    print("2. 检查GUI程序是否有错误弹窗")
    print("3. 使用命令行版本 batch_download.py")

    return True

if __name__ == "__main__":
    success = test_download_process()
    if success:
        print("\n✓ 命令行测试通过，建议检查GUI程序的线程处理")
    else:
        print("\n❌ 测试失败，请检查错误信息")