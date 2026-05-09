import requests
import time
import re
from urllib.parse import unquote

cookies = {
    '__ddg1_': 'rrZnzJT0GzNl6eUqgrDm',
    '__ddgid_': 'E4kfNRO6Sm8dKxYs',
    '__ddg2_': '14mrH8TGNsbHBzhC',
    '__ddgmark_': 'DApbvZo8gXDSbOxZ',
    '__ddg5_': 'KTAoRpMC86okINpZ',
    '__ddg9_': '103.197.71.237',
    '__ddg8_': 'nhSk7YiKUYEbPg9Z',
    '__ddg10_': '1778058048',
}

headers = {
    'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
    'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
    'cache-control': 'no-cache',
    'pragma': 'no-cache',
    'priority': 'u=0, i',
    'referer': 'https://zh.annas-archive.gl/slow_download/ab41041833a0efcb4ad1a3c0b23f78dc/0/0',
    'sec-ch-ua': '"Microsoft Edge";v="147", "Not.A/Brand";v="8", "Chromium";v="147"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"Windows"',
    'sec-fetch-dest': 'document',
    'sec-fetch-mode': 'navigate',
    'sec-fetch-site': 'same-origin',
    'upgrade-insecure-requests': '1',
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Safari/537.36 Edg/147.0.0.0',
    # 'cookie': '__ddg1_=rrZnzJT0GzNl6eUqgrDm; __ddgid_=E4kfNRO6Sm8dKxYs; __ddg2_=14mrH8TGNsbHBzhC; __ddgmark_=DApbvZo8gXDSbOxZ; __ddg5_=KTAoRpMC86okINpZ; __ddg9_=103.197.71.237; __ddg8_=nhSk7YiKUYEbPg9Z; __ddg10_=1778058048',
}

# 添加重试机制处理502错误
max_retries = 5
response = None

for attempt in range(max_retries):
    try:
        response = requests.get(
            'https://zh.annas-archive.gl/slow_download/ab41041833a0efcb4ad1a3c0b23f78dc/0/0',
            cookies=cookies,
            headers=headers,
        )

        # 检查服务器错误
        if response.status_code >= 500 or '502 Bad Gateway' in response.text or 'Bad Gateway' in response.text:
            print(f"服务器错误 ({response.status_code}), 第{attempt+1}次重试...")
            time.sleep(5 * (attempt + 1))  # 递增延迟: 5秒, 10秒, 15秒...
            continue

        # 成功获取响应
        break

    except Exception as e:
        print(f"请求异常: {e}, 第{attempt+1}次重试...")
        time.sleep(5 * (attempt + 1))
        continue

# 检查是否成功获取响应
if response is None or '502 Bad Gateway' in response.text or 'Bad Gateway' in response.text:
    print("无法连接到服务器，请稍后再试")
    exit(1)

# 检查是否有倒计时
countdown_match = re.search(r'<span\s+class="js-partner-countdown">(\d+)</span>\s+秒后下载', response.text)
if countdown_match:
    countdown = int(countdown_match.group(1))
    print(f"需要等待 {countdown} 秒后才能下载")

    # 等待完整的倒计时时间 + 2秒缓冲
    wait_time = countdown + 2
    print(f"等待 {wait_time} 秒...")
    time.sleep(wait_time)

    # 重新请求页面获取下载链接（使用相同的URL）
    print("重新获取下载链接...")
    response = requests.get(
        'https://zh.annas-archive.gl/slow_download/ab41041833a0efcb4ad1a3c0b23f78dc/0/0',
        cookies=cookies,
        headers=headers,
    )

