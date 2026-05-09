import requests
from lxml import etree
import time
from openpyxl import Workbook
import sys
import io

# 修复Windows下的编码问题
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# 配置
OUTPUT_FILE = r'E:\dangdang图书\文学-外国随笔.xlsx'
TIMEOUT = 10

cookies = {
    'ddscreen': '2',
    '__permanent_id': '20260427092254911115763613992513275',
    '__visit_id': '20260427092254912224484959834846846',
    '__out_refer': '',
    'producthistoryid': '29273879',
    'dest_area': 'country_id%3D9000%26province_id%3D111%26city_id%3D0%26district_id%3D0%26town_id%3D0',
    '__rpm': '%7Cmix_104660.850630%2C6411.1.1777253958256',
    'pos_6_end': '1777254133838',
    'search_passback': 'a114a38296e6f68523bfee69000000005e63650015bfee69',
    '__trace_id': '20260427094300185171666990661980878',
    'pos_6_start': '1777254180214',
    'pos_9_end': '1777254180296',
    'ad_ids': '109518942%2C109518879%2C3554393%2C3554391%2C3554389%2C3554388%7C%233%2C3%2C3%2C3%2C3%2C2',
}

headers = {
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
    'Cache-Control': 'no-cache',
    'Connection': 'keep-alive',
    'Pragma': 'no-cache',
    'Sec-Fetch-Dest': 'document',
    'Sec-Fetch-Mode': 'navigate',
    'Sec-Fetch-Site': 'same-site',
    'Sec-Fetch-User': '?1',
    'Upgrade-Insecure-Requests': '1',
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Safari/537.36 Edg/147.0.0.0',
    'sec-ch-ua': '"Microsoft Edge";v="147", "Not.A-Brand";v="8", "Chromium";v="147"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"Windows"',
}


def get_publisher_links():
    """
    步骤1: 获取分类页面的所有出版社链接
    """
    try:
        response = requests.get(
            'http://category.dangdang.com/cp01.05.17.00.00.00.html',
            cookies=cookies,
            headers=headers,
            timeout=TIMEOUT
        )

        if response.status_code != 200:
            print(f"获取分类页面失败，状态码: {response.status_code}")
            return []

        html = etree.HTML(response.text)

        # 使用用户提供的结构：查找 dd_name="出版社" 的 li 下的链接
        # HTML结构: <li dd_name="出版社" ...><div class="list_right"><div class="list_content fix_list">
        publisher_li = html.xpath('//li[@dd_name="出版社"]')
        print(f"找到 {len(publisher_li)} 个出版社li元素")

        if publisher_li:
            # 在出版社li内查找所有链接
            links = publisher_li[0].xpath('.//a[@href and @title]')
        else:
            # 备用方案：查找包含出版社关键词的链接
            links = html.xpath('//a[contains(@href, "cp01.05.12.00.00.00-as") and @title]')

        result = []
        for link in links:
            href = link.get('href')
            title = link.get('title', '')
            if href and href.startswith('/'):
                result.append({
                    'href': href,
                    'title': title
                })

        print(f"成功获取 {len(result)} 个出版社链接")
        return result

    except Exception as e:
        print(f"获取出版社链接时发生错误: {e}")
        return []


