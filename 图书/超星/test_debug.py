import requests
import json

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

print("正在测试超星API...")
response = requests.post('https://www.sslibrary.com/book/search/do', cookies=cookies, headers=headers, data=data)
print(f"状态码: {response.status_code}")

if response.status_code == 200:
    try:
        json_data = json.loads(response.text)
        print(f"JSON数据类型: {type(json_data)}")
        print(f"是否有success键: {'success' in json_data}")
        print(f"success值: {json_data.get('success')}")

        if 'data' in json_data:
            data_field = json_data['data']
            print(f"data字段类型: {type(data_field)}")

            if isinstance(data_field, dict):
                print(f"data的键: {list(data_field.keys())[:5]}")
                total = data_field.get('total', 0)
                maxpage = data_field.get('maxpage', 0)
                print(f"总数: {total}, 最大页数: {maxpage}")

                # 显示前3条数据
                if 'result' in data_field:
                    records = data_field['result']
                    print(f"结果类型: {type(records)}")
                    if isinstance(records, list) and len(records) > 0:
                        print(f"前3条数据:")
                        for i, record in enumerate(records[:3]):
                            if isinstance(record, dict):
                                book_name = record.get('bookName', '')
                                author = record.get('author', '')
                                print(f"  {i+1}. 书名: {book_name}, 作者: {author}")
                            else:
                                print(f"  {i+1}. 记录类型: {type(record)}")
    except json.JSONDecodeError as e:
        print(f"JSON解析失败: {e}")
        print(f"响应内容前500字符: {response.text[:500]}")