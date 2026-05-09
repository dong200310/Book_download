import requests
import time
import re
import os
import csv
from urllib.parse import unquote, quote

def get_config_from_user():
    """从用户输入获取配置参数"""
    print("=" * 60)
    print("📚 批量图书下载系统 - 配置向导")
    print("=" * 60)

    # CSV文件路径
    default_csv = "cleaned_file.csv"
    csv_input = input(f"请输入CSV文件路径 (直接回车使用默认: {default_csv}): ").strip()
    CSV_FILE = csv_input if csv_input else default_csv

    # 检查文件是否存在
    if not os.path.exists(CSV_FILE):
        print(f"⚠️  警告: 文件 '{CSV_FILE}' 不存在")
        csv_input = input(f"请重新输入CSV文件路径: ").strip()
        if csv_input:
            CSV_FILE = csv_input

    # 下载目录
    default_dir = r"G:\图书测试（下载）"
    dir_input = input(f"请输入下载目录 (直接回车使用默认: {default_dir}): ").strip()
    DOWNLOAD_DIR = dir_input if dir_input else default_dir

    # 创建下载目录
    try:
        os.makedirs(DOWNLOAD_DIR, exist_ok=True)
        print(f"✓ 下载目录已设置: {DOWNLOAD_DIR}")
    except Exception as e:
        print(f"❌ 无法创建下载目录: {e}")
        dir_input = input(f"请重新输入下载目录: ").strip()
        if dir_input:
            DOWNLOAD_DIR = dir_input
            os.makedirs(DOWNLOAD_DIR, exist_ok=True)

    # 最大下载数
    max_input = input(f"请输入最大下载数量 (直接回车下载全部书籍): ").strip()
    try:
        MAX_BOOKS = int(max_input) if max_input else None  # None表示下载全部
    except ValueError:
        print("⚠️  输入无效，将下载全部书籍")
        MAX_BOOKS = None

    print("=" * 60)
    print("✓ 配置完成!")
    print(f"📄 CSV文件: {CSV_FILE}")
    print(f"📂 下载目录: {DOWNLOAD_DIR}")
    if MAX_BOOKS is None:
        print(f"🔢 最大下载数: 全部")
    else:
        print(f"🔢 最大下载数: {MAX_BOOKS}")
    print("=" * 60)

    return CSV_FILE, DOWNLOAD_DIR, MAX_BOOKS

# 统一的cookies和headers
cookies = {
    '__ddg1_': 'rrZnzJT0GzNl6eUqgrDm',
    '__ddgid_': 'E4kfNRO6Sm8dKxYs',
    '__ddg2_': '14mrH8TGNsbHBzhC',
    '__ddgmark_': 's0O3Y40qo2JABRdb',
    '__ddg5_': 'aaFNslJQpNQaKmC1',
    '__ddg9_': '103.197.71.116',
    '__ddg8_': 'Ucz8qEg9Ffw9ka5t',
    '__ddg10_': '1778130338',
}

headers = {
    'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
    'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
    'cache-control': 'no-cache',
    'pragma': 'no-cache',
    'priority': 'u=0, i',
    'referer': 'https://zh.annas-archive.gl/search?index=&page=1&sort=&display=&q=00000000000',
    'sec-ch-ua': '"Microsoft Edge";v="147", "Not.A/Brand";v="8", "Chromium";v="147"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"Windows"',
    'sec-fetch-dest': 'document',
    'sec-fetch-mode': 'navigate',
    'sec-fetch-site': 'same-origin',
    'sec-fetch-user': '?1',
    'upgrade-insecure-requests': '1',
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Safari/537.36 Edg/147.0.0.0',
    # 'cookie': '__ddg1_=rrZnzJT0GzNl6eUqgrDm; __ddgid_=E4kfNRO6Sm8dKxYs; __ddg2_=14mrH8TGNsbHBzhC; __ddgmark_=s0O3Y40qo2JABRdb; __ddg5_=aaFNslJQpNQaKmC1; __ddg9_=103.197.71.116; __ddg8_=Ucz8qEg9Ffw9ka5t; __ddg10_=1778130338',
}

