import requests
from lxml import etree
import time
import os

# 配置部分
INPUT_FILE = 'ccccc.txt'
OUTPUT_FILE = '页码s.txt'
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
    获取单个URL的页码信息
    返回: 页码字符串，如果失败或未找到则返回 "/100"
    """
    try:
        response = requests.get(url, headers=headers, timeout=TIMEOUT)
        # 检查响应状态码
        if response.status_code != 200:
            print(f"警告: URL {url} 返回状态码 {response.status_code}")
            return "/100"  # 修改处：请求失败也返回/100，或者你可以选择返回 None 并在主函数处理
            
        if not response.text:
            print(f"警告: URL {url} 响应内容为空")
            return "/100"

        html = etree.HTML(response.text)
        
        # 尝试多种 XPath 策略以增强鲁棒性
        # 策略1: 使用你原有的绝对路径
        pages = html.xpath('/html/body/div[2]/div/div[1]/div[7]/div[2]/div/div[2]/span[2]/text()')
        
        # 策略2: 如果策略1没找到，尝试更通用的模糊查找
        if not pages:
            pages = html.xpath('//span[contains(text(), "页")]/text()')
            
        # 策略3: 查找分页控件中的总页数文本
        if not pages:
             pages = html.xpath('//div[@class="paging"]//text() | //span[@class="page_info"]//text()')

        # 修改处：如果没有找到页码，直接返回 "/100"
        if not pages:
            return "/100"
        
        # 清理数据：去除空白字符，只保留第一个匹配到的有效页码信息
        for p in pages:
            clean_p = p.strip()
            if clean_p and any(c.isdigit() for c in clean_p):
                return clean_p
                
        # 修改处：如果解析到了文本但没有数字，也返回 "/100"
        return "/100"

    except Exception as e:
        print(f"错误: 处理 URL {url} 时发生异常: {str(e)}")
        return "/100"

def main():
    # 1. 检查输入文件是否存在
    if not os.path.exists(INPUT_FILE):
        print(f"错误: 找不到输入文件 {INPUT_FILE}")
        return

    # 2. 读取所有链接
    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        urls = [line.strip() for line in f if line.strip()]

    print(f"共读取到 {len(urls)} 个链接，开始处理...")

    results = []
    
    # 3. 遍历处理每个链接
    for index, url in enumerate(urls):
        print(f"[{index + 1}/{len(urls)}] 正在处理: {url}")
        page_info = get_page_count(url)
        
        # 注意：现在 get_page_count 保证返回字符串，所以不需要再判断 None
        results.append(page_info)
        
        # 打印当前结果以便实时查看
        print(f"结果: {page_info}")
        
        # 礼貌性延时
        time.sleep(0.5)

    # 4. 将结果写入文件
    try:
        with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
            for res in results:
                f.write(res + '\n')
        print(f"\n成功！结果已保存至 {OUTPUT_FILE}")
    except Exception as e:
        print(f"写入文件失败: {e}")

if __name__ == '__main__':
    main()