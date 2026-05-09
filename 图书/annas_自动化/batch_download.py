import requests
from urllib.parse import urljoin
import time
import re
import csv
import os
from datetime import datetime
from bs4 import BeautifulSoup

class BookDownloader:
    def __init__(self, download_dir="G:\\图书测试_v5"):
        self.base_url = 'https://zh.annas-archive.gl'
        self.download_dir = download_dir
        self.session = requests.Session()
        self.success_file = os.path.join(self.download_dir, "downloaded_isbns.txt")

        # 创建下载目录
        os.makedirs(self.download_dir, exist_ok=True)

        # 设置cookies和headers
        self.session.cookies.update({
    'ddg_last_challenge': '1778291752422',
    '__ddg1_': 'rrZnzJT0GzNl6eUqgrDm',
    '__ddgid_': 'E4kfNRO6Sm8dKxYs',
    '__ddg2_': '14mrH8TGNsbHBzhC',
    '__ddg3': 'YxGE22iTHof8YIMP',
    '__ddgmark_': 'xPav2YqTzplX5hT0',
    '__ddg9_': '54.179.175.31',
    '__ddg5_': 'ecj4Dlai9tJdBdwb',
    '__ddg8_': 'scLwm0BfWJdxcB5Z',
    '__ddg10_': '1778291756',
})

        self.session.headers.update({
            'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
            'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        })

        # IP限制关键词
        self.rate_limit_keywords = [
            'Too many downloads',
            'same IP address',
            'rate limit',
            'too many requests',
            '访问过于频繁',
            '请求过多'
        ]

    def load_downloaded_isbns(self):
        """加载已下载的ISBN列表"""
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

    def check_file_exists_and_valid(self, isbn):
        """检查文件是否存在且大小符合要求"""
        extensions = ['.pdf', '.epub', '.mobi', '.zip']
        for ext in extensions:
            file_path = os.path.join(self.download_dir, f"{isbn}{ext}")
            if os.path.exists(file_path):
                file_size = os.path.getsize(file_path)
                if file_size >= 10 * 1024:  # 大于10KB
                    return True
        return False

    def check_rate_limit(self, response_text):
        """检查是否触发IP限制"""
        text_lower = response_text.lower()
        for keyword in self.rate_limit_keywords:
            if keyword.lower() in text_lower:
                return True
        return False

    def wait_if_needed(self, wait_minutes=10):
        """如果触发IP限制则等待"""
        print(f"⏰ 检测到IP限制，等待 {wait_minutes} 分钟...")
        wait_seconds = wait_minutes * 60
        for remaining in range(wait_seconds, 0, -1):
            minutes, seconds = divmod(remaining, 60)
            print(f"剩余时间: {minutes:02d}:{seconds:02d} ", end='\r')
            time.sleep(1)
        print("✅ 等待完成")

    def read_csv_books(self, csv_file):
        """读取CSV文件中的ISBN和标题信息"""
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
                        books.append({'isbn': isbn, 'title': title})

            print(f"✅ 成功读取 {len(books)} 本书籍信息")
            return books

        except FileNotFoundError:
            print(f"❌ 文件不存在: {csv_file}")
            return []
        except Exception as e:
            print(f"❌ 读取CSV文件失败: {e}")
            return []

    def search_book(self, title):
        """搜索书籍"""
        params = {
            'q': title,
            'page': '1',
            'ext': ['pdf', 'epub', 'mobi'],
            'lang': 'zh'
        }

        try:
            response = self.session.get(f'{self.base_url}/search', params=params, timeout=30)
            response.raise_for_status()
            return response
        except Exception as e:
            print(f"❌ 搜索失败: {e}")
            return None

    def find_best_match(self, html_content, title):
        """从搜索结果中找到最佳匹配"""
        soup = BeautifulSoup(html_content, 'html.parser')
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
            keywords = title_lower.split()[:3]
            for keyword in keywords:
                if len(keyword) > 2 and keyword in link_title_lower:
                    score += 1

            if score > best_score:
                best_score = score
                best_match = {'title': link_title, 'href': href, 'score': score}

        return best_match

    def get_download_links(self, detail_html):
        """从详情页获取下载链接"""
        soup = BeautifulSoup(detail_html, 'html.parser')
        download_links = []

        # 优先查找外部下载服务器链接
        for link in soup.find_all('a', href=re.compile(r'momot\.rs|file\.density|dailyland', re.I)):
            href = link['href']
            text = link.get_text(strip=True)
            download_links.insert(0, {'url': href, 'description': text, 'priority': 'high'})

        # 查找其他下载链接
        for link in soup.find_all('a', href=re.compile(r'/slow_download/')):
            href = link['href']
            text = link.get_text(strip=True)
            download_links.append({'url': f"{self.base_url}{href}", 'description': text, 'priority': 'normal'})

        return download_links

    def handle_countdown_and_download(self, download_url, isbn):
        """处理倒计时并下载文件"""
        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = self.session.get(download_url, timeout=60, allow_redirects=True)

                if self.check_rate_limit(response.text):
                    if attempt < max_retries - 1:
                        self.wait_if_needed(10)
                        continue
                    else:
                        return None

                # 检查是否需要等待倒计时
                if 'js-partner-countdown' in response.text:
                    soup = BeautifulSoup(response.text, 'html.parser')
                    countdown = soup.find('span', class_='js-partner-countdown')
                    if countdown:
                        wait_seconds = int(countdown.get_text(strip=True))
                        print(f"⏰ 等待 {wait_seconds} 秒...")
                        for remaining in range(wait_seconds, 0, -1):
                            print(f"剩余时间: {remaining} 秒", end='\r')
                            time.sleep(1)

                        # 重新请求
                        response = self.session.get(download_url, timeout=60, allow_redirects=True)

                # 查找真正的下载链接
                soup = BeautifulSoup(response.text, 'html.parser')

                # 优先找外部下载链接
                external_links = soup.find_all('a', href=re.compile(r'momot\.rs|file\.density', re.I))
                if external_links:
                    final_url = external_links[0]['href']
                    print(f"🎯 找到外部下载链接")
                else:
                    # 查找其他下载链接
                    download_links = soup.find_all('a', href=re.compile(r'\.(pdf|epub|zip)$', re.I))
                    if download_links:
                        final_url = download_links[0]['href']
                    else:
                        return None

                # 下载文件
                return self.download_file(final_url, isbn)

            except Exception as e:
                print(f"❌ 下载尝试 {attempt + 1} 失败: {e}")
                if attempt < max_retries - 1:
                    time.sleep(5)

        return None

    def download_file(self, url, isbn):
        """下载文件并检查大小"""
        try:
            response = self.session.get(url, timeout=120, stream=True)
            response.raise_for_status()

            # 确定文件扩展名
            ext = '.pdf'
            if '.epub' in url.lower():
                ext = '.epub'
            elif '.zip' in url.lower():
                ext = '.zip'
            elif '.mobi' in url.lower():
                ext = '.mobi'

            file_path = os.path.join(self.download_dir, f"{isbn}{ext}")
            print(f"💾 下载到: {file_path}")

            # 下载文件
            total_size = int(response.headers.get('content-length', 0))
            downloaded = 0

            with open(file_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        if total_size > 0:
                            progress = (downloaded / total_size) * 100
                            print(f"进度: {progress:.1f}% ({downloaded/1024/1024:.1f}MB)", end='\r')

            print(f"\n📊 文件大小: {downloaded/1024/1024:.2f} MB")

            # 检查文件大小
            if downloaded < 10 * 1024:
                print(f"❌ 文件大小过小 ({downloaded} bytes < 10KB)，删除文件")
                os.remove(file_path)
                return False

            print(f"✅ 下载成功")
            return True

        except Exception as e:
            print(f"❌ 下载失败: {e}")
            return False

    def batch_download(self, csv_file):
        """批量下载书籍"""
        books = self.read_csv_books(csv_file)
        if not books:
            return

        downloaded_isbns = self.load_downloaded_isbns()

        success_count = 0
        skip_count = 0
        fail_count = 0

        print(f"\n共有 {len(books)} 本书籍需要处理")
        print(f"已下载: {len(downloaded_isbns)} 本")
        print("=" * 60)

        for i, book in enumerate(books, 1):
            isbn = book['isbn']
            title = book['title']

            print(f"\n[{i}/{len(books)}] 处理: {title}")
            print(f"ISBN: {isbn}")

            # 检查是否已下载
            if isbn in downloaded_isbns or self.check_file_exists_and_valid(isbn):
                print(f"✅ 已下载，跳过")
                skip_count += 1
                continue

            # 搜索书籍
            print(f"🔍 搜索中...")
            search_result = self.search_book(title)

            if not search_result:
                print(f"❌ 搜索失败")
                fail_count += 1
                time.sleep(3)
                continue

            # 找最佳匹配
            best_match = self.find_best_match(search_result.text, title)

            if not best_match or best_match['score'] < 2:
                print(f"❌ 未找到匹配书籍")
                fail_count += 1
                time.sleep(3)
                continue

            print(f"✅ 找到: {best_match['title']} (匹配度: {best_match['score']})")

            # 获取详情页
            detail_url = f"{self.base_url}{best_match['href']}"
            try:
                detail_response = self.session.get(detail_url, timeout=30)
                detail_response.raise_for_status()

                # 获取下载链接
                download_links = self.get_download_links(detail_response.text)

                if not download_links:
                    print(f"❌ 未找到下载链接")
                    fail_count += 1
                    time.sleep(3)
                    continue

                # 尝试下载
                selected_link = download_links[0]
                print(f"🎯 下载服务器: {selected_link['description']}")

                success = self.handle_countdown_and_download(selected_link['url'], isbn)

                if success:
                    print(f"✅ 下载成功: {isbn}")
                    self.save_downloaded_isbn(isbn)
                    downloaded_isbns.add(isbn)
                    success_count += 1
                else:
                    print(f"❌ 下载失败: {isbn}")
                    fail_count += 1

            except Exception as e:
                print(f"❌ 处理失败: {e}")
                fail_count += 1

            # 避免请求过快
            time.sleep(3)

        # 打印统计
        print("\n" + "=" * 60)
        print("批量下载完成")
        print("=" * 60)
        print(f"总计: {len(books)} 本")
        print(f"成功: {success_count} 本")
        print(f"跳过: {skip_count} 本")
        print(f"失败: {fail_count} 本")
        print("=" * 60)


def main():
    downloader = BookDownloader(download_dir="G:\\图书测试_v5")
    downloader.batch_download("cleaned_file_part_3.csv")


if __name__ == "__main__":
    main()
