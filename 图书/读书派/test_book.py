import requests
from bs4 import BeautifulSoup
import csv
import os
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from threading import Lock

cookies = {
    'zh_choose': 'n',
    '__51vcke__KZgABNNrbQtwhgCr': '25f0add8-d368-5452-bf87-03ef3b420dbc',
    '__51vuft__KZgABNNrbQtwhgCr': '1777252455004',
    '__51uvsct__KZgABNNrbQtwhgCr': '3',
    '__vtins__KZgABNNrbQtwhgCr': '%7B%22sid%22%3A%20%2295c23415-e880-58ee-92b9-23decf659c03%22%2C%20%22vd%22%3A%2012%2C%20%22stt%22%3A%201263619%2C%20%22dr%22%3A%20368059%2C%20%22expires%22%3A%201777517628558%2C%20%22ct%22%3A%201777515828558%7D',
}

headers = {
    'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
    'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
    'cache-control': 'no-cache',
    'pragma': 'no-cache',
    'priority': 'u=0, i',
    'referer': 'https://www.dushupai.com/book-tag-%E6%96%87%E5%AD%A6-2.html',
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

# 线程安全的计数器和锁
progress_lock = Lock()
success_count = 0
total_processed = 0

def clean_book_title(title):
    """去除书名中的括号及括号内的内容"""
    # 去除中文括号及内容（如：书名（果麦经典））
    title = re.sub(r'（[^）]*）', '', title)
    # 去除英文括号及内容（如：书名(注释)）
    title = re.sub(r'\([^\)]*\)', '', title)
    # 去除方括号及内容（如：书名[注释]）
    title = re.sub(r'\[[^\]]*\]', '', title)
    return title.strip()

def extract_book_info(url):
    """从URL中提取书名和作者"""
    try:
        response = requests.get(url, cookies=cookies, headers=headers, timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')

        # 提取书名
        post_info = soup.find('div', class_='post-info')
        if post_info:
            items = post_info.find_all('li')
            book_name = None
            author = None

            for item in items:
                text = item.get_text(strip=True)
                if text.startswith('书名：'):
                    book_name = text.replace('书名：', '')
                    # 清洗书名，去除括号内容
                    book_name = clean_book_title(book_name)
                elif text.startswith('作者：'):
                    author = text.replace('作者：', '')

            if book_name and author:
                return f'《{book_name}》{author}'
        return None
    except Exception as e:
        print(f'处理 {url} 时出错: {e}')
        return None

def process_single_url(url_tuple):
    """处理单个URL"""
    _, url = url_tuple
    result = extract_book_info(url)

    # 更新进度
    global success_count, total_processed
    with progress_lock:
        total_processed += 1
        if result:
            success_count += 1
            print(f'进度: {total_processed}/{len(links)} | 提取成功: {result}')
        else:
            print(f'进度: {total_processed}/{len(links)} | 提取失败: {url}')

    return result

def main():
    global links
    # 读取CSV文件
    links = []
    with open('book_links.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        # 打印第一行的键来调试
        first_row = next(reader, None)
        if first_row:
            print(f"CSV文件的列名: {list(first_row.keys())}")
            # 获取第一个键作为URL列名
            url_key = list(first_row.keys())[0]
            if first_row[url_key]:
                links.append(first_row[url_key])

        # 继续读取剩余行
        for row in reader:
            links.append(row[url_key])

    print(f'共读取到 {len(links)} 个链接')

    # 创建输出目录
    output_dir = 'book_info_output'
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # 批量处理，每1000条保存一个文件
    batch_size = 1000
    results = []
    file_count = 1

    # 使用4个线程并发处理
    with ThreadPoolExecutor(max_workers=4) as executor:
        # 提交所有任务
        futures = {executor.submit(process_single_url, url_tuple): url_tuple[1] for url_tuple in enumerate(links, 1)}

        # 收集结果
        for future in as_completed(futures):
            result = future.result()
            if result:
                results.append(result)

            # 每收集1000条结果就保存
            if len(results) >= batch_size:
                output_file = os.path.join(output_dir, f'book_info_batch_{file_count}.txt')
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write('\n'.join(results))
                print(f'已保存批次 {file_count}，共 {len(results)} 条信息到 {output_file}')

                results = []
                file_count += 1

    # 保存剩余的结果
    if results:
        output_file = os.path.join(output_dir, f'book_info_batch_{file_count}.txt')
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(results))
        print(f'已保存最后批次 {file_count}，共 {len(results)} 条信息到 {output_file}')

    print(f'所有处理完成！总共处理 {total_processed} 个链接，成功提取 {success_count} 条信息，保存 {file_count} 个文件')

if __name__ == '__main__':
    main()