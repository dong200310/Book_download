import requests

cookies = {
    '__ddg1_': 'rrZnzJT0GzNl6eUqgrDm',
    '__ddgid_': 'E4kfNRO6Sm8dKxYs',
    '__ddg2_': '14mrH8TGNsbHBzhC',
    '__ddg9_': '103.197.71.237',
    '__ddg10_': '1778037817',
    '__ddg8_': 'M16GygItP7FfBZqz',
}

headers = {
    'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
    'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
    'cache-control': 'no-cache',
    'pragma': 'no-cache',
    'priority': 'u=0, i',
    'referer': 'https://zh.annas-archive.gl/search?index=&page=1&sort=&display=&q=9787020191710',
    'sec-ch-ua': '"Microsoft Edge";v="147", "Not.A/Brand";v="8", "Chromium";v="147"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"Windows"',
    'sec-fetch-dest': 'document',
    'sec-fetch-mode': 'navigate',
    'sec-fetch-site': 'same-origin',
    'sec-fetch-user': '?1',
    'upgrade-insecure-requests': '1',
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Safari/537.36 Edg/147.0.0.0',
    # 'cookie': '__ddg1_=rrZnzJT0GzNl6eUqgrDm; __ddgid_=E4kfNRO6Sm8dKxYs; __ddg2_=14mrH8TGNsbHBzhC; __ddg9_=103.197.71.237; __ddg10_=1778037817; __ddg8_=M16GygItP7FfBZqz',
}

response = requests.get('https://zh.annas-archive.gl/md5/80d58ba7b60b3d38d9b7fd2c9920960d', cookies=cookies, headers=headers)

import re

# 从HTML中提取 /slow_download/xxx 路径
match = re.search(r'href="(/slow_download/[^"]+)"', response.text)
if match:
    slow_download_path = match.group(1)
    full_url = 'https://zh.annas-archive.gl' + slow_download_path
    print(full_url)
else:
    print("未找到 /slow_download/ 路径")