# 从HTML中提取实际的下载链接，使用更准确的正则表达式
# 匹配模式：<a ... href="https://..." ... >📚立即下载</a >
# 注意：闭合标签可能包含空格，如 </a >
download_match = re.search(r'<a\s+[^>]*?href="(https://[^"]+)"[^>]*>📚立即下载</a\s*>', response.text)
if download_match:
    download_url = download_match.group(1)
    print(f"下载链接: {download_url}")

    # 修改headers以支持下载
    download_headers = headers.copy()
    download_headers['accept'] = 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7'

    # 再次请求下载链接，允许重定向，添加重试机制
    max_download_retries = 3
    download_response = None

    for download_attempt in range(max_download_retries):
        try:
            download_response = requests.get(download_url, headers=download_headers, cookies=cookies, allow_redirects=True, timeout=60)

            # 检查下载是否成功
            if download_response.status_code >= 500 or '502 Bad Gateway' in download_response.text:
                print(f"下载链接服务器错误 ({download_response.status_code}), 第{download_attempt+1}次重试...")
                time.sleep(3 * (download_attempt + 1))
                continue

            # 成功获取下载内容
            break

        except Exception as e:
            print(f"下载异常: {e}, 第{download_attempt+1}次重试...")
            time.sleep(3 * (download_attempt + 1))
            continue

    if download_response is None or download_response.status_code >= 500:
        print("下载失败，无法获取文件内容")
        exit(1)

    print(f"响应状态码: {download_response.status_code}")
    print(f"响应头: {dict(download_response.headers)}")
    print(f"Content-Length: {download_response.headers.get('Content-Length', '未知')}")
    print(f"实际下载大小: {len(download_response.content)} 字节")

    # 检查是否为空响应
    if len(download_response.content) == 0:
        print("警告：下载内容为空，可能需要处理重定向或其他验证")
        # 尝试打印响应文本看看是否有问题
        print("响应内容:")
        print(download_response.text)
    else:
        # 提取文件名（从URL中）
        filename = download_url.split('/')[-1]
        # 解码URL编码的文件名
        filename = unquote(filename)

        # 生成安全的文件名（移除Windows文件系统不支持的字符）
        import os
        import re

        # Windows文件系统不支持的字符：< > : " / \ | ? *
        # 从URL中提取原始文件名并解码
        base_filename = unquote(download_url.split('/')[-1])

        # 提取文件扩展名
        file_extension = ''
        if '.' in base_filename:
            # 获取最后一个点后面的扩展名
            file_extension = '.' + base_filename.rsplit('.', 1)[-1].lower()
            # 移除扩展名，保留基本信息
            base_filename = base_filename.rsplit('.', 1)[0]
        else:
            # 如果没有扩展名，默认使用.epub
            file_extension = '.epub'

        # 替换不支持的字符
        safe_filename = re.sub(r'[<>:"/\\|?*]', '_', base_filename)  # 替换为下划线
        safe_filename = safe_filename + file_extension

        # 进一步简化：只取书名部分（第一个 -- 之前），保留扩展名
        simple_filename = safe_filename.split('--')[0].strip()
        # 确保有扩展名
        if not simple_filename.endswith(file_extension):
            simple_filename += file_extension

        print(f"原始文件名: {base_filename}{file_extension}")
        print(f"文件扩展名: {file_extension}")
        print(f"安全文件名: {simple_filename}")

        print(f"原文件名: {filename}")
        print(f"简化文件名: {simple_filename}")

        current_dir = os.getcwd()
        full_path = os.path.join(current_dir, simple_filename)

        print(f"当前工作目录: {current_dir}")
        print(f"完整文件路径: {full_path}")
        print(f"准备写入 {len(download_response.content)} 字节")

        # 保存文件（使用简化的文件名）
        try:
            with open(simple_filename, 'wb') as f:
                f.write(download_response.content)

            # 验证文件是否真的写入了
            if os.path.exists(simple_filename):
                actual_size = os.path.getsize(simple_filename)
                print(f"文件已成功保存: {simple_filename}")
                print(f"实际文件大小: {actual_size} 字节")

                # 检查文件内容的前几个字节，验证文件格式
                with open(simple_filename, 'rb') as f:
                    header = f.read(100)

                    # 根据扩展名验证文件格式
                    if simple_filename.endswith('.epub'):
                        if header.startswith(b'PK'):
                            print("✓ 文件格式确认：EPUB (ZIP格式)")
                            print("\n📖 如何打开EPUB文件:")
                            print("   - Windows: Microsoft Edge浏览器、Calibre、Adobe Digital Editions")
                            print("   - 手机: Apple Books(iOS)、Google Play Books(Android)")
                            print("   - 在线: https://epubreader.com/ 或直接拖入浏览器")
                        else:
                            print("✗ 警告：文件头不是EPUB格式")
                    elif simple_filename.endswith('.pdf'):
                        if header.startswith(b'%PDF'):
                            print("✓ 文件格式确认：PDF")
                            print("\n📖 如何打开PDF文件:")
                            print("   - Windows: Adobe Reader、浏览器、Sumatra PDF")
                            print("   - 手机: Adobe Acrobat Reader(iOS/Android)")
                        else:
                            print("✗ 警告：文件头不是PDF格式")
                    elif simple_filename.endswith('.mobi'):
                        print("✓ 文件格式：MOBI")
                        print("\n📖 如何打开MOBI文件:")
                        print("   - Kindle设备或Kindle应用")
                        print("   - Calibre阅读器")
                    else:
                        print(f"✓ 文件格式：{file_extension.upper()}")
            else:
                print(f"✗ 错误：文件保存失败，文件不存在")
        except Exception as e:
            print(f"✗ 保存文件时出错: {e}")

else:
    print("未找到下载链接")
    print("=" * 50)
    print("完整的返回内容:")
    print("=" * 50)
    print(response.text)
    print("=" * 50)
