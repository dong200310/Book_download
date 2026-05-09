import requests
import re
import os
import time
import random
import urllib3
from concurrent.futures import ThreadPoolExecutor, as_completed
from threading import Lock
from bs4 import BeautifulSoup

# 禁用SSL警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# 创建全局Session对象
session = requests.Session()

# 基础cookies（会动态更新）
base_cookies = {
    'Hm_lvt_8008bbd51b8bc504162e1a61c3741a9d': '1777528320',
    'HMACCOUNT': 'CFB148D190EBCEF4',
    '__gads': 'ID=d4995406f3570458:T=1777528349:RT=1778029655:S=ALNI_MaXEQzayjDRc6EYULr_s_7k1h8Qdg',
    '__gpi': 'UID=000013ed14d7aab3:T=1777528349:RT=1778029655:S=ALNI_MZQdr17rLr77DW-evVCK7fdoG2h-A',
    '__eoi': 'ID=25d721bb9c170379:T=1777528349:RT=1778029655:S=AA-AfjZ3mhzVdRimERvA72bkyCKl',
}

# 更新cookies到session
session.cookies.update(base_cookies)

def get_headers(referer_url=None):
    """动态生成headers，支持自定义referer"""
    headers = {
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
    }
    if referer_url:
        headers['referer'] = referer_url
    return headers

# 全局变量用于收集数据
all_books = []
lock = Lock()
batch_size = 1000  # 每1000条保存一个文件
base_category = '1008'  # 文学分类ID

def clean_book_name(book_name):
    """移除书名中括号内的内容"""
    if not book_name:
        return ''

    # 使用正则表达式匹配并移除括号内的内容
    cleaned = re.sub(r'\([^)]*\)', '', book_name)
    cleaned = re.sub(r'（[^）]*）', '', cleaned)
    cleaned = re.sub(r'\[[^\]]*\]', '', cleaned)
    cleaned = re.sub(r'【[^】]*】', '', cleaned)
    return cleaned.strip()

def fetch_page(page_num, max_retries=3):
    """获取指定页的数据，支持重试和延迟"""
    url = f'https://www.dushu.com/book/{base_category}_{page_num}.html'

    # 动态设置referer为上一页
    if page_num > 1:
        referer_url = f'https://www.dushu.com/book/{base_category}_{page_num-1}.html'
    else:
        referer_url = 'https://www.dushu.com/'

    headers = get_headers(referer_url)

    for retry in range(max_retries):
        try:
            # 添加随机延迟，避免请求过快
            if page_num > 1:
                delay = random.uniform(1, 3)
                time.sleep(delay)

            response = session.get(
                url,
                headers=headers,
                timeout=15,
                verify=False
            )

            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                books = []

                # 查找图书列表容器
                bookslist_div = soup.find('div', class_='bookslist')
                if not bookslist_div:
                    print(f"第{page_num}页未找到图书列表容器")
                    return []

                # 在容器中查找所有li元素
                book_items = bookslist_div.find_all('li')

                for item in book_items:
                    try:
                        # 查找book-info容器
                        book_info = item.find('div', class_='book-info')
                        if not book_info:
                            continue

                        # 提取书名
                        title_elem = book_info.find('h3')
                        if not title_elem:
                            continue

                        title_link = title_elem.find('a')
                        if not title_link:
                            continue

                        book_name = title_link.get('title', '') or title_link.text.strip()

                        # 提取作者（在第一个p标签中）
                        author_elem = book_info.find('p')
                        book_author = ''
                        if author_elem:
                            book_author = author_elem.text.strip()

                        if book_name:
                            # 清理书名
                            cleaned_name = clean_book_name(book_name)

                            # 格式化为《书名》作者
                            if book_author:
                                formatted = f"《{cleaned_name}》{book_author}"
                            else:
                                formatted = f"《{cleaned_name}》"
                            books.append(formatted)

                    except Exception as e:
                        print(f"处理单本书籍数据出错: {str(e)}")
                        continue

                print(f"第{page_num}页获取成功，获取{len(books)}条数据")
                return books
            else:
                print(f"第{page_num}页请求失败，状态码: {response.status_code}")
                if retry < max_retries - 1:
                    print(f"等待5秒后重试...")
                    time.sleep(5)

        except Exception as e:
            print(f"第{page_num}页请求出错: {str(e)}")
            if retry < max_retries - 1:
                print(f"等待5秒后重试...")
                time.sleep(5)

    return []

def save_to_file(books, file_num):
    """保存数据到文件"""
    if not books:
        return

    filename = f"dushu_books_{file_num}.txt"
    filepath = os.path.join(os.path.dirname(__file__), filename)

    with open(filepath, 'w', encoding='utf-8') as f:
        for book in books:
            f.write(str(book) + '\n')

    print(f"已保存{len(books)}条数据到 {filename}")