def get_page_count(href):
    """
    步骤2: 请求出版社链接，获取页数
    """
    try:
        url = f'https://category.dangdang.com{href}'

        # 更新Referer为分类页面
        headers_with_referer = headers.copy()
        headers_with_referer['Referer'] = 'https://category.dangdang.com/cp01.05.12.00.00.00.html'

        response = requests.get(
            url,
            cookies=cookies,
            headers=headers_with_referer,
            timeout=TIMEOUT
        )

        if response.status_code != 200:
            print(f"请求 {href} 失败，状态码: {response.status_code}")
            return 1

        html = etree.HTML(response.text)

        # 解析页数: <span>/100</span> 提取100
        # 策略1: 直接查找包含 /数字 格式的span
        page_spans = html.xpath('//div[@class="data"]//span[contains(text(), "/")]')

        for span in page_spans:
            text = span.text
            if text and '/' in text:
                # 提取 / 后面的数字
                parts = text.split('/')
                if len(parts) == 2:
                    try:
                        page_count = int(parts[1].strip())
                        return page_count
                    except ValueError:
                        pass

        # 策略2: 如果没找到，查找所有span中的分页信息
        all_spans = html.xpath('//div[@class="data"]//span/text()')
        for text in all_spans:
            if text and '/' in text:
                parts = text.split('/')
                if len(parts) == 2:
                    try:
                        page_count = int(parts[1].strip())
                        return page_count
                    except ValueError:
                        pass

        print(f"警告: 未找到 {href} 的页数信息，默认为1")
        return 1

    except Exception as e:
        print(f"获取页数时发生错误 ({href}): {e}")
        return 1


def save_to_excel(data):
    """
    步骤3: 保存到Excel文件
    data: [{'href': 'xxx', 'title': 'xxx', 'page_count': 123}, ...]
    """
    try:
        # 检查文件是否被占用
        import os
        if os.path.exists(OUTPUT_FILE):
            # 如果文件存在，尝试重命名为备份
            backup_file = OUTPUT_FILE.replace('.xlsx', '_backup.xlsx')
            if os.path.exists(backup_file):
                os.remove(backup_file)
            os.rename(OUTPUT_FILE, backup_file)
            print(f"已将原文件备份为: {backup_file}")

        # 创建新工作簿
        wb = Workbook()
        ws = wb.active

        # 创建表头
        ws.append(['出版社', '链接', '页数'])

        # 写入数据
        for item in data:
            ws.append([item['title'], item['href'], item['page_count']])

        # 保存文件
        wb.save(OUTPUT_FILE)
        print(f"成功保存 {len(data)} 条记录到 {OUTPUT_FILE}")

    except PermissionError:
        print(f"错误: 无法写入文件 {OUTPUT_FILE}")
        print("请关闭Excel文件后重试，或者尝试保存到新文件")

        # 备用方案：保存到新文件
        alt_file = OUTPUT_FILE.replace('.xlsx', '_新.xlsx')
        try:
            wb = Workbook()
            ws = wb.active
            ws.append(['出版社', '链接', '页数'])
            for item in data:
                ws.append([item['title'], item['href'], item['page_count']])
            wb.save(alt_file)
            print(f"已保存到备用文件: {alt_file}")
        except Exception as e2:
            print(f"备用保存也失败: {e2}")

    except Exception as e:
        print(f"保存Excel文件时发生错误: {e}")


def main():
    print("=" * 50)
    print("当当网出版社链接和页数提取工具")
    print("=" * 50)

    # 步骤1: 获取所有出版社链接
    print("\n[步骤1] 获取分类页面的出版社链接...")
    publisher_links = get_publisher_links()

    if not publisher_links:
        print("未获取到任何出版社链接，程序退出")
        return

    # 步骤2: 遍历每个链接，获取页数
    print(f"\n[步骤2] 开始获取页数信息...")
    results = []

    for index, item in enumerate(publisher_links, 1):
        href = item['href']
        title = item['title']

        print(f"[{index}/{len(publisher_links)}] 处理: {title} ({href})")
        page_count = get_page_count(href)

        results.append({
            'href': href,
            'title': title,
            'page_count': page_count
        })

        print(f"  -> 页数: {page_count}")

        # 礼貌性延时
        time.sleep(0.5)

    # 步骤3: 保存到Excel
    print(f"\n[步骤3] 保存到Excel文件...")
    save_to_excel(results)

    print("\n" + "=" * 50)
    print("处理完成！")
    print(f"总计处理 {len(results)} 个出版社")
    print("=" * 50)


if __name__ == '__main__':
    main()
