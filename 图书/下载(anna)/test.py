import requests

cookies = {
    '__ddg1_': 'rrZnzJT0GzNl6eUqgrDm',
    '__ddgid_': 'E4kfNRO6Sm8dKxYs',
    '__ddg2_': '14mrH8TGNsbHBzhC',
    '__ddg9_': '103.197.71.237',
    '__ddg8_': 'XR7Uk4YUyzzyVwqJ',
    '__ddg10_': '1778037790',
}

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
    # 'cookie': '__ddg1_=rrZnzJT0GzNl6eUqgrDm; __ddgid_=E4kfNRO6Sm8dKxYs; __ddg2_=14mrH8TGNsbHBzhC; __ddg9_=103.197.71.237; __ddg8_=XR7Uk4YUyzzyVwqJ; __ddg10_=1778037790',
}

params = {
    'index': '',
    'page': '1',
    'sort': '',
    'display': '',
    'q': '9787020191710',
}

response = requests.get('https://zh.annas-archive.gl/search', params=params, cookies=cookies, headers=headers)

import re

# 从HTML中提取 /md5/xxx 路径
match = re.search(r'href="(/md5/[^"]+)"', response.text)
if match:
    md5_path = match.group(1)
    full_url = 'https://zh.annas-archive.gl' + md5_path
    print(full_url)
else:
    print("未找到 /md5/ 路径")