import requests

res = requests.get('https://zh.zzz101.ru/?remix_userid=46292403&remix_userkey=84d7b00dc87032c9b66aba3cf75bf0c3')
print(res.text)