def search_by_isbn(isbn, csv_title=None):
    """第一步：通过ISBN搜索，获取MD5链接（智能匹配）"""
    print(f"[搜索] ISBN: {isbn}")
    if csv_title:
        print(f"  📚 目标书名: {csv_title}")

    # 如果ISBN中有"-"符号，就剔除
    search_isbn = isbn.replace('-', '') if '-' in isbn else isbn
    print(f"  🔍 搜索关键词: {search_isbn}")

    params = {
        'index': '',
        'page': '1',
        'sort': '',
        'display': '',
        'q': search_isbn,
    }

    max_retries = 3
    for attempt in range(max_retries):
        try:
            response = requests.get('https://zh.annas-archive.gl/search',
                                  params=params, cookies=cookies, headers=headers, timeout=30)

            # 检查服务器错误
            if response.status_code >= 500:
                print(f"  ⚠ 服务器错误 ({response.status_code}), 第{attempt+1}次重试...")
                time.sleep(5 * (attempt + 1))
                continue

            # 检查是否返回错误页面
            if '502 Bad Gateway' in response.text or 'Bad Gateway' in response.text:
                print(f"  ⚠ 网关错误, 第{attempt+1}次重试...")
                time.sleep(5 * (attempt + 1))
                continue

            # 提取所有搜索结果
            all_books = parse_search_results(response.text)

            if not all_books:
                print(f"  ✗ 未找到 {isbn} 的MD5链接")
                return None

            print(f"  ✓ 找到 {len(all_books)} 个搜索结果")

            # 如果提供了CSV中的书名，进行智能匹配
            if csv_title:
                best_match = find_best_match(all_books, csv_title)
                if best_match:
                    print(f"  ✓ 🎯 最佳匹配: {best_match['title'][:50]}...")
                    print(f"  📋 详情: 语言={best_match['language']:8} | 格式={best_match['format']:4} | 大小={best_match['size']:8}")
                    return best_match['md5_url']
                else:
                    # 如果没有找到匹配的，使用第一个结果
                    first_book = all_books[0]
                    print(f"  ⚠ 未找到匹配结果，使用第一个: {first_book['title'][:50]}...")
                    print(f"  📋 详情: 语言={first_book['language']:8} | 格式={first_book['format']:4} | 大小={first_book['size']:8}")
                    return first_book['md5_url']
            else:
                # 没有提供书名，使用第一个结果
                first_book = all_books[0]
                print(f"  ✓ 使用第一个结果: {first_book['title'][:50]}...")
                print(f"  📋 详情: 语言={first_book['language']:8} | 格式={first_book['format']:4} | 大小={first_book['size']:8}")
                return first_book['md5_url']

        except requests.exceptions.RequestException as e:
            print(f"  ⚠ 请求异常: {e}, 第{attempt+1}次重试...")
            time.sleep(5 * (attempt + 1))
            continue
        except Exception as e:
            print(f"  ✗ 搜索出错: {e}")
            return None

    print(f"  ✗ 搜索失败，已达最大重试次数")
    return None

def get_slow_download_link(md5_url):
    """第二步：通过MD5链接获取慢速下载页面链接"""
    print(f"[获取慢速下载链接] {md5_url}")

    max_retries = 3
    for attempt in range(max_retries):
        try:
            response = requests.get(md5_url, cookies=cookies, headers=headers, timeout=30)

            # 检查服务器错误
            if response.status_code >= 500:
                print(f"  ⚠ 服务器错误 ({response.status_code}), 第{attempt+1}次重试...")
                time.sleep(5 * (attempt + 1))
                continue

            # 检查是否返回错误页面
            if '502 Bad Gateway' in response.text or 'Bad Gateway' in response.text:
                print(f"  ⚠ 网关错误, 第{attempt+1}次重试...")
                time.sleep(5 * (attempt + 1))
                continue

            # 从HTML中提取 /slow_download/xxx 路径
            match = re.search(r'href="(/slow_download/[^"]+)"', response.text)
            if match:
                slow_download_path = match.group(1)
                slow_download_url = 'https://zh.annas-archive.gl' + slow_download_path
                print(f"  ✓ 找到慢速下载页面: {slow_download_url}")
                return slow_download_url
            else:
                print(f"  ✗ 未找到慢速下载链接")
                return None

        except requests.exceptions.RequestException as e:
            print(f"  ⚠ 请求异常: {e}, 第{attempt+1}次重试...")
            time.sleep(5 * (attempt + 1))
        except Exception as e:
            print(f"  ✗ 获取慢速下载链接出错: {e}")
            return None

    print(f"  ✗ 获取慢速下载链接失败，已达最大重试次数")
    return None

