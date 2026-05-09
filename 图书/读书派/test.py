import requests
from bs4 import BeautifulSoup
import csv
import re
import time
import os

cookies = {
    'zh_choose': 'n',
    '__51vcke__KZgABNNrbQtwhgCr': '25f0add8-d368-5452-bf87-03ef3b420dbc',
    '__51vuft__KZgABNNrbQtwhgCr': '1777252455004',
    '__51uvsct__KZgABNNrbQtwhgCr': '3',
    '__vtins__KZgABNNrbQtwhgCr': '%7B%22sid%22%3A%20%2295c23415-e880-58ee-92b9-23decf659c03%22%2C%20%22vd%22%3A%208%2C%20%22stt%22%3A%20687090%2C%20%22dr%22%3A%2057118%2C%20%22expires%22%3A%201777517052029%2C%20%22ct%22%3A%201777515252029%7D',
}

headers = {
    'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
    'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
    'cache-control': 'no-cache',
    'pragma': 'no-cache',
    'priority': 'u=0, i',
    'referer': 'https://www.dushupai.com/book-tag-%E6%96%87%E5%AD%A6-1.html',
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

# 获取当前脚本所在目录
script_dir = os.path.dirname(os.path.abspath(__file__))
csv_file = os.path.join(script_dir, 'book_links.csv')

# 用于存储所有链接的集合（自动去重）
all_links = set()
pattern = re.compile(r'^/book-content-\d+\.html$')

print('开始获取文学类书籍链接...')
print('共381页，请稍候...\n')

# 遍历所有页面
for page_num in range(1, 382):  # 从第1页到第381页
    try:
        # 构建URL
        if page_num == 1:
            url = 'https://www.dushupai.com/book-tag-%E6%96%87%E5%AD%A6.html'
        else:
            url = f'https://www.dushupai.com/book-tag-%E6%96%87%E5%AD%A6-{page_num}.html'

        # 发送请求
        response = requests.get(url, cookies=cookies, headers=headers, timeout=10)

        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')

            # 提取当前页的链接
            page_links = []
            for a_tag in soup.find_all('a', href=pattern):
                relative_url = a_tag['href']
                full_url = 'https://www.dushupai.com' + relative_url
                page_links.append(full_url)

            # 添加到总集合
            all_links.update(page_links)

            print(f'第 {page_num}/381 页: 获取到 {len(page_links)} 个链接 (总计: {len(all_links)})')
        else:
            print(f'第 {page_num}/381 页: 请求失败，状态码 {response.status_code}')

        # 延迟避免请求过快
        time.sleep(0.5)

    except Exception as e:
        print(f'第 {page_num}/381 页: 发生错误 - {e}')
        continue

print(f'\n获取完成！共获取 {len(all_links)} 个唯一链接')

# 保存到CSV文件
with open(csv_file, 'w', newline='', encoding='utf-8-sig') as f:
    writer = csv.writer(f)
    writer.writerow(['URL'])
    for link in sorted(all_links):
        writer.writerow([link])

print(f'已保存到: {csv_file}')