import requests
from urllib.parse import urljoin
import time
import json
import re
import random
from datetime import datetime

class AnnasArchiveClient:
    def __init__(self, download_dir="G:\\图书测试_v5"):
        self.base_url = 'https://zh.annas-archive.gl'
        self.download_dir = download_dir
        self.session = requests.Session()

        # 创建下载目录
        import os
        os.makedirs(self.download_dir, exist_ok=True)

        # 成功下载记录文件
        self.success_file = os.path.join(self.download_dir, "downloaded_isbns.txt")
        self.downloaded_isbns = self.load_downloaded_isbns()

        # 设置cookies
        self.session.cookies.update({
            '__ddg1_': 'rrZnzJT0GzNl6eUqgrDm',
            '__ddgid_': 'E4kfNRO6Sm8dKxYs',
            '__ddg2_': '14mrH8TGNsbHBzhC',
            '__ddg3': 'YxGE22iTHof8YIMP',
            '__ddgmark_': 'xPav2YqTzplX5hT0',
            '__ddg5_': '4Qvb2dRfX2WPZpyM',
            '__ddg9_': '54.179.175.31',
            '__ddg10_': '1778220065',
            '__ddg8_': 'TmBS2rsUCJtbgjRC',
        })

        # 设置headers
        self.session.headers.update({
            'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
            'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
            'cache-control': 'no-cache',
            'pragma': 'no-cache',
            'priority': 'u=0, i',
            'sec-ch-ua': '"Microsoft Edge";v="147", "Not.A/Brand";v="8", "Chromium";v="147"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': '"Windows"',
            'sec-fetch-dest': 'document',
            'sec-fetch-mode': 'navigate',
            'sec-fetch-site': 'same-origin',
            'sec-fetch-user': '?1',
            'upgrade-insecure-requests': '1',
            'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Safari/537.36 Edg/147.0.0.0',
        })

        # IP限制检测关键词
        self.rate_limit_keywords = [
            'Too many downloads',
            'same IP address',
            'rate limit',
            'too many requests',
            '访问过于频繁',
            '请求过多'
        ]

    def check_rate_limit(self, response_text):
        """检查是否触发IP限制"""
        text_lower = response_text.lower()
        for keyword in self.rate_limit_keywords:
            if keyword.lower() in text_lower:
                return True
        return False

    def wait_and_retry(self, url, wait_minutes=10, max_retries=3, **kwargs):
        """检测到限制时暂停并重试"""
        import datetime

        for attempt in range(max_retries):
            try:
                response = self.session.get(url, timeout=kwargs.get('timeout', 30), **{k: v for k, v in kwargs.items() if k != 'timeout'})
                response.raise_for_status()

                # 检查是否触发限制
                if self.check_rate_limit(response.text):
                    if attempt < max_retries - 1:  # 不是最后一次尝试
                        wait_time = wait_minutes * 60
                        wait_until = datetime.datetime.now() + datetime.timedelta(minutes=wait_minutes)

                        print(f"\n" + "=" * 60)
                        print(f"⚠️  检测到IP访问限制")
                        print(f"⏰ 暂停 {wait_minutes} 分钟，将在 {wait_until.strftime('%H:%M:%S')} 恢复")
                        print(f"🔄 当前重试次数: {attempt + 1}/{max_retries}")
                        print("=" * 60)

                        # 倒计时显示
                        for remaining in range(wait_time, 0, -1):
                            minutes, seconds = divmod(remaining, 60)
                            print(f"剩余等待时间: {minutes:02d}:{seconds:02d} ", end='\r')
                            time.sleep(1)

                        print(f"\n✅ 等待完成，重新请求...")
                        continue  # 继续下一次尝试
                    else:
                        print(f"\n❌ 已达到最大重试次数 ({max_retries})，仍受到IP限制")
                        return None

                # 没有触发限制，返回响应
                return response

            except requests.exceptions.RequestException as e:
                if attempt < max_retries - 1:
                    print(f"❌ 请求失败: {e}")
                    print(f"⏰ 等待10秒后重试...")
                    time.sleep(10)
                    continue
                else:
                    print(f"❌ 请求失败且已达到最大重试次数: {e}")
                    return None

        return None

    def load_downloaded_isbns(self):
        """加载已下载的ISBN列表"""
        import os
        isbns = set()
        if os.path.exists(self.success_file):
            with open(self.success_file, 'r', encoding='utf-8') as f:
                for line in f:
                    isbn = line.strip()
                    if isbn:
                        isbns.add(isbn)
        return isbns

    def save_downloaded_isbn(self, isbn):
        """保存成功下载的ISBN到文件"""
        with open(self.success_file, 'a', encoding='utf-8') as f:
            f.write(f"{isbn}\n")
        self.downloaded_isbns.add(isbn)

    def is_book_downloaded(self, isbn):
        """检查书籍是否已下载"""
        import os
        # 检查ISBN记录
        if isbn in self.downloaded_isbns:
            return True

        # 检查文件是否存在
        book_files = [
            os.path.join(self.download_dir, f"{isbn}.pdf"),
            os.path.join(self.download_dir, f"{isbn}.epub"),
            os.path.join(self.download_dir, f"{isbn}.mobi"),
            os.path.join(self.download_dir, f"{isbn}.zip")
        ]

        for file_path in book_files:
            if os.path.exists(file_path):
                # 检查文件大小，大于10KB才认为是有效下载
                if os.path.getsize(file_path) > 10 * 1024:
                    return True

        return False

    def check_file_size(self, file_path, min_size_kb=10):
        """检查文件大小，小于指定大小视为下载失败"""
        import os
        if not os.path.exists(file_path):
            return False

        file_size = os.path.getsize(file_path)
        file_size_kb = file_size / 1024

        if file_size_kb < min_size_kb:
            print(f"⚠️  文件大小过小: {file_size_kb:.2f} KB < {min_size_kb} KB，可能下载失败")
            # 删除小文件
            os.remove(file_path)
            return False

        return True

    def read_csv_books(self, csv_file):
        """读取CSV文件中的ISBN和标题信息"""
        import csv
        books = []

        try:
            with open(csv_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)

                if 'isbn' not in reader.fieldnames or 'title' not in reader.fieldnames:
                    print("❌ CSV文件缺少必要的列: 'isbn' 或 'title'")
                    return []

                for row in reader:
                    isbn = row.get('isbn', '').strip()
                    title = row.get('title', '').strip()

                    if isbn and title:
                        books.append({
                            'isbn': isbn,
                            'title': title
                        })

            print(f"✅ 成功读取 {len(books)} 本书籍信息")
            return books

        except FileNotFoundError:
            print(f"❌ 文件不存在: {csv_file}")
            return []
        except Exception as e:
            print(f"❌ 读取CSV文件失败: {e}")
            return []

    def search(self, query, page=1, file_formats=None, lang='zh'):
        """
        搜索图书

        Args:
            query: 搜索关键词
            page: 页码，默认为1
            file_formats: 文件格式列表，如 ['pdf', 'epub', 'mobi']
            lang: 语言，默认为中文
        """
        if file_formats is None:
            file_formats = ['pdf', 'epub', 'mobi']

        params = {
            'q': query,
            'page': str(page),
            'ext': file_formats,
            'lang': lang,
            'index': '',
            'sort': '',
            'display': '',
        }

        try:
            print(f"正在搜索: {query} (第{page}页)...")
            response = self.session.get(
                f'{self.base_url}/search',
                params=params,
                timeout=30
            )
            response.raise_for_status()

            print(f"请求成功! 状态码: {response.status_code}")
            print(f"响应长度: {len(response.text)} 字符")
            print(f"URL: {response.url}")

            return response

        except requests.exceptions.RequestException as e:
            print(f"请求失败: {e}")
            return None

    def download_book(self, book_url, save_path):
        """
        下载图书

        Args:
            book_url: 图书下载链接
            save_path: 保存路径
        """
        try:
            print(f"正在下载: {book_url}")
            response = self.session.get(
                urljoin(self.base_url, book_url),
                stream=True,
                timeout=60
            )
            response.raise_for_status()

            with open(save_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)

            print(f"下载完成! 保存至: {save_path}")
            return True

        except requests.exceptions.RequestException as e:
            print(f"下载失败: {e}")
            return False

    def get_book_details(self, book_id):
        """
        获取图书详情

        Args:
            book_id: 图书ID
        """
        try:
            url = f'{self.base_url}/book/{book_id}'
            print(f"正在获取图书详情: {url}")
            response = self.session.get(url, timeout=30)
            response.raise_for_status()

            print(f"获取成功! 状态码: {response.status_code}")
            return response

        except requests.exceptions.RequestException as e:
            print(f"获取详情失败: {e}")
            return None


