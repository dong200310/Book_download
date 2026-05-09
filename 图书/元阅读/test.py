import requests
import re
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from threading import Lock

cookies = {
    'sajssdk_2015_cross_new_user': '1',
    'sensorsdata2015jssdkcross': '%7B%22distinct_id%22%3A%2219ddc50179314e2-015abdc525034d1-4c657b58-3686400-19ddc5017948a4%22%2C%22first_id%22%3A%22%22%2C%22props%22%3A%7B%22%24latest_traffic_source_type%22%3A%22%E7%9B%B4%E6%8E%A5%E6%B5%81%E9%87%8F%22%2C%22%24latest_search_keyword%22%3A%22%E6%9C%AA%E5%8F%96%E5%88%B0%E5%80%BC_%E7%9B%B4%E6%8E%A5%E6%89%93%E5%BC%80%22%2C%22%24latest_referrer%22%3A%22%22%7D%2C%22identities%22%3A%22eyIkaWRlbnRpdHlfY29va2llX2lkIjoiMTlkZGM1MDE3OTMxNGUyLTAxNWFiZGM1MjUwMzRkMS00YzY1N2I1OC0zNjg2NDAwLTE5ZGRjNTAxNzk0OGE0In0%3D%22%2C%22history_login_id%22%3A%7B%22name%22%3A%22%22%2C%22value%22%3A%22%22%7D%2C%22%24device_id%22%3A%2219ddc50179314e2-015abdc525034d1-4c657b58-3686400-19ddc5017948a4%22%7D',
}

headers = {
    'accept': '*/*',
    'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
    'access-control-allow-headers': 'accept,x-requested-with,Content-Type,TenantId,AppId,Token,Platform',
    'appid': '0bidg52r',
    'cache-control': 'no-cache',
    'client': '',
    'content-type': 'application/json;charset=UTF-8',
    'origin': 'https://h5.metareader.cn',
    'platform': '30',
    'pragma': 'no-cache',
    'priority': 'u=1, i',
    'referer': 'https://h5.metareader.cn/h5/pages/sub/categoriesList?catId=105661336557453344&appId=0bidg52r&tenantId=101001',
    'sec-ch-ua': '"Microsoft Edge";v="147", "Not.A/Brand";v="8", "Chromium";v="147"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"Windows"',
    'sec-fetch-dest': 'empty',
    'sec-fetch-mode': 'cors',
    'sec-fetch-site': 'same-origin',
    'tenantid': '101001',
    'token': 'eyJ0eXAiOiJKc29uV2ViVG9rZW4iLCJhbGciOiJIUzI1NiJ9.eyJDdXJyZW50Q29tcGFueUlkIjoiIiwiQ3VycmVudERlcHRJZCI6IiIsIlV1aWQiOiI0NmU4NGRiM2JlNTI5NmRiM2I4YjRkYWJiYjcxYzgyYSIsIlVzZXJJZCI6IjQ4NTI2NjAyMDk1NDAwODU3NyIsIkN1cnJlbnRUb3BDb21wYW55SWQiOiIiLCJFbXBsb3llZUlkIjoiIiwiaWF0IjoxNzc3NTE3NzI5LCJuYmYiOjE3Nzc1MTc3MjksImV4cCI6MTc3NzUzNTcyOX0.uvWPeKzvddNNH6jmMC8HLmD-YK8g2C7jaXrcwWI8oUw',
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Safari/537.36 Edg/147.0.0.0',
}

# 全局变量用于收集数据
all_books = []
lock = Lock()
batch_size = 1000  # 每1000条保存一个文件

def clean_book_name(book_name):
    """移除书名中括号内的内容"""
    # 使用正则表达式匹配并移除括号内的内容
    cleaned = re.sub(r'\([^)]*\)', '', book_name)
    cleaned = re.sub(r'（[^）]*）', '', cleaned)
    cleaned = re.sub(r'\[[^\]]*\]', '', cleaned)
    cleaned = re.sub(r'【[^】]*】', '', cleaned)
    return cleaned.strip()

def fetch_page(page_num):
    """获取指定页的数据"""
    json_data = {
        'size': 10,
        'current': page_num,
        'model': '105661336557453344',
        'searchCount': True,
    }

    try:
        response = requests.post(
            'https://h5.metareader.cn/api/front/book/category/books',
            cookies=cookies,
            headers=headers,
            json=json_data,
            timeout=10
        )

        if response.status_code == 200:
            data = response.json()
            if data.get('code') == 0 and 'data' in data:
                records = data['data'].get('records', [])
                books = []
                for record in records:
                    try:
                        # 获取书名和作者，确保转换为字符串
                        book_name = record.get('bookName', '')
                        book_authors = record.get('bookAuthors', '')

                        # 处理可能的None值
                        if book_name is None:
                            book_name = ''
                        if book_authors is None:
                            book_authors = ''

                        # 转换为字符串
                        book_name = str(book_name)
                        book_authors = str(book_authors)

                        # 清理书名
                        cleaned_name = clean_book_name(book_name)

                        # 格式化为《书名》作者
                        formatted = f"《{cleaned_name}》{book_authors}"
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

    filename = f"books_{file_num}.txt"
    filepath = os.path.join(os.path.dirname(__file__), filename)

    with open(filepath, 'w', encoding='utf-8') as f:
        for book in books:
            f.write(str(book) + '\n')

    print(f"已保存{len(books)}条数据到 {filename}")

def main():
    # 首先获取总页数
    print("正在获取总页数...")
    json_data = {
        'size': 10,
        'current': 1,
        'model': '105661336557453344',
        'searchCount': True,
    }

    try:
        response = requests.post(
            'https://h5.metareader.cn/api/front/book/category/books',
            cookies=cookies,
            headers=headers,
            json=json_data,
        )

        if response.status_code == 200:
            data = response.json()
            if data.get('code') == 0 and 'data' in data:
                total_pages = int(data['data'].get('pages', 0))
                total_records = int(data['data'].get('total', 0))
                print(f"总共有 {total_pages} 页，共 {total_records} 条数据")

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
                print("获取数据失败")
        else:
            print(f"请求失败，状态码: {response.status_code}")
    except Exception as e:
        print(f"程序出错: {str(e)}")

if __name__ == "__main__":
    main()