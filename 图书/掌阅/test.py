import requests
import re
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from threading import Lock
from bs4 import BeautifulSoup

cookies = {
    '__snaker__id': '2At35W35WutOO46R',
    'Hm_lvt_02fcf0a09e0bccad2371b6ba607a3061': '1777521620',
    'Hm_lpvt_02fcf0a09e0bccad2371b6ba607a3061': '1777521620',
    'HMACCOUNT': 'CFB148D190EBCEF4',
    'gdxidpyhxdE': '2RXUo2Ce%2Bm3q2DJuHAR6i45wORzXUURUYfJD38LuDal200k2evJgPphf5jOZjtA2TDinZVg0THkUcRMsUNu9bVxR38PQp8GlY2J6CuWz6MQciGQhiso3BQMLP8yl4YKU0X%2B0avtPIOEe9wWrc%2FixcE9Toz7Cpb8%2FXbK%2F22ayIrOW%2Be5M%3A1777522528337',
}

headers = {
    'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
    'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
    'cache-control': 'no-cache',
    'pragma': 'no-cache',
    'priority': 'u=0, i',
    'referer': 'https://se.zhangyue.com/channel/index?appId=00daa82d',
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

# 全局变量用于收集数据
all_books = []
lock = Lock()
batch_size = 1000  # 每1000条保存一个文件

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

def fetch_page(page_num):
    """获取指定页的数据"""
    params = {
        'cid': '59',
        'tid': '4',
        'pid': '59',
        'page': str(page_num),
        'appId': '00daa82d',
    }

    try:
        response = requests.get(
            'https://se.zhangyue.com/category/index',
            params=params,
            cookies=cookies,
            headers=headers,
            timeout=15
        )

        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            books = []

            # 查找所有图书项
            book_items = soup.find_all('div', class_='catebk_list')

            for item in book_items:
                try:
                    # 提取书名
                    book_name_elem = item.find('div', class_='book_name')
                    book_name = book_name_elem.text.strip() if book_name_elem else ''

                    # 提取作者
                    book_author_elem = item.find('div', class_='book_author')
                    book_author = book_author_elem.text.strip() if book_author_elem else ''

                    if book_name and book_author:
                        # 清理书名
                        cleaned_name = clean_book_name(book_name)

                        # 格式化为《书名》作者
                        formatted = f"《{cleaned_name}》{book_author}"
                        books.append(formatted)

                except Exception as e:
                    print(f"处理单本书籍数据出错: {str(e)}")
                    continue

            print(f"第{page_num}页获取成功，获取{len(books)}条数据")
            return books
        else:
            print(f"第{page_num}页请求失败，状态码: {response.status_code}")
    except Exception as e:
        print(f"第{page_num}页请求出错: {str(e)}")

    return []

def save_to_file(books, file_num):
    """保存数据到文件"""
    if not books:
        return

    filename = f"zhangyue_books_{file_num}.txt"
    filepath = os.path.join(os.path.dirname(__file__), filename)

    with open(filepath, 'w', encoding='utf-8') as f:
        for book in books:
            f.write(str(book) + '\n')

    print(f"已保存{len(books)}条数据到 {filename}")

def main():
    print("正在获取总页数...")

    # 首先获取第一页来确定总页数
    try:
        params = {
            'cid': '59',
            'tid': '4',
            'pid': '59',
            'page': '1',
            'appId': '00daa82d',
        }

        response = requests.get(
            'https://se.zhangyue.com/category/index',
            params=params,
            cookies=cookies,
            headers=headers,
        )

        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')

            # 查找分页信息
            page_list = soup.find('ul', class_='pagelist')
            if page_list and page_list.has_attr('totalpage'):
                total_pages = int(page_list['totalpage'])
                print(f"总共有 {total_pages} 页")

                # 使用4个线程并发获取数据
                all_books_list = []
                with ThreadPoolExecutor(max_workers=4) as executor:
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
                                    all_books_list.extend(books)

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

                print(f"所有数据获取完成，共获取 {len(all_books_list)} 条数据")
            else:
                print("无法获取总页数信息")
        else:
            print(f"获取初始页面失败，状态码: {response.status_code}")

    except Exception as e:
        print(f"程序出错: {str(e)}")

if __name__ == "__main__":
    main()