def parse_search_result(html_file, search_query):
    """
    解析搜索结果HTML文件，找到最匹配的书籍
    """
    from bs4 import BeautifulSoup
    import re

    with open(html_file, 'r', encoding='utf-8') as f:
        html_content = f.read()

    soup = BeautifulSoup(html_content, 'html.parser')

    # 查找所有书籍条目
    book_links = soup.find_all('a', href=re.compile(r'/md5/'))

    best_match = None
    best_score = 0

    for link in book_links:
        href = link.get('href', '')
        title = link.get_text(strip=True)

        # 计算匹配分数
        score = 0
        if '1984' in title:
            score += 1
        if '侦探' in title or 'detective' in title.lower():
            score += 1
        if '小说' in title or 'fiction' in title.lower():
            score += 1
        if '年鉴' in title or 'yearbook' in title.lower():
            score += 1

        if score > best_score:
            best_score = score
            best_match = {
                'title': title,
                'href': href,
                'score': score
            }

    return best_match


def extract_download_links(html_content):
    """
    从详情页面中提取所有低速下载链接
    """
    from bs4 import BeautifulSoup

    soup = BeautifulSoup(html_content, 'html.parser')

    # 查找所有低速下载链接
    download_links = soup.find_all('a', href=re.compile(r'/slow_download/'))

    links = []
    for link in download_links:
        href = link.get('href', '')
        text = link.get_text(strip=True)

        if href and '/slow_download/' in href:
            links.append({
                'url': f"https://zh.annas-archive.gl{href}",
                'description': text
            })

    return links