def download_book(slow_download_url, book_info, download_dir):
    """第三步：处理慢速下载页面倒计时，获取最终下载链接并下载文件"""
    isbn = book_info['isbn']
    title = book_info['title']
    print(f"[处理下载页面] {slow_download_url}")

    try:
        # 使用session保持会话
        session = requests.Session()
        session.cookies.update(cookies)

        # 更新referer为慢速下载页面
        download_headers = headers.copy()
        download_headers['referer'] = slow_download_url

        # 第一次请求：检查倒计时（带重试机制）
        max_retries = 5
        response = None

        for attempt in range(max_retries):
            try:
                response = session.get(slow_download_url, headers=download_headers, timeout=30)

                # 检查服务器错误
                if response.status_code >= 500 or '502 Bad Gateway' in response.text or 'Bad Gateway' in response.text:
                    print(f"  ⚠ 服务器错误 ({response.status_code}), 第{attempt+1}次重试...")
                    time.sleep(5 * (attempt + 1))
                    continue

                # 成功获取响应
                break

            except Exception as e:
                print(f"  ⚠ 请求异常: {e}, 第{attempt+1}次重试...")
                time.sleep(5 * (attempt + 1))
                continue

        # 检查是否成功获取响应
        if response is None or '502 Bad Gateway' in response.text or 'Bad Gateway' in response.text:
            print("  ✗ 无法连接到服务器")
            return False

        # 多次尝试检查倒计时，最多等待3轮
        max_attempts = 3
        for attempt in range(max_attempts):
            # 检查是否有倒计时
            countdown_match = re.search(r'<span\s+class="js-partner-countdown">(\d+)</span>\s+秒后下载', response.text)
            if countdown_match:
                countdown = int(countdown_match.group(1))
                print(f"  ✓ 第{attempt+1}次检测到倒计时: {countdown} 秒")

                # 等待完整的倒计时时间 + 2秒缓冲
                wait_time = countdown + 2
                print(f"  等待 {wait_time} 秒...")
                time.sleep(wait_time)

                # 重新请求页面
                print(f"  重新请求页面...")
                response = session.get(slow_download_url, headers=download_headers, timeout=30)

                # 检查服务器错误
                if response.status_code >= 500 or '502 Bad Gateway' in response.text:
                    print(f"  ⚠ 服务器错误，继续等待...")
                    continue
            else:
                print(f"  ✓ 未检测到倒计时，尝试提取下载链接")
                break

        # 调试信息：显示响应状态
        print(f"  📊 HTTP状态码: {response.status_code}")
        print(f"  📊 页面内容长度: {len(response.text)} 字符")

        # 检查页面是否包含立即下载（可能包含emoji）
        if "立即下载" not in response.text and "download" not in response.text.lower():
            print("  ✗ 页面不包含下载链接")
            print("\n  === 调试信息：页面内容前2000字符 ===")
            print(response.text[:2000])
            print("  === 页面内容结束 ===\n")
            return False

        # 提取最终的实际下载链接（匹配多种可能的格式）
        download_patterns = [
            # 精确匹配 📚立即下载（支持target属性）
            r'<a\s+[^>]*?href="(https://[^"]+)"[^>]*target="_blank"[^>]*>📚立即下载</a>',
            r'<a\s+[^>]*?href="(https://[^"]+)"[^>]*>📚立即下载</a>',
            # 匹配 立即下载
            r'<a\s+[^>]*?href="(https://[^"]+)"[^>]*target="_blank"[^>]*>立即下载</a>',
            r'<a\s+[^>]*?href="(https://[^"]+)"[^>]*>立即下载</a>',
            # 宽泛匹配包含"下载"文字的链接
            r'<a\s+[^>]*?href="(https://[^"]+)"[^>]*>.*?下载.*?</a>',
            # 直接匹配文件扩展名
            r'href="(https://[^"]+\.(pdf|epub|mobi|azw3)[^"]*)"',
        ]

        final_download_url = None
        for pattern in download_patterns:
            match = re.search(pattern, response.text, re.IGNORECASE)
            if match:
                final_download_url = match.group(1)
                print(f"  ✓ 最终下载链接: {final_download_url[:80]}...")
                break

        if not final_download_url:
            print("  ✗ 无法从页面中提取下载链接")
            # 智能调试信息
            if "📚" in response.text or "立即下载" in response.text:
                print("  💡 页面包含下载文字，但正则匹配失败")
                # 尝试找到包含下载链接的部分
                download_section_match = re.search(r'(<a[^>]*>.*?下载.*?</a>)', response.text, re.IGNORECASE)
                if download_section_match:
                    print(f"  📋 找到的下载链接部分: {download_section_match.group(1)[:200]}")
            else:
                print("  💡 页面不包含下载文字")
            return False

        # 下载文件（带重试机制）
        download_headers['accept'] = 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7'

        max_download_retries = 3
        download_response = None

        for download_attempt in range(max_download_retries):
            try:
                download_response = session.get(final_download_url, headers=download_headers,
                                               allow_redirects=True, timeout=60)

                # 检查下载是否成功
                if download_response.status_code >= 500 or '502 Bad Gateway' in download_response.text:
                    print(f"  ⚠ 下载链接服务器错误 ({download_response.status_code}), 第{download_attempt+1}次重试...")
                    time.sleep(3 * (download_attempt + 1))
                    continue

                # 成功获取下载内容
                break

            except Exception as e:
                print(f"  ⚠ 下载异常: {e}, 第{download_attempt+1}次重试...")
                time.sleep(3 * (download_attempt + 1))
                continue

        if download_response is None or download_response.status_code >= 500 or len(download_response.content) == 0:
            print("  ✗ 下载失败")
            return False

        # 从下载链接中提取文件扩展名
        base_filename = unquote(final_download_url.split('/')[-1])

        # 提取文件扩展名
        file_extension = ''
        if '.' in base_filename:
            # 获取最后一个点后面的扩展名
            file_extension = '.' + base_filename.rsplit('.', 1)[-1].lower()
        else:
            # 如果没有扩展名，默认使用.epub
            file_extension = '.epub'

        # 文件名只使用ISBN: {isbn}.{extension}
        simple_filename = f"{isbn}{file_extension}"

        # 保存文件
        file_path = os.path.join(download_dir, simple_filename)
        with open(file_path, 'wb') as f:
            f.write(download_response.content)

        file_size = os.path.getsize(file_path)

        # 检查文件内容的前几个字节，验证文件格式
        with open(file_path, 'rb') as f:
            header = f.read(100)

            # 根据扩展名验证文件格式
            is_valid = False
            if simple_filename.endswith('.epub'):
                if header.startswith(b'PK'):
                    is_valid = True
                    print(f"  ✓ 文件格式确认：EPUB (ZIP格式)")
                else:
                    print(f"  ✗ 警告：文件头不是EPUB格式")
            elif simple_filename.endswith('.pdf'):
                if header.startswith(b'%PDF'):
                    is_valid = True
                    print(f"  ✓ 文件格式确认：PDF")
                else:
                    print(f"  ✗ 警告：文件头不是PDF格式")
            elif simple_filename.endswith('.mobi'):
                is_valid = True
                print(f"  ✓ 文件格式：MOBI")
            else:
                is_valid = True
                print(f"  ✓ 文件格式：{file_extension.upper()}")

        if is_valid:
            # 检查文件大小，过滤小于5KB的无效文件
            min_size_kb = 5
            min_size_bytes = min_size_kb * 1024

            if file_size < min_size_bytes:
                print(f"  ✗ 文件太小: {file_size} 字节 < {min_size_bytes} 字节 ({min_size_kb}KB)")
                print(f"  🗑️  删除无效文件: {simple_filename}")
                # 删除小文件
                try:
                    os.remove(file_path)
                    print(f"  ✓ 文件已删除")
                except Exception as e:
                    print(f"  ⚠️  删除文件失败: {e}")
                return False

            print(f"  ✓ 下载成功: {simple_filename} ({file_size} 字节)")
            return True
        else:
            print(f"  ✗ 文件格式错误: {simple_filename}")
            # 删除格式错误的文件
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
                    print(f"  ✓ 已删除无效文件")
            except Exception as e:
                print(f"  ⚠️  删除文件失败: {e}")
            return False

    except Exception as e:
        print(f"  ✗ 下载出错: {e}")
        return False

