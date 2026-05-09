#!/usr/bin/env Python
# -*- coding: utf-8 -*-

"""
使用requests请求代理服务器
请求http和https网页均适用
"""

import requests

# 提取代理API接口，获取1个代理IP
api_url = "https://dps.kdlapi.com/api/getdps/?secret_id=oli87ywabozfo6rsivzu&signature=d2xagsz0ueoyuneke1n0unjirxcmbgm4&num=1&sep=1"

# 获取API接口返回的代理IP
proxy_ip = requests.get(api_url).text

# 用户名密码认证(私密代理/独享代理)
username = "d2378489135"
password = "hrxy0u6b"
proxies = {
    "http": "http://%(user)s:%(pwd)s@%(proxy)s/" % {"user": username, "pwd": password, "proxy": proxy_ip},
    "https": "http://%(user)s:%(pwd)s@%(proxy)s/" % {"user": username, "pwd": password, "proxy": proxy_ip}
}

# 白名单方式（需提前设置白名单）
# proxies = {
#     "http": "http://%(proxy)s/" % {"proxy": proxy_ip},
#     "https": "http://%(proxy)s/" % {"proxy": proxy_ip}
# }

# 要访问的目标网页
target_url = "https://gs.amazon.cn/home?ld=SECNSOAbingkwspcA05KD00014_bi_cmp-524102020_adg-1312819701049536_ad-82051480760166_kwd-82052818594550%3Aloc-39_dev-c_ext-_prd-_sig-f3f1494c053d1a7f631c20b2aa87c701&msclkid=f3f1494c053d1a7f631c20b2aa87c701"

# 使用代理IP发送请求
response = requests.get(target_url, proxies=proxies)

# 获取页面内容
if response.status_code == 200:
    print(response.text)