def download_direct_url(client, url, filename=None):
    """
    直接从URL下载文件
    """
    try:
        print(f"正在直接下载: {url}")

        response = client.session.get(url, timeout=120, stream=True)
        response.raise_for_status()

        # 如果没有指定文件名，从URL中提取
        if not filename:
            # 尝试从Content-Disposition头获取文件名
            content_disp = response.headers.get('content-disposition', '')
            if 'filename=' in content_disp:
                import re
                filename_match = re.search(r'filename[^;=\n]*=((["\']).*?\2|[^;\n]*)', content_disp)
                if filename_match:
                    filename = filename_match.group(1).strip('"\'')

            # 如果还是没有，使用默认文件名
            if not filename:
                filename = "downloaded_file.pdf"

        print(f"保存为: {filename}")

        # 显示下载进度
        total_size = int(response.headers.get('content-length', 0))
        downloaded = 0

        with open(filename, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
                    downloaded += len(chunk)
                    if total_size > 0:
                        progress = (downloaded / total_size) * 100
                        print(f"下载进度: {progress:.1f}% ({downloaded/1024/1024:.1f}MB/{total_size/1024/1024:.1f}MB)", end='\r')

        print(f"\n✅ 下载完成! 文件已保存为: {filename}")
        print(f"文件大小: {downloaded/1024/1024:.2f} MB")

        return True, filename

    except Exception as e:
        print(f"❌ 下载失败: {e}")
        return False, None


def batch_download_books(client, csv_file):
    """
    批量下载书籍

    Args:
        client: AnnasArchiveClient实例
        csv_file: CSV文件路径
    """
    import os

    # 读取CSV文件
    print("=" * 60)
    print("批量下载书籍")
    print("=" * 60)
    print(f"CSV文件: {csv_file}")
    print(f"下载目录: {client.download_dir}")
    print("=" * 60)

    books = client.read_csv_books(csv_file)
    if not books:
        print("❌ 没有找到需要下载的书籍")
        return

    print(f"\n共有 {len(books)} 本书籍需要处理")
    print(f"已成功下载: {len(client.downloaded_isbns)} 本")
    print("=" * 60)

    success_count = 0
    skip_count = 0
    fail_count = 0

    for i, book in enumerate(books, 1):
        isbn = book['isbn']
        title = book['title']

        print(f"\n[{i}/{len(books)}] 处理书籍: {title}")
        print(f"ISBN: {isbn}")

        # 检查是否已下载
        if client.is_book_downloaded(isbn):
            print(f"✅ 已下载，跳过")
            skip_count += 1
            continue

        # 搜索书籍
        print(f"🔍 正在搜索...")
        result = client.search(title, page=1)

        if not result:
            print(f"❌ 搜索失败")
            fail_count += 1
            time.sleep(5)  # 避免请求过快
            continue

        # 保存搜索结果（用于调试）
        search_file = os.path.join(client.download_dir, f"search_{isbn}.html")
        with open(search_file, 'w', encoding='utf-8') as f:
            f.write(result.text)

        # 解析搜索结果
        try:
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(result.text, 'html.parser')

            # 查找最匹配的书籍
            book_links = soup.find_all('a', href=re.compile(r'/md5/'))

            best_match = None
            best_score = 0

            for link in book_links:
                href = link.get('href', '')
                link_title = link.get_text(strip=True)

                # 计算匹配分数
                score = 0
                title_lower = title.lower()
                link_title_lower = link_title.lower()

                # 完全匹配
                if title_lower == link_title_lower:
                    score = 10
                # 包含匹配
                elif title_lower in link_title_lower or link_title_lower in title_lower:
                    score = 5

                # 关键词匹配
                keywords = title_lower.split()[:3]  # 取前3个关键词
                for keyword in keywords:
                    if len(keyword) > 2 and keyword in link_title_lower:
                        score += 1

                if score > best_score:
                    best_score = score
                    best_match = {
                        'title': link_title,
                        'href': href,
                        'score': score
                    }

            if best_match and best_score >= 2:
                print(f"✅ 找到匹配书籍: {best_match['title']}")
                print(f"匹配分数: {best_match['score']}")

                # 访问详情页面
                detail_url = f"{client.base_url}{best_match['href']}"
                print(f"📖 正在获取详情页...")

                detail_response = client.wait_and_retry(detail_url, wait_minutes=10, max_retries=3, allow_redirects=True)

                if detail_response and not client.check_rate_limit(detail_response.text):
                    # 提取下载链接
                    download_links = extract_download_links(detail_response.text)

                    if download_links:
                        # 优先选择高优先级的链接
                        selected_link = download_links[0]
                        print(f"🎯 选择下载服务器: {selected_link['description']}")

                        # 下载文件
                        success = download_book_file(client, selected_link['url'], isbn)

                        if success:
                            print(f"✅ 下载成功: {isbn}")
                            client.save_downloaded_isbn(isbn)
                            success_count += 1
                        else:
                            print(f"❌ 下载失败: {isbn}")
                            fail_count += 1
                    else:
                        print(f"❌ 未找到下载链接")
                        fail_count += 1
                else:
                    print(f"❌ 无法访问详情页或受到IP限制")
                    fail_count += 1
            else:
                print(f"❌ 未找到匹配的书籍")
                fail_count += 1

        except Exception as e:
            print(f"❌ 处理失败: {e}")
            fail_count += 1

        # 避免请求过快
        time.sleep(3)

    # 打印统计信息
    print("\n" + "=" * 60)
    print("批量下载完成统计")
    print("=" * 60)
    print(f"总计处理: {len(books)} 本")
    print(f"成功下载: {success_count} 本")
    print(f"跳过已下载: {skip_count} 本")
    print(f"下载失败: {fail_count} 本")
    print("=" * 60)


def download_book_file(client, download_url, isbn):
    """
    下载单本书籍文件

    Args:
        client: AnnasArchiveClient实例
        download_url: 下载链接
        isbn: 书籍ISBN（用于文件命名）

    Returns:
        bool: 下载是否成功
    """
    import os

    try:
        # 访问下载链接（可能会触发倒计时）
        print(f"⏳ 正在访问下载链接...")
        download_response = client.wait_and_retry(download_url, wait_minutes=10, max_retries=3, allow_redirects=True)

        if download_response is None or client.check_rate_limit(download_response.text):
            print(f"❌ 受到IP限制")
            return False

        # 检查是否需要等待倒计时
        if 'text/html' in download_response.headers.get('content-type', ''):
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(download_response.text, 'html.parser')

            countdown_element = soup.find('span', class_='js-partner-countdown')
            if countdown_element:
                wait_seconds = int(countdown_element.get_text(strip=True))
                print(f"⏰ 等待 {wait_seconds} 秒...")

                for remaining in range(wait_seconds, 0, -1):
                    print(f"剩余时间: {remaining} 秒", end='\r')
                    time.sleep(1)

                print(f"\n🔄 重新请求下载链接...")
                download_response = client.wait_and_retry(download_url, wait_minutes=10, max_retries=2, allow_redirects=True)

                if download_response is None:
                    return False

        # 解析真正的下载链接
        if 'text/html' in download_response.headers.get('content-type', ''):
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(download_response.text, 'html.parser')

            # 查找momot.rs等外部下载链接
            external_links = soup.find_all('a', href=re.compile(r'momot\.rs|file\.density|dailyland', re.I))

            if external_links:
                final_url = external_links[0]['href']
                print(f"🎯 找到外部下载链接")
                file_response = client.wait_and_retry(final_url, wait_minutes=5, max_retries=2, stream=True, timeout=120)
            else:
                print(f"❌ 未找到下载链接")
                return False
        else:
            file_response = download_response

        if file_response is None:
            return False

        # 确定文件扩展名
        ext = '.pdf'
        content_disp = file_response.headers.get('content-disposition', '')
        if '.epub' in str(file_response.url):
            ext = '.epub'
        elif '.zip' in str(file_response.url):
            ext = '.zip'
        elif 'filename=' in content_disp and '.pdf' not in content_disp.lower():
            if '.epub' in content_disp:
                ext = '.epub'
            elif '.zip' in content_disp:
                ext = '.zip'

        # 保存文件
        file_path = os.path.join(client.download_dir, f"{isbn}{ext}")
        print(f"💾 保存文件: {file_path}")

        total_size = int(file_response.headers.get('content-length', 0))
        downloaded = 0

        with open(file_path, 'wb') as f:
            for chunk in file_response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
                    downloaded += len(chunk)
                    if total_size > 0:
                        progress = (downloaded / total_size) * 100
                        print(f"下载进度: {progress:.1f}% ({downloaded/1024/1024:.1f}MB/{total_size/1024/1024:.1f}MB)", end='\r')

        print(f"\n📊 下载完成: {downloaded/1024/1024:.2f} MB")

        # 检查文件大小
        if not client.check_file_size(file_path, min_size_kb=10):
            print(f"❌ 文件大小不符合要求，删除文件")
            return False

        print(f"✅ 文件大小验证通过")
        return True

    except Exception as e:
        print(f"❌ 下载过程出错: {e}")
        return False


def main():
    # 创建客户端实例，指定下载目录
    client = AnnasArchiveClient(download_dir="G:\\图书测试_v5")

    # CSV文件路径
    csv_file = "cleaned_file_part_1.csv"

    # 执行批量下载
    batch_download_books(client, csv_file)
            print(f"\n✅ 找到最匹配的书籍:")
            print(f"   标题: {best_match['title']}")
            print(f"   匹配分数: {best_match['score']}")
            print(f"   MD5链接: {best_match['href']}")

            # 拼接完整URL
            detail_url = f"https://zh.annas-archive.gl{best_match['href']}"
            print(f"   完整URL: {detail_url}")

            # 访问详情页面（使用智能重试）
            print("\n" + "=" * 50)
            print("正在访问书籍详情页面...")
            print("=" * 50)

            response = client.wait_and_retry(detail_url, wait_minutes=10, max_retries=3, allow_redirects=True)

            if response is None:
                print("❌ 无法访问详情页面，可能受到IP限制")
                return

            try:
                response.raise_for_status()

                print(f"✅ 成功获取详情页面! 状态码: {response.status_code}")

                # 保存详情页面
                detail_file = "book_detail.html"
                with open(detail_file, 'w', encoding='utf-8') as f:
                    f.write(response.text)
                print(f"   详情页已保存至: {detail_file}")

                # 打印详情页面的前3000个字符
                print("\n" + "=" * 50)
                print("详情页面内容预览:")
                print("=" * 50)
                print(response.text[:3000])

                # 提取所有低速下载链接
                download_links = extract_download_links(response.text)

                if download_links:
                    print("\n" + "=" * 50)
                    print(f"找到 {len(download_links)} 个低速下载链接:")
                    print("=" * 50)
                    for i, link in enumerate(download_links, 1):
                        print(f"{i}. {link['description']}")
                        print(f"   URL: {link['url']}")

                    # 随机选择一个下载链接
                    selected_link = random.choice(download_links)
                    print("\n" + "=" * 50)
                    print(f"🎲 随机选择下载链接:")
                    print("=" * 50)
                    print(f"选中: {selected_link['description']}")
                    print(f"URL: {selected_link['url']}")

                    # 访问低速下载链接（使用智能重试）
                    print("\n正在访问低速下载链接...")
                    download_page_response = client.wait_and_retry(selected_link['url'], wait_minutes=10, max_retries=3, allow_redirects=True)

                    if download_page_response is None:
                        print("❌ 无法访问下载页面，可能受到IP限制，尝试其他下载服务器")

                        # 尝试其他的下载链接
                        print(f"\n尝试其他 {len(download_links) - 1} 个下载服务器...")
                        for i, link in enumerate(download_links):
                            if link['url'] != selected_link['url']:
                                print(f"\n尝试服务器 #{i+2}: {link['description']}")
                                download_page_response = client.wait_and_retry(link['url'], wait_minutes=10, max_retries=2, allow_redirects=True)
                                if download_page_response and not client.check_rate_limit(download_page_response.text):
                                    print(f"✅ 服务器 #{i+2} 可用!")
                                    break

                        if download_page_response is None or client.check_rate_limit(download_page_response.text):
                            print("❌ 所有下载服务器均不可用，请稍后再试")
                            return  # 结束当前下载尝试

                    try:
                        download_page_response.raise_for_status()

                        print(f"✅ 成功访问下载页面! 状态码: {download_page_response.status_code}")
                        print(f"最终URL: {download_page_response.url}")

                        # 检查响应类型
                        content_type = download_page_response.headers.get('content-type', '')

                        # 如果是HTML页面，需要解析获取真正的下载链接
                        if 'text/html' in content_type:
                            print("\n📄 检测到HTML页面，正在分析...")

                            # 保存页面用于调试
                            with open('download_page.html', 'w', encoding='utf-8') as f:
                                f.write(download_page_response.text)

                            # 解析页面查找倒计时和下载链接
                            from bs4 import BeautifulSoup
                            soup = BeautifulSoup(download_page_response.text, 'html.parser')

                            # 检查是否有倒计时
                            countdown_element = soup.find('span', class_='js-partner-countdown')
                            if countdown_element:
                                wait_seconds = int(countdown_element.get_text(strip=True))
                                print(f"⏰ 检测到等待时间: {wait_seconds} 秒")
                                print(f"正在等待... (倒计时进行中)")

                                # 等待指定时间
                                for remaining in range(wait_seconds, 0, -1):
                                    print(f"剩余时间: {remaining} 秒", end='\r')
                                    time.sleep(1)

                                print(f"\n✅ 等待完成! 正在重新获取页面内容...")

                                # 重新请求同一个URL获取更新后的页面
                                final_response = client.session.get(selected_link['url'], timeout=60, allow_redirects=True)
                                final_response.raise_for_status()

                                print(f"重新请求状态码: {final_response.status_code}")
                                print(f"最终URL: {final_response.url}")

                                # 更新download_page.html文件
                                with open('download_page.html', 'w', encoding='utf-8') as f:
                                    f.write(final_response.text)
                                print("✅ 已更新download_page.html文件")

                                # 检查响应类型
                                final_content_type = final_response.headers.get('content-type', '')

                                # 如果是HTML页面，解析获取下载链接
                                if 'text/html' in final_content_type:
                                    print("\n📄 响应为HTML，正在解析下载链接...")

                                    # 使用更新后的HTML内容解析
                                    soup = BeautifulSoup(final_response.text, 'html.parser')

                                    # 查找所有可能的下载链接
                                    potential_links = []

                                    # 方法1: 查找包含下载关键词的链接
                                    for a_tag in soup.find_all('a', href=True):
                                        href = a_tag['href']
                                        text = a_tag.get_text(strip=True).lower()

                                        if any(keyword in text for keyword in ['下载', 'download', '文件', 'file', '获取', 'get']):
                                            if not href.startswith('#') and not 'javascript' in href:
                                                full_url = urljoin(client.base_url, href)
                                                potential_links.append({
                                                    'url': full_url,
                                                    'text': a_tag.get_text(strip=True)
                                                })

                                    # 方法2: 查找所有以常见文件扩展名结尾的链接
                                    for link in soup.find_all('a', href=re.compile(r'\.(pdf|zip|rar|epub|mobi|azw3)$', re.I)):
                                        full_url = urljoin(client.base_url, link['href'])
                                        if full_url not in [item['url'] for item in potential_links]:
                                            potential_links.append({
                                                'url': full_url,
                                                'text': link.get_text(strip=True)
                                            })

                                    # 方法3: 优先查找momot.rs等外部下载服务器的链接
                                    for link in soup.find_all('a', href=re.compile(r'momot\.rs|file\.density|dailyland|ipfs', re.I)):
                                        href = link['href']
                                        if href not in [item['url'] for item in potential_links]:
                                            # 将这类链接放在最前面
                                            potential_links.insert(0, {
                                                'url': href,
                                                'text': link.get_text(strip=True),
                                                'priority': 'high'
                                            })

                                    # 方法4: 查找其他http/https开头的可能下载链接
                                    for link in soup.find_all('a', href=re.compile(r'^https?://', re.I)):
                                        href = link['href']
                                        # 跳过一些明显不是下载链接的URL
                                        if not any(skip in href for skip in ['annas-archive', 'google', 'facebook', 'twitter']):
                                            if href not in [item['url'] for item in potential_links]:
                                                potential_links.append({
                                                    'url': href,
                                                    'text': link.get_text(strip=True),
                                                    'priority': 'normal'
                                                })

                                    if potential_links:
                                        print(f"\n找到 {len(potential_links)} 个潜在的下载链接:")
                                        for i, link in enumerate(potential_links, 1):
                                            priority = link.get('priority', '')
                                            priority_mark = ' ⭐' if priority == 'high' else ''
                                            print(f"{i}.{priority_mark} {link['text']}")
                                            print(f"   URL: {link['url']}")

                                        # 优先选择高优先级的链接（如momot.rs）
                                        selected_link = potential_links[0]
                                        print(f"\n🎯 选择下载链接: {selected_link['text']}")
                                        print(f"   URL: {selected_link['url']}")

                                        # 下载文件（使用智能重试）
                                        print("正在下载文件...")
                                        final_download_url = selected_link['url']

                                        # 对于文件下载，使用较短的重试时间
                                        file_response = client.wait_and_retry(final_download_url, wait_minutes=5, max_retries=2, stream=True, timeout=120)

                                        if file_response is None:
                                            print(f"❌ 无法下载文件，可能受到IP限制")
                                        else:
                                            try:
                                                file_response.raise_for_status()

                                                # 根据URL或响应头确定文件扩展名
                                                ext = '.pdf'
                                                content_disp = file_response.headers.get('content-disposition', '')
                                                if '.zip' in final_download_url or ('filename=' in content_disp and '.zip' in content_disp):
                                                    ext = '.zip'
                                                elif '.rar' in final_download_url:
                                                    ext = '.rar'
                                                elif '.epub' in final_download_url:
                                                    ext = '.epub'

                                                filename = f"1984中国小说年鉴_侦探小说卷_{datetime.now().strftime('%Y%m%d_%H%M%S')}{ext}"
                                                print(f"保存为: {filename}")

                                                # 显示下载进度
                                                total_size = int(file_response.headers.get('content-length', 0))
                                                downloaded = 0

                                                with open(filename, 'wb') as f:
                                                    for chunk in file_response.iter_content(chunk_size=8192):
                                                        if chunk:
                                                            f.write(chunk)
                                                            downloaded += len(chunk)
                                                            if total_size > 0:
                                                                progress = (downloaded / total_size) * 100
                                                                print(f"下载进度: {progress:.1f}% ({downloaded/1024/1024:.1f}MB/{total_size/1024/1024:.1f}MB)", end='\r')

                                                print(f"\n✅ 下载完成! 文件已保存为: {filename}")
                                                print(f"文件大小: {downloaded/1024/1024:.2f} MB")

                                            except Exception as e:
                                                print(f"❌ 文件下载失败: {e}")
                                    else:
                                        print("❌ 未找到明显的下载链接")
                                        print("请检查更新后的download_page.html文件")
                                else:
                                    print(f"❌ 未知的响应类型: {final_content_type}")
                                    print(f"响应头: {dict(final_response.headers)}")
                            else:
                                print("\n📄 未检测到倒计时，直接解析下载链接...")

                                # 原有的解析逻辑
                                potential_links = []

                                for a_tag in soup.find_all('a', href=True):
                                    href = a_tag['href']
                                    text = a_tag.get_text(strip=True).lower()

                                    if any(keyword in text for keyword in ['下载', 'download', '点击', 'click', '开始']):
                                        if not href.startswith('#'):
                                            full_url = urljoin(client.base_url, href)
                                            potential_links.append({
                                                'url': full_url,
                                                'text': a_tag.get_text(strip=True)
                                            })

                                for link in soup.find_all('a', href=re.compile(r'\.(pdf|zip|rar|epub|mobi)$', re.I)):
                                    full_url = urljoin(client.base_url, link['href'])
                                    if full_url not in [item['url'] for item in potential_links]:
                                        potential_links.append({
                                            'url': full_url,
                                            'text': link.get_text(strip=True)
                                        })

                                if potential_links:
                                    print(f"\n找到 {len(potential_links)} 个潜在的下载链接:")
                                    for i, link in enumerate(potential_links, 1):
                                        print(f"{i}. {link['text']}")
                                        print(f"   URL: {link['url']}")

                                    final_download_url = potential_links[0]['url']
                                    print(f"\n🎯 选择下载链接: {final_download_url}")

                                    print("正在下载文件...")
                                    file_response = client.session.get(final_download_url, timeout=60, stream=True)
                                    file_response.raise_for_status()

                                    ext = '.pdf'
                                    if final_download_url.endswith('.zip'):
                                        ext = '.zip'
                                    elif final_download_url.endswith('.rar'):
                                        ext = '.rar'
                                    elif final_download_url.endswith('.epub'):
                                        ext = '.epub'

                                    filename = f"1984中国小说年鉴_侦探小说卷_{datetime.now().strftime('%Y%m%d_%H%M%S')}{ext}"
                                    print(f"保存为: {filename}")

                                    with open(filename, 'wb') as f:
                                        for chunk in file_response.iter_content(chunk_size=8192):
                                            if chunk:
                                                f.write(chunk)

                                    print(f"✅ 下载完成! 文件已保存为: {filename}")
                                else:
                                    print("❌ 未找到明显的下载链接")
                                    print("下载页面已保存为: download_page.html")

                            # 查找所有可能的下载链接
                            potential_links = []

                            # 查找所有a标签
                            for a_tag in soup.find_all('a', href=True):
                                href = a_tag['href']
                                text = a_tag.get_text(strip=True).lower()

                                # 查找包含下载相关关键词的链接
                                if any(keyword in text for keyword in ['下载', 'download', '点击', 'click', '开始']):
                                    if not href.startswith('#'):
                                        full_url = urljoin(client.base_url, href)
                                        potential_links.append({
                                            'url': full_url,
                                            'text': a_tag.get_text(strip=True)
                                        })

                            # 查找所有可能的文件链接
                            for link in soup.find_all('a', href=re.compile(r'\.(pdf|zip|rar|epub|mobi)$', re.I)):
                                full_url = urljoin(client.base_url, link['href'])
                                if full_url not in [item['url'] for item in potential_links]:
                                    potential_links.append({
                                        'url': full_url,
                                        'text': link.get_text(strip=True)
                                    })

                            if potential_links:
                                print(f"\n找到 {len(potential_links)} 个潜在的下载链接:")
                                for i, link in enumerate(potential_links, 1):
                                    print(f"{i}. {link['text']}")
                                    print(f"   URL: {link['url']}")

                                # 选择第一个最有可能的链接
                                final_download_url = potential_links[0]['url']
                                print(f"\n🎯 选择下载链接: {final_download_url}")

                                # 下载文件
                                print("正在下载文件...")
                                file_response = client.session.get(final_download_url, timeout=60, stream=True)
                                file_response.raise_for_status()

                                # 确定文件扩展名
                                ext = '.pdf'
                                if final_download_url.endswith('.zip'):
                                    ext = '.zip'
                                elif final_download_url.endswith('.rar'):
                                    ext = '.rar'
                                elif final_download_url.endswith('.epub'):
                                    ext = '.epub'

                                filename = f"1984中国小说年鉴_侦探小说卷_{datetime.now().strftime('%Y%m%d_%H%M%S')}{ext}"
                                print(f"保存为: {filename}")

                                with open(filename, 'wb') as f:
                                    for chunk in file_response.iter_content(chunk_size=8192):
                                        if chunk:
                                            f.write(chunk)

                                print(f"✅ 下载完成! 文件已保存为: {filename}")
                            else:
                                print("❌ 未找到明显的下载链接")
                                print("请检查 download_page.html 文件以获取更多信息")

                        else:
                            print(f"❌ 未知的响应类型: {content_type}")
                            print("响应头:", dict(download_page_response.headers))
                            # 保存响应用于调试
                            with open('unknown_response.html', 'wb') as f:
                                f.write(download_page_response.content)
                            print("响应已保存为: unknown_response.html")

                    except requests.exceptions.RequestException as e:
                        print(f"❌ 下载过程失败: {e}")

                else:
                    print("❌ 未找到下载链接")

            except requests.exceptions.RequestException as e:
                print(f"❌ 访问详情页失败: {e}")

        else:
            print("❌ 未找到匹配的书籍")

    except FileNotFoundError:
        print(f"❌ 文件不存在: {html_file}")
        print("请先运行搜索生成HTML文件")
    except Exception as e:
        print(f"❌ 解析失败: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