def read_books_from_csv(csv_file):
    """从CSV文件中读取ISBN编码和title信息"""
    books_list = []

    try:
        with open(csv_file, 'r', encoding='utf-8') as f:
            # 尝试检测CSV格式
            sample = f.read(1024)
            f.seek(0)

            # 尝试不同的分隔符
            sniffer = csv.Sniffer()
            try:
                delimiter = sniffer.sniff(sample).delimiter
            except:
                delimiter = ','  # 默认逗号

            reader = csv.reader(f, delimiter=delimiter)

            # 查找列索引
            headers = next(reader, [])
            # 移除BOM标记和空白字符
            headers = [h.strip('﻿').strip() for h in headers]
            print(f"CSV文件列: {headers}")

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
                print("未找到ISBN列，使用第一列")

            if title_col is None:
                # 如果没有找到title列，尝试第二列或第三列
                for i in range(1, min(4, len(headers))):
                    if i != isbn_col:
                        title_col = i
                        break
                print(f"使用第{title_col+1}列作为title列")

            # 读取ISBN和title数据
            for row in reader:
                if len(row) > max(isbn_col, title_col or 0):
                    isbn = row[isbn_col].strip()
                    # 获取title，如果没有title列则使用默认值
                    title = row[title_col].strip() if title_col is not None and title_col < len(row) else ""

                    # 只要ISBN不为空就接受（不做格式验证）
                    if isbn:
                        books_list.append({
                            'isbn': isbn,
                            'title': title if title else f"Book_{isbn}"
                        })

        print(f"从CSV中读取到 {len(books_list)} 个有效书籍信息")
        return books_list

    except FileNotFoundError:
        print(f"错误: 找不到CSV文件 {csv_file}")
        return []
    except Exception as e:
        print(f"读取CSV文件出错: {e}")
        return []

