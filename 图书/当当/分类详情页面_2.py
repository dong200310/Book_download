import requests

cookies = {
    'ddscreen': '2',
    '__permanent_id': '20260427092254911115763613992513275',
    '__visit_id': '20260427092254912224484959834846846',
    '__out_refer': '',
    'producthistoryid': '29273879',
    'dest_area': 'country_id%3D9000%26province_id%3D111%26city_id%3D0%26district_id%3D0%26town_id%3D0',
    'search_passback': 'a114a38296e6f685e5bbee6900000000e87668008abbee69',
    'pos_6_start': '1777253356098',
    'pos_9_end': '1777253356228',
    'ad_ids': '109518942%2C109518879%2C3554393%7C%233%2C3%2C1',
    'pos_6_end': '1777253357266',
    '__rpm': 's_605253.4516808.0.1777253331771%7Cs_605253.4516873.10.1777253357865',
    '__trace_id': '20260427092917942537005530082693941',
}

headers = {
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
    'Cache-Control': 'no-cache',
    'Connection': 'keep-alive',
    'Pragma': 'no-cache',
    'Referer': 'https://category.dangdang.com/cp01.05.12.00.00.00-as8589934592%3A8589934715.html',
    'Sec-Fetch-Dest': 'document',
    'Sec-Fetch-Mode': 'navigate',
    'Sec-Fetch-Site': 'same-origin',
    'Sec-Fetch-User': '?1',
    'Upgrade-Insecure-Requests': '1',
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Safari/537.36 Edg/147.0.0.0',
    'sec-ch-ua': '"Microsoft Edge";v="147", "Not.A/Brand";v="8", "Chromium";v="147"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"Windows"',
    # 'Cookie': 'ddscreen=2; __permanent_id=20260427092254911115763613992513275; __visit_id=20260427092254912224484959834846846; __out_refer=; producthistoryid=29273879; dest_area=country_id%3D9000%26province_id%3D111%26city_id%3D0%26district_id%3D0%26town_id%3D0; search_passback=a114a38296e6f685e5bbee6900000000e87668008abbee69; pos_6_start=1777253356098; pos_9_end=1777253356228; ad_ids=109518942%2C109518879%2C3554393%7C%233%2C3%2C1; pos_6_end=1777253357266; __rpm=s_605253.4516808.0.1777253331771%7Cs_605253.4516873.10.1777253357865; __trace_id=20260427092917942537005530082693941',
}

response = requests.get(
    'https://category.dangdang.com/pg2-cp01.05.12.00.00.00-as8589934592%3A8589934715.html',
    cookies=cookies,
    headers=headers,
)
print(response.text)