def get_total_pages():
    """获取总页数 - 动态检测直到没有数据或重复，使用session和延迟"""
    try:
        # 先获取第一页的数据作为基准
        first_page_url = f'https://www.dushu.com/book/{base_category}_1.html'
        first_page_response = session.get(first_page_url, headers=get_headers('https://www.dushu.com/'), verify=False)

        if first_page_response.status_code != 200:
            print("无法获取第一页数据")
            return 1

        first_page_soup = BeautifulSoup(first_page_response.text, 'html.parser')
        first_page_books = set()

        # 提取第一页的所有书名作为基准
        bookslist_div = first_page_soup.find('div', class_='bookslist')
        if bookslist_div:
            book_items = bookslist_div.find_all('li')
            for item in book_items:
                book_info = item.find('div', class_='book-info')
                if book_info:
                    title_elem = book_info.find('h3')
                    if title_elem:
                        title_link = title_elem.find('a')
                        if title_link:
                            book_name = title_link.get('title', '') or title_link.text.strip()
                            if book_name:
                                first_page_books.add(book_name)

        print(f"第一页有 {len(first_page_books)} 本不同的书")

        # 检查后续页面，直到没有数据或出现重复
        max_page = 1
        for page_num in range(2, 1000):  # 最多检查1000页
            url = f'https://www.dushu.com/book/{base_category}_{page_num}.html'

            # 添加延迟
            time.sleep(random.uniform(2, 4))

            try:
                # 动态设置referer
                referer_url = f'https://www.dushu.com/book/{base_category}_{page_num-1}.html'
                response = session.get(url, headers=get_headers(referer_url), verify=False, timeout=10)

                if response.status_code != 200:
                    print(f"第{page_num}页请求失败，停止检测")
                    break

                soup = BeautifulSoup(response.text, 'html.parser')
                bookslist_div = soup.find('div', class_='bookslist')

                if not bookslist_div:
                    print(f"第{page_num}页没有图书列表，停止检测")
                    break

                book_items = bookslist_div.find_all('li')
                if not book_items:
                    print(f"第{page_num}页没有图书项，停止检测")
                    break

                # 提取当前页的书名
                current_page_books = set()
                for item in book_items:
                    book_info = item.find('div', class_='book-info')
                    if book_info:
                        title_elem = book_info.find('h3')
                        if title_elem:
                            title_link = title_elem.find('a')
                            if title_link:
                                book_name = title_link.get('title', '') or title_link.text.strip()
                                if book_name:
                                    current_page_books.add(book_name)

                # 检查是否与第一页重复
                if current_page_books == first_page_books and len(current_page_books) > 0:
                    print(f"第{page_num}页与第一页完全重复，停止检测")
                    break

                # 如果完全重复或者有大部分重复，也停止
                overlap = current_page_books & first_page_books
                if len(overlap) > len(current_page_books) * 0.8:  # 重复率超过80%
                    print(f"第{page_num}页与第一页重复率{len(overlap)/len(current_page_books)*100:.1f}%，停止检测")
                    break

                max_page = page_num
                print(f"检测到第{page_num}页有 {len(current_page_books)} 本不同的书")

            except Exception as e:
                print(f"检测第{page_num}页时出错: {str(e)}，停止检测")
                break

        return max_page

    except Exception as e:
        print(f"获取总页数出错: {str(e)}")
        return 1

def main():
    print("正在获取总页数...")

    try:
        total_pages = get_total_pages()
        print(f"总共有 {total_pages} 页")

        # 使用2个线程并发获取数据（降低并发避免被封）
        all_books_list = []
        seen_books = set()  # 用于去重

        with ThreadPoolExecutor(max_workers=2) as executor:
            # 提交所有任务
            future_to_page = {
                executor.submit(fetch_page, page): page
                for page in range(1, total_pages + 1)
            }

            # 收集结果
            for future in as_completed(future_to_page):
                page = future_to_page[future]
                try:
                    books = future.result()
                    if books:
                        with lock:
                            # 去重：只添加未出现过的书籍
                            new_books = [book for book in books if book not in seen_books]
                            for book in new_books:
                                seen_books.add(book)

                            if new_books:
                                all_books_list.extend(new_books)
                                print(f"第{page}页添加了{len(new_books)}条新数据（去重后）")

                                # 检查是否达到批量保存大小
                                current_batch = len(all_books_list) // batch_size
                                if len(all_books_list) >= batch_size:
                                    # 计算当前批次需要保存的数据
                                    start_idx = current_batch * batch_size - batch_size
                                    end_idx = current_batch * batch_size
                                    batch_books = all_books_list[start_idx:end_idx]
                                    save_to_file(batch_books, current_batch)

                except Exception as e:
                    print(f"第{page}页处理出错: {str(e)}")

        # 保存剩余的数据
        if all_books_list:
            remaining_count = len(all_books_list) % batch_size
            if remaining_count > 0:
                batch_num = len(all_books_list) // batch_size + 1
                start_idx = (batch_num - 1) * batch_size
                save_to_file(all_books_list[start_idx:], batch_num)

        print(f"所有数据获取完成，共获取 {len(all_books_list)} 条数据（已去重）")

    except Exception as e:
        print(f"程序出错: {str(e)}")

if __name__ == "__main__":
    main()