def save_success_isbns(success_isbns, download_dir):
    """保存成功的ISBN到txt文件"""
    try:
        isbn_file_path = os.path.join(download_dir, "成功下载的ISBN.txt")
        with open(isbn_file_path, 'w', encoding='utf-8') as f:
            for isbn in success_isbns:
                f.write(isbn + '\n')

        print(f"\n✓ 成功的ISBN已保存到: 成功下载的ISBN.txt")
        print(f"  共保存 {len(success_isbns)} 个ISBN")

    except Exception as e:
        print(f"\n❌ 保存ISBN文件失败: {e}")

def main():
    # 获取用户配置
    CSV_FILE, DOWNLOAD_DIR, MAX_BOOKS = get_config_from_user()

    print("\n" + "=" * 60)
    print("📚 批量图书下载系统")
    print("=" * 60)
    print(f"📂 下载目录: {DOWNLOAD_DIR}")
    print(f"📄 CSV文件: {CSV_FILE}")
    if MAX_BOOKS is None:
        print(f"🔢 最大下载数: 全部")
    else:
        print(f"🔢 最大下载数: {MAX_BOOKS}")
    print("=" * 60)

    # 读取书籍信息列表
    books_list = read_books_from_csv(CSV_FILE)

    if not books_list:
        print("没有找到有效的书籍信息，程序退出")
        return

    # 限制下载数量
    books_list = books_list[:MAX_BOOKS]
    # 限制下载数量（如果指定了的话）
    original_count = len(books_list)
    if MAX_BOOKS is not None:
        books_list = books_list[:MAX_BOOKS]
        print(f"准备下载 {len(books_list)} 本图书 (共 {original_count} 本)")
    else:
        print(f"准备下载全部 {original_count} 本图书")

    print("=" * 60)

    # 统计信息
    success_count = 0
    fail_count = 0

    # 统计信息
    success_count = 0
    fail_count = 0
    skip_count = 0  # 跳过的书籍数量
    success_isbns = []  # 记录成功的ISBN

    # 逐个处理
    for i, book_info in enumerate(books_list, 1):
        isbn = book_info['isbn']
        title = book_info['title']
        print(f"\n📖 [{i}/{len(books_list)}] 处理: {title} (ISBN: {isbn})")
        print("-" * 60)

        # 检查文件是否已存在
        existing_files = []
        for ext in ['.epub', '.pdf', '.mobi', '.azw3']:
            file_path = os.path.join(DOWNLOAD_DIR, f"{isbn}{ext}")
            if os.path.exists(file_path):
                file_size = os.path.getsize(file_path)
                existing_files.append((ext, file_size, file_path))

        if existing_files:
            # 找到已存在的文件
            ext, file_size, file_path = existing_files[0]
            print(f"  ⏭️  文件已存在: {isbn}{ext} ({file_size} 字节)")
            print(f"  ✓ 跳过下载")
            skip_count += 1
            # 可以选择将已存在的ISBN也加入成功列表
            success_isbns.append(isbn)
            continue

        # 第一步：搜索获取MD5链接（智能匹配）
        md5_url = search_by_isbn(isbn, book_info['title'])
        if not md5_url:
            fail_count += 1
            continue

        # 第二步：获取慢速下载页面链接
        slow_download_url = get_slow_download_link(md5_url)
        if not slow_download_url:
            fail_count += 1
            continue

        # 第三步：处理倒计时并下载文件
        success = download_book(slow_download_url, book_info, DOWNLOAD_DIR)
        if success:
            success_count += 1
            success_isbns.append(isbn)  # 记录成功的ISBN
        else:
            fail_count += 1

        # 避免请求过于频繁，增加延迟
        time.sleep(5)  # 增加到5秒，避免被服务器限制

    # 保存成功的ISBN到txt文件
    if success_isbns:
        save_success_isbns(success_isbns, DOWNLOAD_DIR)

    # 打印统计信息
    print("\n" + "=" * 60)
    print("📊 下载统计")
    print("=" * 60)
    print(f"📚 总书籍数: {original_count} 本")
    if MAX_BOOKS is not None:
        print(f"🎯 本次下载: {len(books_list)} 本 (限制{MAX_BOOKS}本)")
    else:
        print(f"🎯 本次下载: {len(books_list)} 本 (全部)")
    print(f"✅ 成功: {success_count} 本")
    print(f"❌ 失败: {fail_count} 本")
    print(f"⏭️  跳过: {skip_count} 本 (已存在)")
    print(f"📁 文件保存在: {DOWNLOAD_DIR}")
    print("=" * 60)

