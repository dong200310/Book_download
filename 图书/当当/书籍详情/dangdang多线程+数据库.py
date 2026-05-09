import requests
from lxml import etree
import re
import sqlite3
import time
import threading
import queue
from concurrent.futures import ThreadPoolExecutor, as_completed
import pandas as pd
import os

# --- 配置 ---
DB_NAME = 'dangdang_books.db'
MAX_WORKERS = 10  # 线程池大小，建议不要太大，以免被当当封IP
QUEUE_MAX_SIZE = 50 # 队列最大长度，防止内存溢出

# --- 数据库初始化 (仅在主线程度执行) ---
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS books (
            isbn TEXT PRIMARY KEY,
            title_link TEXT,
            author TEXT,
            publisher TEXT,
            publish_year TEXT,
            category TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close() # 初始化后立即关闭，后续由写入线程管理连接

# --- 全局队列 ---
data_queue = queue.Queue(maxsize=QUEUE_MAX_SIZE)

# --- 爬虫配置 ---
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

def fetch_detail_info(href,category):
    """
     worker线程执行的任务：请求详情页，解析数据，返回字典
    如果失败或无ISBN，返回 None
    """
    try:
        # 礼貌性延时，稍微随机一点更好，这里简单固定
        time.sleep(0.5) 
        
        response = requests.get(href, headers=headers, timeout=10)
        response.encoding = response.apparent_encoding
        html = etree.HTML(response.text)

        # --- 提取 ISBN ---
        isbn_raw = html.xpath('/html/body/div[2]/div[5]/div[1]/div[4]/div[3]/div[2]/ul/li[5]/text()')
        isbn_clean = ""
        if isbn_raw:
            isbn_str = isbn_raw[0].strip()
            match = re.search(r'\d+', isbn_str)
            if match:
                isbn_clean = match.group()
        
        if not isbn_clean:
            return None

        # --- 提取作者 ---
        author_list = html.xpath('/html/body/div[2]/div[3]/div[2]/div/div[1]/div[2]/span[1]/a[1]/text()')
        author = author_list[0].strip() if author_list else ""

        # --- 提取出版社 ---
        publisher_list = html.xpath('/html/body/div[2]/div[3]/div[2]/div/div[1]/div[2]/span[2]/a[1]/text()')
        publisher = publisher_list[0].strip() if publisher_list else ""

        # --- 提取出版年份 ---
        publish_time_raw = html.xpath('/html/body/div[2]/div[3]/div[2]/div/div[1]/div[2]/span[3]/text()')
        publish_year = ""
        if publish_time_raw:
            time_str = publish_time_raw[0].strip()
            match = re.search(r'\d{4}', time_str)
            if match:
                publish_year = match.group()
            elif '年' in time_str:
                publish_year = time_str.split('年')[0].split(':')[-1].strip()

        return {
            'isbn': isbn_clean,
            'href': href,
            'author': author,
            'publisher': publisher,
            'publish_year': publish_year,
            'category':category
        }

    except Exception as e:
        print(f"[Worker Error] 处理 {href} 失败: {e}")
        return None

def db_writer_thread():
    """
    专门的数据库写入线程，从队列中获取数据并存入SQLite
    """
    conn = sqlite3.connect(DB_NAME, timeout=20) # 增加超时时间以应对锁等待
    cursor = conn.cursor()
    
    while True:
        try:
            # 阻塞等待数据，超时1秒以便检查退出标志
            item = data_queue.get(timeout=1)
            
            if item is None: # 退出信号
                break
                
            try:
                cursor.execute('''
                    INSERT OR IGNORE INTO books (isbn, title_link, author, publisher, publish_year,category)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (item['isbn'], item['href'], item['author'], item['publisher'], item['publish_year'],item['category']))
                
                if cursor.rowcount > 0:
                    print(f"[DB] 成功存入: {item['isbn']}")
                else:
                    # 可选：打印跳过信息，太多可能会刷屏
                    # print(f"[DB] ISBN {item['isbn']} 已存在，跳过。")
                    pass
                    
                conn.commit()
            except Exception as e:
                print(f"[DB Error] 写入失败: {e}")
                conn.rollback()
            
            data_queue.task_done()
            
        except queue.Empty:
            continue
        except Exception as e:
            print(f"[DB Thread Error]: {e}")
            break
            
    conn.close()
    print("[DB Thread] 数据库写入线程已退出。")

def main():
    init_db()
    
    # 启动数据库写入线程
    writer_thread = threading.Thread(target=db_writer_thread, daemon=True)
    writer_thread.start()
    
    try:
        
        # 使用pandas读取xlsx文件的链接和页数列
        df = pd.read_excel('纪实文学.xlsx')
        # 获取xlsx表格的文件名称
        file_name = os.path.splitext(os.path.basename('纪实文学.xlsx'))[0]
        print(f"xlsx表格：{file_name}")


        for index, row in df.iterrows():
            print(f"正在处理xlsx表格的第 {index} 行数据！！！")
            url_html = row['链接']
            pageMax = row['页数']
        
            # 使用线程池并发抓取详情页
            with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
                for i in range(1, pageMax + 1):
                    url = f'https://category.dangdang.com/pg{i}-{url_html}'
                    # url = 'https://category.dangdang.com/pg2-cp01.05.16.00.00.00-lp9-hp19-sc4-ld5-hd7.html'
                    print(url)

                    
                    print(f"\n正在获取第 {i}/{pageMax} 页列表...")
                    
                    try:
                        response = requests.get(url, headers=headers, timeout=10)
                        # 1. 检查状态码
                        if response.status_code != 200:
                            print(f"警告: 第 {i} 页返回状态码 {response.status_code}，可能被风控。等待 5 秒后重试...")
                            time.sleep(5)
                            # 可以选择重试一次，或者跳过
                            response = requests.get(url, headers=headers, timeout=10)
                            if response.status_code != 200:
                                print(f"错误: 第 {i} 页重试后仍失败，状态码 {response.status_code}。跳过。")
                                continue
                        
                        response.encoding = response.apparent_encoding
                        
                        # 2. 确保响应内容不为空
                        if not response.text:
                            print(f"警告: 第 {i} 页响应内容为空。跳过。")
                            continue

                        html = etree.HTML(response.text)
                        
                        # 3. 防御性检查：虽然 etree.HTML 很少返回 None，但为了安全
                        if html is None:
                            print(f"警告: 第 {i} 页 HTML 解析失败。跳过。")
                            continue

                    except Exception as e:
                        print(f"请求列表页 {i} 失败: {e}")
                        continue

                    # 现在可以安全地调用 xpath
                    hrefs = html.xpath('/html/body/div[2]/div/div[3]/div[1]/div[1]/div[2]/div/ul/li/p[1]/a/@href')

                    # 类别
                    category = file_name
                    if not hrefs:
                        print("未找到链接，可能页面结构变化或已达末页。")
                        continue

                    print(f"第 {i} 页找到 {len(hrefs)} 个链接，提交到线程池处理...")
                    
                    # 构建完整URL
                    full_hrefs = ["https:" + h for h in hrefs]
                    
                    # 提交任务到线程池
                    future_to_href = {executor.submit(fetch_detail_info, href,category): href for href in full_hrefs}
                    
                    # 处理完成的任务
                    for future in as_completed(future_to_href):
                        result = future.result()
                        if result:
                            # 将结果放入队列，由数据库线程处理
                            # 如果队列满了，这里会阻塞，从而自然控制爬取速度不超过消费速度
                            data_queue.put(result)
                    
                    # 每页列表抓取完后，稍微停顿，避免对列表页请求过频
                    time.sleep(1)

    except KeyboardInterrupt:
        print("\n用户中断程序。")
    finally:
        # 等待队列中的所有数据处理完毕
        print("等待所有数据写入数据库...")
        data_queue.join()
        
        # 发送退出信号给数据库线程
        data_queue.put(None)
        writer_thread.join()
        print("程序结束。")

if __name__ == '__main__':
    main()