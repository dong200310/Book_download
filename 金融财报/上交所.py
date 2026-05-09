import requests

cookies = {
    'ba17301551dcbaf9_gdp_session_id': '11f89aab-d7a3-42ee-8958-3ad1e9397dd7',
    'gdp_user_id': 'gioenc-c870b665%2C1003%2C548a%2C80e6%2C2d6b5b1ba8ac',
    'ba17301551dcbaf9_gdp_session_id_sent': '11f89aab-d7a3-42ee-8958-3ad1e9397dd7',
    'JSESSIONID': '9BCCC8B399DD2E7B568EACAD5B513ABB',
    'acw_sc__v2': '69f1cc8c6818e8bfeaaa09831e5b21253ea5d50e',
    'ba17301551dcbaf9_gdp_sequence_ids': '{%22globalKey%22:21%2C%22VISIT%22:2%2C%22PAGE%22:7%2C%22VIEW_CLICK%22:11%2C%22VIEW_CHANGE%22:2%2C%22CUSTOM%22:3}',
}

headers = {
    'Accept': '*/*',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
    'Cache-Control': 'no-cache',
    'Connection': 'keep-alive',
    'Pragma': 'no-cache',
    'Referer': 'https://www.sse.com.cn/',
    'Sec-Fetch-Dest': 'script',
    'Sec-Fetch-Mode': 'no-cors',
    'Sec-Fetch-Site': 'same-site',
    'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Mobile/15E148 Safari/604.1 Edg/147.0.0.0',
    'sec-ch-ua': '"Microsoft Edge";v="147", "Not.A/Brand";v="8", "Chromium";v="147"',
    'sec-ch-ua-mobile': '?1',
    'sec-ch-ua-platform': '"iOS"',
    # 'Cookie': 'ba17301551dcbaf9_gdp_session_id=11f89aab-d7a3-42ee-8958-3ad1e9397dd7; gdp_user_id=gioenc-c870b665%2C1003%2C548a%2C80e6%2C2d6b5b1ba8ac; ba17301551dcbaf9_gdp_session_id_sent=11f89aab-d7a3-42ee-8958-3ad1e9397dd7; JSESSIONID=9BCCC8B399DD2E7B568EACAD5B513ABB; acw_sc__v2=69f1cc8c6818e8bfeaaa09831e5b21253ea5d50e; ba17301551dcbaf9_gdp_sequence_ids={%22globalKey%22:21%2C%22VISIT%22:2%2C%22PAGE%22:7%2C%22VIEW_CLICK%22:11%2C%22VIEW_CHANGE%22:2%2C%22CUSTOM%22:3}',
}

params = {
    'jsonCallBack': 'jsonpCallback39825161',
    'searchword': '',
    'page': '0',
    'limit': '10',
    'spaceId': '3',
    'orderByDirection': 'DESC',
    'orderByKey': 'score',
    'searchMode': 'fuzzy',
    'keyword': '年报',
    'siteName': 'sse',
    'keywordPosition': 'title,paper_content',
    'publishTimeStart': '',
    'publishTimeEnd': '',
    'channelId': '10001',
    'trackId': '80175292944135366557637924630522',
    '_': '1777454243186',
}

response = requests.get('https://query.sse.com.cn/search/getESSearchDoc.do', params=params, cookies=cookies, headers=headers)
print(response.text)