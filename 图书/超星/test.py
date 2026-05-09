import requests
import re
import os
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from threading import Lock

cookies = {
    'ssfid': '1745',
    'dname': 'Pz8%2FPw%3D%3D',
    'current_page_id': '239443',
    'website_id': '143287',
    'website_fid': '187742',
    'website_fid_login': '0',
    'mh_sign': '7a55d013f9c54865278d36b37a70140607af03878af7750eeab8b12eb132bc67',
    'goc': 'o',
    'JSESSIONID': '2A270715CCFF102B1626878A4A108150.dsk44_web',
    'msign': '171580290912435',
    'username': '220%2e177%2e180%2e120',
    'account': '',
    'readnum': '',
    'loginType': 'certify',
    'deptid': '1745',
    'sfid': '1745',
    'enc': '64a74c0b6a52f494b127675a5f94ff1f',
    'DSSTASH_LOG': 'C%5f34%2dUN%5f1745%2dUS%5f%2d1%2dT%5f1777525882870',
}

headers = {
    'accept': 'application/json, text/javascript, */*; q=0.01',
    'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
    'cache-control': 'no-cache',
    'content-type': 'application/x-www-form-urlencoded; charset=UTF-8',
    'origin': 'https://www.sslibrary.com',
    'pragma': 'no-cache',
    'priority': 'u=1, i',
    'referer': 'https://www.sslibrary.com/',
    'sec-ch-ua': '"Microsoft Edge";v="147", "Not.A/Brand";v="8", "Chromium";v="147"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"Windows"',
    'sec-fetch-dest': 'empty',
    'sec-fetch-mode': 'cors',
    'sec-fetch-site': 'same-origin',
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Safari/537.36 Edg/147.0.0.0',
    'x-requested-with': 'XMLHttpRequest',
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

def clean_author(author):
    """清理作者信息：移除'著'和译者信息"""
    if not author:
        return ''

    # 移除"著"字
    cleaned = author.replace('著', '')

    # 移除译者信息，格式通常是"；某某译"
    # 匹配"；xxx译"或";xxx译"或" 译"等模式
    cleaned = re.sub(r'[;；]\s*[一-龥a-zA-Z\s]*译', '', cleaned)
    cleaned = re.sub(r'\s*译$', '', cleaned)

    return cleaned.strip()

def fetch_page(page_num):
    """获取指定页的数据"""
    data = {
        'sw': '',
        'websiteId': '383503',
        'allsw': '',
        'searchtype': '',
        'classifyId': '09',
        'isort': '',
        'field': '',
        'jsonp': '',
        'showcata': '',
        'expertsw': '',
        'bCon': '',
        'page': str(page_num),
        'pagesize': '50',
        'sign': '',
        'enc': '',
        'searchNewLib': '0',
        'fromType': 'portal',
        'subject': '',
    }

    try:
        response = requests.post(
            'https://www.sslibrary.com/book/search/do',
            cookies=cookies,
            headers=headers,
            data=data,
            timeout=15
        )

        if response.status_code == 200:
            try:
                # 解析JSON数据
                try:
                    json_data = json.loads(response.text)
                except:
                    # 如果解析失败，可能返回的已经是JSON对象
                    json_data = response.text

                # 检查是否需要进一步解析
                if isinstance(json_data, str):
                    json_data = json.loads(json_data)

                if not isinstance(json_data, dict):
                    print(f"第{page_num}页数据格式错误，不是字典类型")
                    return []

                if json_data.get('success') and 'data' in json_data:
                    data_field = json_data['data']
                    if not isinstance(data_field, dict):
                        print(f"第{page_num}页data字段不是字典类型: {type(data_field)}")
                        return []

                    records = data_field.get('result', [])
                    if not isinstance(records, list):
                        print(f"第{page_num}页result字段不是列表类型: {type(records)}")
                        return []

                    books = []

                    for record in records:
                        try:
                            # 提取书名和作者
                            book_name = record.get('bookName', '')
                            author = record.get('author', '')

                            if book_name and author:
                                # 清理书名
                                cleaned_name = clean_book_name(book_name)

                                # 清理作者
                                cleaned_author = clean_author(author)

                                # 格式化为《书名》作者
                                formatted = f"《{cleaned_name}》{cleaned_author}"
                                books.append(formatted)

                        except Exception as e:
                            print(f"处理单本书籍数据出错: {str(e)}")
                            continue

                    print(f"第{page_num}页获取成功，获取{len(books)}条数据")
                    return books
                else:
                    print(f"第{page_num}页数据格式错误")
            except json.JSONDecodeError:
                print(f"第{page_num}页JSON解析失败")
        else:
            print(f"第{page_num}页请求失败，状态码: {response.status_code}")
    except Exception as e:
        print(f"第{page_num}页请求出错: {str(e)}")

    return []

def save_to_file(books, file_num):
    """保存数据到文件"""
    if not books:
        return

    filename = f"chaoxing_books_{file_num}.txt"
    filepath = os.path.join(os.path.dirname(__file__), filename)

    with open(filepath, 'w', encoding='utf-8') as f:
        for book in books:
            f.write(str(book) + '\n')

    print(f"已保存{len(books)}条数据到 {filename}")

def main():
    print("正在获取总页数...")

    # 首先获取第一页来确定总页数
    try:
        data = {
            'sw': '',
            'websiteId': '383503',
            'allsw': '',
            'searchtype': '',
            'classifyId': '09',
            'isort': '',
            'field': '',
            'jsonp': '',
            'showcata': '',
            'expertsw': '',
            'bCon': '',
            'page': '1',
            'pagesize': '10',
            'sign': '',
            'enc': '',
            'searchNewLib': '0',
            'fromType': 'portal',
            'subject': '',
        }

        response = requests.post(
            'https://www.sslibrary.com/book/search/do',
            cookies=cookies,
            headers=headers,
            data=data,
        )

        if response.status_code == 200:
            try:
                # 解析JSON数据
                try:
                    json_data = json.loads(response.text)
                except:
                    # 如果解析失败，可能返回的已经是JSON对象
                    json_data = response.text

                # 检查是否需要进一步解析
                if isinstance(json_data, str):
                    json_data = json.loads(json_data)

                if not isinstance(json_data, dict):
                    print("数据格式错误，不是字典类型")
                    return

                if json_data.get('success') and 'data' in json_data:
                    data_field = json_data['data']
                    if not isinstance(data_field, dict):
                        print("data字段格式错误")
                        return

                    total = int(data_field.get('total', 0))
                    pagesize = int(data_field.get('pagesize', 10))
                    maxpage = int(data_field.get('maxpage', 0))

                    print(f"总共有 {maxpage} 页，共 {total} 条数据，每页 {pagesize} 条")

                    # 使用4个线程并发获取数据
                    all_books_list = []
                    with ThreadPoolExecutor(max_workers=4) as executor:
                        # 提交所有任务
                        future_to_page = {
                            executor.submit(fetch_page, page): page
                            for page in range(1, maxpage + 1)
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
            except json.JSONDecodeError:
                print("JSON解析失败")
        else:
            print(f"获取初始页面失败，状态码: {response.status_code}")

    except Exception as e:
        print(f"程序出错: {str(e)}")

if __name__ == "__main__":
    main()