def parse_search_results(html_content):
    """解析搜索结果HTML，提取所有书籍信息"""
    books = []

    try:
        # 第一步：提取所有/md5/开头的链接
        md5_links_pattern = r'<a\s+href="(/md5/[^"]+)"'
        md5_links = re.findall(md5_links_pattern, html_content)

        # 去重
        md5_links = list(set(md5_links))

        print(f"  📋 解析到 {len(md5_links)} 个MD5链接")

        for md5_path in md5_links:
            # 构建完整的MD5 URL
            md5_url = 'https://zh.annas-archive.gl' + md5_path

            # 提取书名：查找包含该md5_path的<a>标签内容
            title_pattern = r'<a\s+href="(' + re.escape(md5_path) + r')"[^>]*>([^<]+)</a>'
            title_match = re.search(title_pattern, html_content)

            if title_match:
                title = title_match.group(2).strip()
            else:
                title = "未知书名"

            # 尝试提取更多信息（语言、格式、大小）
            language = "未知"
            format_type = "未知"
            size = "未知"

            # 在该链接附近查找包含格式信息的div
            # 查找该MD5链接后的500个字符内的信息
            link_pos = html_content.find(md5_path)
            if link_pos != -1:
                context = html_content[link_pos:link_pos + 500]

                # 提取格式 (PDF/EPUB等)
                format_match = re.search(r'\b(PDF|EPUB|MOBI|AZW3|DJVU)\b', context, re.IGNORECASE)
                if format_match:
                    format_type = format_match.group(1).upper()

                # 提取文件大小
                size_match = re.search(r'(\d+\.?\d*[KMB]B)', context, re.IGNORECASE)
                if size_match:
                    size = size_match.group(1)

                # 提取语言信息
                lang_match = re.search(r'([^\s]+)\s*\[([a-z]{2})\]', context)
                if lang_match:
                    language = f"{lang_match.group(1)} [{lang_match.group(2)}]"

            books.append({
                'md5_url': md5_url,
                'title': title,
                'language': language,
                'format': format_type,
                'size': size
            })

        # 打印所有搜索到的书籍信息
        print(f"\n  📚 搜索到的所有书籍列表：")
        print(f"  {'序号':<4} {'书名':<40} {'语言':<12} {'格式':<6} {'大小':<10}")
        print(f"  {'-'*4} {'-'*40} {'-'*12} {'-'*6} {'-'*10}")
        for i, book in enumerate(books, 1):
            title_short = book['title'][:37] + '...' if len(book['title']) > 40 else book['title']
            print(f"  {i:<4} {title_short:<40} {book['language']:<12} {book['format']:<6} {book['size']:<10}")
        print()

    except Exception as e:
        print(f"  ⚠ 解析搜索结果时出错: {e}")

    return books


