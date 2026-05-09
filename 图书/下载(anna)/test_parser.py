#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""测试Cookie和Header解析功能"""

import ast

def test_parse_cookies():
    """测试Cookie解析"""
    print("测试Cookie解析...")

    # 测试Python字典格式
    cookie_text = """{
    '__ddg1_': 'rrZnzJT0GzNl6eUqgrDm',
    '__ddgid_': 'E4kfNRO6Sm8dKxYs',
    '__ddg2_': '14mrH8TGNsbHBzhC',
}"""

    try:
        cookies = ast.literal_eval(cookie_text)
        print(f"✓ Python字典格式解析成功: {cookies}")
    except Exception as e:
        print(f"✗ Python字典格式解析失败: {e}")

    # 测试简单格式
    simple_cookie = """__ddg1_=rrZnzJT0GzNl6eUqgrDm
__ddgid_=E4kfNRO6Sm8dKxYs"""

    cookies = {}
    for line in simple_cookie.split('\n'):
        line = line.strip()
        if '=' in line and not line.startswith('#'):
            name, value = line.split('=', 1)
            cookies[name.strip()] = value.strip()

    print(f"✓ 简单格式解析成功: {cookies}")

def test_parse_headers():
    """测试Header解析"""
    print("\n测试Header解析...")

    # 测试Python字典格式
    header_text = """{
    'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9',
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)',
}"""

    try:
        headers = ast.literal_eval(header_text)
        print(f"✓ Python字典格式解析成功: {headers}")
    except Exception as e:
        print(f"✗ Python字典格式解析失败: {e}")

    # 测试简单格式
    simple_header = """accept: text/html
user-agent: Mozilla"""

    headers = {}
    for line in simple_header.split('\n'):
        line = line.strip()
        if ':' in line and not line.startswith('#'):
            name, value = line.split(':', 1)
            headers[name.strip()] = value.strip()

    print(f"✓ 简单格式解析成功: {headers}")

if __name__ == "__main__":
    test_parse_cookies()
    test_parse_headers()
    print("\n✓ 所有解析测试完成")