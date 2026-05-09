import requests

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
    # 'cookie': 'ssfid=1745; dname=Pz8%2FPw%3D%3D; current_page_id=239443; website_id=143287; website_fid=187742; website_fid_login=0; mh_sign=7a55d013f9c54865278d36b37a70140607af03878af7750eeab8b12eb132bc67; goc=o; JSESSIONID=2A270715CCFF102B1626878A4A108150.dsk44_web; msign=171580290912435; username=220%2e177%2e180%2e120; account=; readnum=; loginType=certify; deptid=1745; sfid=1745; enc=64a74c0b6a52f494b127675a5f94ff1f; DSSTASH_LOG=C%5f34%2dUN%5f1745%2dUS%5f%2d1%2dT%5f1777525882870',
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
    'page': '22',
    'pagesize': '50',
    'sign': '',
    'enc': '',
    'searchNewLib': '0',
    'fromType': 'portal',
    'subject': '',
    'startyear':1981,
    'endyear':1980
}

response = requests.post('https://www.sslibrary.com/book/search/do', cookies=cookies, headers=headers, data=data)
print(response.text)