def find_best_match(books, csv_title):
    """根据CSV中的书名找到最佳匹配的书籍"""
    if not books:
        return None

    # 清理CSV书名，用于对比
    csv_title_clean = clean_title(csv_title)
    print(f"  📊 对比书名: {csv_title_clean}")

    scored_books = []

    for i, book in enumerate(books):
        book_title_clean = clean_title(book['title'])

        # 计算相似度得分
        score = 0

        # 条件：书名相似度
        if csv_title_clean == book_title_clean:
            score += 100  # 完全匹配
        elif csv_title_clean in book_title_clean or book_title_clean in csv_title_clean:
            score += 80   # 包含关系
        else:
            # 计算相似度
            similarity = calculate_similarity(csv_title_clean, book_title_clean)
            score += int(similarity * 50)

        # 格式偏好 (PDF优先)
        if book['format'] == 'PDF':
            score += 5

        book['score'] = score
        book['csv_similarity'] = calculate_similarity(csv_title_clean, book_title_clean)
        scored_books.append(book)

        #显示前几个匹配结果
        if i < 10 or score > 50:  # 显示高分或前10个结果
            print(f"  [{i+1}] {book['title'][:30]:30} | {book['language']:12} | {book['format']:4} | {score:3}分")

    # 按得分排序，取第一个
    scored_books.sort(key=lambda x: x['score'], reverse=True)

    if scored_books:
        best = scored_books[0]
        return best

    return None


def clean_title(title):
    """清理书名，用于对比"""
    # 移除特殊字符、空格，保留中文和字母数字
    title = re.sub(r'[^\w一-鿿]', '', title)
    title = title.lower().strip()
    return title


def calculate_similarity(title1, title2):
    """计算两个书名的相似度 (0-1)"""
    if not title1 or not title2:
        return 0

    # 简单的相似度计算
    try:
        from difflib import SequenceMatcher
        return SequenceMatcher(None, title1, title2).ratio()
    except:
        # 如果没有difflib，使用简单的字符匹配
        common_chars = set(title1) & set(title2)
        total_chars = set(title1) | set(title2)
        return len(common_chars) / len(total_chars) if total_chars else 0


if __name__ == "__main__":
    main()
