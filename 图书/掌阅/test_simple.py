import requests
from bs4 import BeautifulSoup

cookies = {
    '__snaker__id': '2At35W35WutOO46R',
    'Hm_lvt_02fcf0a09e0bccad2371b6ba607a3061': '1777521620',
    'Hm_lpvt_02fcf0a09e0bccad2371b6ba607a3061': '1777521620',
}

headers = {
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Safari/537.36 Edg/147.0.0.0',
}

params = {
    'cid': '59',
    'tid': '4',
    'pid': '59',
    'page': '1',
    'appId': '00daa82d',
}

print("正在获取第一页...")
response = requests.get('https://se.zhangyue.com/category/index', params=params, cookies=cookies, headers=headers)
print(f"状态码: {response.status_code}")

if response.status_code == 200:
    soup = BeautifulSoup(response.text, 'html.parser')

    # 查找所有图书项
    book_items = soup.find_all('div', class_='catebk_list')
    print(f"找到 {len(book_items)} 本图书")

    # 显示前5本
    for i, item in enumerate(book_items[:5]):
        book_name_elem = item.find('div', class_='book_name')
        book_author_elem = item.find('div', class_='book_author')

        book_name = book_name_elem.text.strip() if book_name_elem else '无书名'
        book_author = book_author_elem.text.strip() if book_author_elem else '无作者'

        print(f"{i+1}. {book_name} - {book_author}")

    # 查找分页信息
    page_list = soup.find('ul', class_='pagelist')
    if page_list:
        print(f"\n分页信息: {page_list.get('totalpage', '未找到')}")