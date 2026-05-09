import requests
from lxml import etree
import time
import openpyxl  # 新增导入

# 配置部分
OUTPUT_FILE = '页数s.xlsx'  # 修改后缀为 xlsx
TIMEOUT = 10

headers = {
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
    'Accept-Language': 'zh-CN,zh;q=0.9',
    'Cache-Control': 'max-age=0',
    'Connection': 'keep-alive',
    'Sec-Fetch-Dest': 'document',
    'Sec-Fetch-Mode': 'navigate',
    'Sec-Fetch-Site': 'none',
    'Sec-Fetch-User': '?1',
    'Upgrade-Insecure-Requests': '1',
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36 QQBrowser/21.0.8365.400',
    'sec-ch-ua': '"Chromium";v="123", "Not:A-Brand";v="8"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"Windows"',
}

def get_page_count(url):
    """
    获取单个URL的页数信息
    返回: 页数字符串，如果失败或未找到则返回 "100"
    """
    try:
        response = requests.get(url, headers=headers, timeout=TIMEOUT)
        # 检查响应状态码
        if response.status_code != 200:
            print(f"警告: URL {url} 返回状态码 {response.status_code}")
            return "100"
            
        if not response.text:
            print(f"警告: URL {url} 响应内容为空")
            return "100"

        html = etree.HTML(response.text)
        
        # 尝试多种 XPath 策略以增强鲁棒性
        pages = html.xpath('/html/body/div[2]/div/div[1]/div[7]/div[2]/div/div[2]/span[2]/text()')
        
        if not pages:
            return "100"
        
        for p in pages:
            clean_p = p.strip()
            if clean_p and any(c.isdigit() for c in clean_p):
                return clean_p[1:]
                
        return "100"

    except Exception as e:
        print(f"错误: 处理 URL {url} 时发生异常: {str(e)}")
        return "100"

def main():
    url_line = 'https://category.dangdang.com/cp01.05.12.00.00.00.html'

    response = requests.get(url=url_line, headers=headers, timeout=TIMEOUT)
    html_line = etree.HTML(response.text)

    # 获取出版社链接片段
    # 注意：原代码中 press 获取的是 href 属性列表，这里需要确保能正确迭代
    press_links = html_line.xpath('/html/body/div[2]/div/div[1]/div[5]/div[2]/ul/li[1]/div[2]/div[1]/div/span/a/@href')

    # 初始化 Excel 工作簿
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "页数数据"
    
    # 添加表头
    ws.append(["链接", "页数"])

    results = []
    
    # enumerate 用于获取索引，原代码中 for index, i in press 是错误的写法，因为 press 是列表不是枚举对象
    for index, link_suffix in enumerate(press_links):
        # 拼接完整链接
        url = 'https://category.dangdang.com' + link_suffix

        url_line = link_suffix[1:]
        
        print(f"{index + 1} 正在处理: {url}")
        page_info = get_page_count(url)
        
        # 将数据添加到 Excel 工作表
        ws.append([url_line, page_info])
        
        # 打印当前结果以便实时查看
        print(f"结果: {page_info}")
        
        # 礼貌性延时
        time.sleep(0.5)

    # 保存 Excel 文件
    try:
        wb.save(OUTPUT_FILE)
        print(f"\n成功！结果已保存至 {OUTPUT_FILE}")
    except Exception as e:
        print(f"写入文件失败: {e}")

if __name__ == '__main__':
    main()