import tkinter as tk
from tkinter import ttk, scrolledtext, filedialog, messagebox
import requests
import time
import re
import os
import csv
from urllib.parse import unquote
import threading
import queue
import sys

# Windows编码修复（安全版本）
if sys.platform == 'win32':
    import io
    try:
        # 只在stdout和stderr存在且有buffer属性时才进行编码修复
        if sys.stdout is not None and hasattr(sys.stdout, 'buffer'):
            sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        if sys.stderr is not None and hasattr(sys.stderr, 'buffer'):
            sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
    except Exception:
        # 如果编码修复失败，忽略错误继续运行
        pass


class BookDownloadGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("批量图书下载系统")
        self.root.geometry("900x750")

        # 下载状态
        self.is_running = False
        self.stop_flag = False

        # 消息队列（线程间通信）
        self.msg_queue = queue.Queue()

        # 统计数据
        self.total_books = 0
        self.success_count = 0
        self.fail_count = 0
        self.current_index = 0

        # 创建界面
        self.create_widgets()

        # 定期检查消息队列
        self.root.after(100, self.process_queue)

    def create_widgets(self):
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)

        # ===== 配置区域 =====
        config_frame = ttk.LabelFrame(main_frame, text="配置选项", padding="10")
        config_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        config_frame.columnconfigure(1, weight=1)

        # CSV文件选择
        ttk.Label(config_frame, text="CSV文件:").grid(row=0, column=0, sticky=tk.W, pady=2)
        csv_frame = ttk.Frame(config_frame)
        csv_frame.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=2)
        csv_frame.columnconfigure(0, weight=1)

        self.csv_path = tk.StringVar(value="cleaned_file.csv")
        csv_entry = ttk.Entry(csv_frame, textvariable=self.csv_path)
        csv_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        ttk.Button(csv_frame, text="浏览", command=self.browse_csv).grid(row=0, column=1)

        # 下载目录选择
        ttk.Label(config_frame, text="下载目录:").grid(row=1, column=0, sticky=tk.W, pady=2)
        dir_frame = ttk.Frame(config_frame)
        dir_frame.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=2)
        dir_frame.columnconfigure(0, weight=1)

        self.download_dir = tk.StringVar(value=r"G:\图书测试（下载）")
        dir_entry = ttk.Entry(dir_frame, textvariable=self.download_dir)
        dir_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        ttk.Button(dir_frame, text="浏览", command=self.browse_dir).grid(row=0, column=1)

 # 最大下载数
        ttk.Label(config_frame, text="最大下载数:").grid(row=2, column=0, sticky=tk.W, pady=2)
        self.max_books = tk.StringVar(value="")
        max_entry = ttk.Entry(config_frame, textvariable=self.max_books)
        max_entry.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=2)

        # 下载设置
        settings_frame = ttk.Frame(config_frame)
        settings_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)

        # 下载间隔
        ttk.Label(settings_frame, text="下载间隔(秒):").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.download_interval = tk.StringVar(value="5")
        interval_entry = ttk.Entry(settings_frame, textvariable=self.download_interval, width=10)
        interval_entry.grid(row=0, column=1, sticky=tk.W, padx=(5, 15))

        # 重试次数
        ttk.Label(settings_frame, text="重试次数:").grid(row=0, column=2, sticky=tk.W, pady=2)
        self.retry_count = tk.StringVar(value="3")
        retry_entry = ttk.Entry(settings_frame, textvariable=self.retry_count, width=10)
        retry_entry.grid(row=0, column=3, sticky=tk.W, padx=(5, 15))

        # 单本书下载超时(分钟)
        ttk.Label(settings_frame, text="单本书超时(分钟):").grid(row=0, column=4, sticky=tk.W, pady=2)
        self.book_timeout = tk.StringVar(value="5")
        timeout_entry = ttk.Entry(settings_frame, textvariable=self.book_timeout, width=10)
        timeout_entry.grid(row=0, column=5, sticky=tk.W, padx=5)

        # ===== Cookie设置 =====
        cookie_frame = ttk.LabelFrame(main_frame, text="Cookie设置", padding="10")
        cookie_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        cookie_frame.columnconfigure(0, weight=1)

        self.cookie_text = scrolledtext.ScrolledText(cookie_frame, height=6, wrap=tk.WORD)
        self.cookie_text.grid(row=0, column=0, sticky=(tk.W, tk.E))

        # 默认Cookie（Python字典格式）
        default_cookie = """{
    '__ddg1_': 'rrZnzJT0GzNl6eUqgrDm',
    '__ddgid_': 'E4kfNRO6Sm8dKxYs',
    '__ddg2_': '14mrH8TGNsbHBzhC',
    '__ddgmark_': 's0O3Y40qo2JABRdb',
    '__ddg9_': '103.197.71.116',
    '__ddg5_': 'N7bi8NQm47NDVCCK',
    '__ddg10_': '1778137829',
    '__ddg8_': 'HGxvV87rAeaHB502',
}"""
        self.cookie_text.insert(1.0, default_cookie)

        ttk.Button(cookie_frame, text="从浏览器复制Cookie格式", command=self.show_cookie_help).grid(row=1, column=0, pady=5)

        # ===== Header设置 =====
        header_frame = ttk.LabelFrame(main_frame, text="Header设置", padding="10")
        header_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        header_frame.columnconfigure(0, weight=1)

        self.header_text = scrolledtext.ScrolledText(header_frame, height=8, wrap=tk.WORD)
        self.header_text.grid(row=0, column=0, sticky=(tk.W, tk.E))

        # 默认Header（Python字典格式）
        default_header = """{
    'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
    'accept-language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
    'cache-control': 'no-cache',
    'pragma': 'no-cache',
    'priority': 'u=0, i',
    'referer': 'https://zh.annas-archive.gl/slow_download/5794645b0305267d52cffae650565ae1/0/0',
    'sec-ch-ua': '"Microsoft Edge";v="147", "Not.A/Brand";v="8", "Chromium";v="147"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"Windows"',
    'sec-fetch-dest': 'document',
    'sec-fetch-mode': 'navigate',
    'sec-fetch-site': 'same-origin',
    'upgrade-insecure-requests': '1',
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Safari/537.36 Edg/147.0.0.0',
}"""
        self.header_text.insert(1.0, default_header)

        # ===== 进度显示 =====
        progress_frame = ttk.LabelFrame(main_frame, text="下载进度", padding="10")
        progress_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        progress_frame.columnconfigure(0, weight=1)

        # 进度条
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 5))

        # 状态标签
        self.status_label = ttk.Label(progress_frame, text="就绪")
        self.status_label.grid(row=1, column=0, sticky=tk.W)

        # 统计标签
        stats_frame = ttk.Frame(progress_frame)
        stats_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=5)

        self.stats_label = ttk.Label(stats_frame, text="总数: 0 | 成功: 0 | 失败: 0")
        self.stats_label.grid(row=0, column=0, sticky=tk.W)

        # ===== 日志显示 =====
        log_frame = ttk.LabelFrame(main_frame, text="执行日志", padding="10")
        log_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)

        self.log_text = scrolledtext.ScrolledText(log_frame, height=12, wrap=tk.WORD, state='disabled')
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # ===== 控制按钮 =====
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=5, column=0, columnspan=2, pady=10)

        self.start_button = ttk.Button(button_frame, text="开始下载", command=self.start_download)
        self.start_button.grid(row=0, column=0, padx=5)

        self.stop_button = ttk.Button(button_frame, text="停止", command=self.stop_download, state='disabled')
        self.stop_button.grid(row=0, column=1, padx=5)

        self.clear_button = ttk.Button(button_frame, text="清空日志", command=self.clear_log)
        self.clear_button.grid(row=0, column=2, padx=5)

        # 配置主框架的行权重
        main_frame.rowconfigure(4, weight=1)

    def browse_csv(self):
        filename = filedialog.askopenfilename(
            title="选择CSV文件",
            filetypes=[("CSV文件", "*.csv"), ("所有文件", "*.*")]
        )
        if filename:
            self.csv_path.set(filename)

    def browse_dir(self):
        directory = filedialog.askdirectory(title="选择下载目录")
        if directory:
            self.download_dir.set(directory)

    def show_cookie_help(self):
        help_text = """从浏览器复制Cookie的方法：

1. Chrome/Edge浏览器：
   - 按F12打开开发者工具
   - 访问 annas-archive.gl 网站
   - 点击"Application"或"应用程序"标签
   - 左侧找到"Cookies" -> 点击网站链接
   - 复制所有Cookie的名称和值

2. 格式示例：
   __ddg1_=rrZnzJT0GzNl6eUqgrDm
   __ddgid_=E4kfNRO6Sm8dKxYs

每行一个Cookie，格式为：名称=值
"""
        messagebox.showinfo("Cookie设置帮助", help_text)

    def log(self, message):
        """添加日志消息"""
        self.msg_queue.put(('log', message))

    def update_progress(self, current, total):
        """更新进度条"""
        self.msg_queue.put(('progress', (current, total)))

    def update_stats(self, success, fail, total):
        """更新统计信息"""
        self.msg_queue.put(('stats', (success, fail, total)))

    def update_status(self, status):
        """更新状态标签"""
        self.msg_queue.put(('status', status))

    def process_queue(self):
        """处理消息队列中的消息"""
        try:
            while True:
                msg_type, msg_data = self.msg_queue.get_nowait()

                if msg_type == 'log':
                    self.log_text.config(state='normal')
                    self.log_text.insert(tk.END, msg_data + '\n')
                    self.log_text.see(tk.END)
                    self.log_text.config(state='disabled')

                elif msg_type == 'progress':
                    current, total = msg_data
                    if total > 0:
                        progress = (current / total) * 100
                        self.progress_var.set(progress)

                elif msg_type == 'stats':
                    success, fail, total = msg_data
                    self.stats_label.config(text=f"总数: {total} | 成功: {success} | 失败: {fail}")

                elif msg_type == 'status':
                    self.status_label.config(text=msg_data)

                elif msg_type == 'finished':
                    self.start_button.config(state='normal')
                    self.stop_button.config(state='disabled')
                    self.is_running = False
                    messagebox.showinfo("完成", f"下载完成！\n成功: {self.success_count}\n失败: {self.fail_count}")

        except queue.Empty:
            pass

        # 继续定期检查队列
        self.root.after(100, self.process_queue)

    def parse_cookies(self):
        """解析Cookie文本为字典（支持Python字典格式）"""
        cookie_text = self.cookie_text.get(1.0, tk.END).strip()

        # 检查是否是Python字典格式
        if cookie_text.startswith('{') and cookie_text.endswith('}'):
            try:
                # 使用ast.literal_eval安全地解析Python字典
                import ast
                cookies = ast.literal_eval(cookie_text)
                if isinstance(cookies, dict):
                    return cookies
            except:
                pass

        # 回退到简单的键值对解析
        cookies = {}
        for line in cookie_text.split('\n'):
            line = line.strip()
            if '=' in line and not line.startswith('#'):
                name, value = line.split('=', 1)
                cookies[name.strip()] = value.strip()

        return cookies

    def parse_headers(self):
        """解析Header文本为字典（支持Python字典格式）"""
        header_text = self.header_text.get(1.0, tk.END).strip()

        # 检查是否是Python字典格式
        if header_text.startswith('{') and header_text.endswith('}'):
            try:
                # 使用ast.literal_eval安全地解析Python字典
                import ast
                headers = ast.literal_eval(header_text)
                if isinstance(headers, dict):
                    return headers
            except:
                pass

        # 回退到简单的键值对解析
        headers = {}
        for line in header_text.split('\n'):
            line = line.strip()
            if ':' in line and not line.startswith('#'):
                name, value = line.split(':', 1)
                headers[name.strip()] = value.strip()

        return headers

    def validate_config(self):
        """验证配置"""
        csv_file = self.csv_path.get().strip()
        download_dir = self.download_dir.get().strip()

        if not os.path.exists(csv_file):
            messagebox.showerror("错误", f"CSV文件不存在：{csv_file}")
            return False

        try:
            os.makedirs(download_dir, exist_ok=True)
        except Exception as e:
            messagebox.showerror("错误", f"无法创建下载目录：{e}")
            return False

        max_books_str = self.max_books.get().strip()
        if max_books_str:
            try:
                max_books = int(max_books_str)
                if max_books <= 0:
                    raise ValueError()
            except ValueError:
                messagebox.showerror("错误", "最大下载数必须是正整数")
                return False

        # 验证下载间隔
        interval_str = self.download_interval.get().strip()
        try:
            interval = int(interval_str)
            if interval < 0:
                raise ValueError()
        except ValueError:
            messagebox.showerror("错误", "下载间隔必须是非负整数")
            return False

        # 验证重试次数
        retry_str = self.retry_count.get().strip()
        try:
            retry = int(retry_str)
            if retry < 0:
                raise ValueError()
        except ValueError:
            messagebox.showerror("错误", "重试次数必须是非负整数")
            return False

        # 验证超时时间
        timeout_str = self.book_timeout.get().strip()
        try:
            timeout = int(timeout_str)
            if timeout <= 0:
                raise ValueError()
        except ValueError:
            messagebox.showerror("错误", "超时时间必须是正整数")
            return False

        return True

    def start_download(self):
        """开始下载"""
        if not self.validate_config():
            return

        self.is_running = True
        self.stop_flag = False
        self.success_count = 0
        self.fail_count = 0
        self.current_index = 0

        # 更新UI状态
        self.start_button.config(state='disabled')
        self.stop_button.config(state='normal')
        self.progress_var.set(0)
        self.stats_label.config(text="总数: 0 | 成功: 0 | 失败: 0")
        self.status_label.config(text="准备中...")

        # 清空日志
        self.log_text.config(state='normal')
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state='disabled')

        # 在新线程中运行下载（不使用daemon，避免线程被意外终止）
        download_thread = threading.Thread(target=self.run_download, daemon=False)
        download_thread.start()

    def stop_download(self):
        """停止下载"""
        self.stop_flag = True
        self.update_status("正在停止...")
        self.log("正在停止下载...")

    def clear_log(self):
        """清空日志"""
        self.log_text.config(state='normal')
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state='disabled')

    def run_download(self):
        """执行下载（在后台线程中运行）"""
        try:
            self.log("🚀 下载线程启动...")

            # 获取配置
            csv_file = self.csv_path.get().strip()
            download_dir = self.download_dir.get().strip()
            max_books_str = self.max_books.get().strip()
            max_books = int(max_books_str) if max_books_str else None

            self.log(f"📂 下载目录: {download_dir}")
            self.log(f"📄 CSV文件: {csv_file}")

            # 新增参数
            download_interval = int(self.download_interval.get().strip())
            retry_times = int(self.retry_count.get().strip())
            book_timeout_minutes = int(self.book_timeout.get().strip())

            self.log(f"⏱️  下载间隔: {download_interval}秒")
            self.log(f"🔄 重试次数: {retry_times}次")
            self.log(f"⏰ 单本书超时: {book_timeout_minutes}分钟")

            # 解析Cookie和Header
            self.log("🍪 解析Cookie...")
            cookies = self.parse_cookies()
            self.log(f"✓ Cookie解析完成，共{len(cookies)}个")

            self.log("📋 解析Header...")
            headers = self.parse_headers()
            self.log(f"✓ Header解析完成，共{len(headers)}个")

            self.log("=" * 60)
            self.log("📚 批量图书下载系统")
            self.log("=" * 60)

            # 读取书籍列表
            books_list = self.read_books_from_csv(csv_file)
            if not books_list:
                self.log("❌ 没有找到有效的书籍信息")
                self.msg_queue.put(('finished', None))
                return

            # 限制下载数量
            original_count = len(books_list)
            if max_books:
                books_list = books_list[:max_books]

            self.total_books = len(books_list)
            self.log(f"准备下载 {self.total_books} 本图书")
            self.update_stats(0, 0, self.total_books)

            # 初始化跳过计数
            skip_count = 0

            # 逐个处理
            for i, book_info in enumerate(books_list, 1):
                if self.stop_flag:
                    self.log("\n⚠ 用户停止下载")
                    break

                self.current_index = i
                isbn = book_info['isbn']
                title = book_info['title']

                self.log(f"\n📖 [{i}/{self.total_books}] 处理: {title} (ISBN: {isbn})")
                self.log("-" * 60)
                self.update_status(f"正在下载 [{i}/{self.total_books}]: {title[:30]}")

                # 检查文件是否已存在
                existing_files = []
                for ext in ['.epub', '.pdf', '.mobi', '.azw3']:
                    file_path = os.path.join(download_dir, f"{isbn}{ext}")
                    if os.path.exists(file_path):
                        file_size = os.path.getsize(file_path)
                        existing_files.append((ext, file_size, file_path))

                if existing_files:
                    # 找到已存在的文件
                    ext, file_size, file_path = existing_files[0]
                    self.log(f"  ⏭️  文件已存在: {isbn}{ext} ({file_size} 字节)")
                    self.log(f"  ✓ 跳过下载")
                    skip_count += 1
                    self.update_stats(self.success_count, self.fail_count, self.total_books)
                    self.update_progress(i, self.total_books)
                    continue
                # 第一步：搜索获取MD5链接
                md5_url = self.search_by_isbn(isbn, book_info['title'], cookies, headers)
                if not md5_url:
                    self.fail_count += 1
                    self.update_stats(self.success_count, self.fail_count, self.total_books)
                    self.update_progress(i, self.total_books)
                    continue

                # 第二步：获取慢速下载页面链接
                slow_download_url = self.get_slow_download_link(md5_url, cookies, headers)
                if not slow_download_url:
                    self.fail_count += 1
                    self.update_stats(self.success_count, self.fail_count, self.total_books)
                    self.update_progress(i, self.total_books)
                    continue

                # 第三步：处理倒计时并下载文件（带超时和重试）
                success = self.download_book_with_timeout(
                    slow_download_url, book_info, download_dir, cookies, headers,
                    retry_times, book_timeout_minutes
                )
                if success:
                    self.success_count += 1
                else:
                    self.fail_count += 1

                self.update_stats(self.success_count, self.fail_count, self.total_books)
                self.update_progress(i, self.total_books)

                # 避免请求过于频繁，使用配置的下载间隔
                if not self.stop_flag and i < self.total_books and download_interval > 0:
                    self.log(f"⏳ 等待{download_interval}秒...")
                    time.sleep(download_interval)

            # 保存成功的ISBN
            if self.success_count > 0:
                success_isbns = [book_info['isbn'] for i, book_info in enumerate(books_list[:self.current_index])
                               if i < self.current_index]
                self.save_success_isbns(success_isbns[:self.success_count], download_dir)

            # 打印统计信息
            self.log("\n" + "=" * 60)
            self.log("📊 下载统计")
            self.log("=" * 60)
            self.log(f"📚 总书籍数: {original_count} 本")
            self.log(f"🎯 本次下载: {self.current_index} 本")
            self.log(f"✅ 成功: {self.success_count} 本")
            self.log(f"❌ 失败: {self.fail_count} 本")
            self.log(f"⏭️  跳过: {skip_count} 本 (已存在)")
            self.log(f"📁 文件保存在: {download_dir}")
            self.log("=" * 60)

            self.update_status("下载完成")
            self.msg_queue.put(('finished', None))

        except Exception as e:
            import traceback
            error_detail = traceback.format_exc()
            self.log(f"❌ 发生错误: {e}")
            self.log(f"📋 错误详情:\n{error_detail}")
            self.update_status(f"下载出错: {e}")
            self.msg_queue.put(('finished', None))

    def read_books_from_csv(self, csv_file):
        """从CSV文件中读取书籍信息"""
        books_list = []

        try:
            with open(csv_file, 'r', encoding='utf-8') as f:
                sample = f.read(1024)
                f.seek(0)

                sniffer = csv.Sniffer()
                try:
                    delimiter = sniffer.sniff(sample).delimiter
                except:
                    delimiter = ','

                reader = csv.reader(f, delimiter=delimiter)

                headers = next(reader, [])
                headers = [h.strip('﻿').strip() for h in headers]
                self.log(f"CSV文件列: {headers}")

                isbn_col = None
                title_col = None

                for i, col in enumerate(headers):
                    col_lower = col.lower()
                    if 'isbn' in col_lower or '编号' in col_lower:
                        isbn_col = i
                    elif 'title' in col_lower or '书名' in col_lower or '标题' in col_lower:
                        title_col = i

                if isbn_col is None:
                    isbn_col = 0
                    self.log("未找到ISBN列，使用第一列")

                if title_col is None:
                    for i in range(1, min(4, len(headers))):
                        if i != isbn_col:
                            title_col = i
                            break
                    self.log(f"使用第{title_col+1}列作为title列")

                for row in reader:
                    if len(row) > max(isbn_col, title_col or 0):
                        isbn = row[isbn_col].strip()
                        title = row[title_col].strip() if title_col is not None and title_col < len(row) else ""

                        if isbn:
                            books_list.append({
                                'isbn': isbn,
                                'title': title if title else f"Book_{isbn}"
                            })

            self.log(f"从CSV中读取到 {len(books_list)} 个有效书籍信息")
            return books_list

        except FileNotFoundError:
            self.log(f"错误: 找不到CSV文件 {csv_file}")
            return []
        except Exception as e:
            self.log(f"读取CSV文件出错: {e}")
            return []

    def search_by_isbn(self, isbn, csv_title, cookies, headers):
        """通过ISBN搜索获取MD5链接"""
        self.log(f"[搜索] ISBN: {isbn}")
        if csv_title:
            self.log(f"  📚 目标书名: {csv_title}")

        search_isbn = isbn.replace('-', '') if '-' in isbn else isbn
        self.log(f"  🔍 搜索关键词: {search_isbn}")

        params = {
            'index': '',
            'page': '1',
            'sort': '',
            'display': '',
            'q': search_isbn,
        }

        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = requests.get('https://zh.annas-archive.gl/search',
                                      params=params, cookies=cookies, headers=headers, timeout=30)

                if response.status_code >= 500:
                    self.log(f"  ⚠ 服务器错误 ({response.status_code}), 第{attempt+1}次重试...")
                    time.sleep(5 * (attempt + 1))
                    continue

                if '502 Bad Gateway' in response.text or 'Bad Gateway' in response.text:
                    self.log(f"  ⚠ 网关错误, 第{attempt+1}次重试...")
                    time.sleep(5 * (attempt + 1))
                    continue

                all_books = self.parse_search_results(response.text)

                if not all_books:
                    self.log(f"  ✗ 未找到 {isbn} 的MD5链接")
                    return None

                self.log(f"  ✓ 找到 {len(all_books)} 个搜索结果")

                if csv_title:
                    best_match = self.find_best_match(all_books, csv_title)
                    if best_match:
                        self.log(f"  ✓ 🎯 最佳匹配: {best_match['title'][:50]}...")
                        self.log(f"  📋 详情: 语言={best_match['language']:8} | 格式={best_match['format']:4} | 大小={best_match['size']:8}")
                        return best_match['md5_url']
                    else:
                        first_book = all_books[0]
                        self.log(f"  ⚠ 未找到匹配结果，使用第一个: {first_book['title'][:50]}...")
                        return first_book['md5_url']
                else:
                    first_book = all_books[0]
                    self.log(f"  ✓ 使用第一个结果: {first_book['title'][:50]}...")
                    return first_book['md5_url']

            except requests.exceptions.RequestException as e:
                self.log(f"  ⚠ 请求异常: {e}, 第{attempt+1}次重试...")
                time.sleep(5 * (attempt + 1))
                continue
            except Exception as e:
                self.log(f"  ✗ 搜索出错: {e}")
                return None

        self.log(f"  ✗ 搜索失败，已达最大重试次数")
        return None

    def parse_search_results(self, html_content):
        """解析搜索结果HTML"""
        books = []

        try:
            md5_links_pattern = r'<a\s+href="(/md5/[^"]+)"'
            md5_links = re.findall(md5_links_pattern, html_content)
            md5_links = list(set(md5_links))

            for md5_path in md5_links:
                md5_url = 'https://zh.annas-archive.gl' + md5_path

                title_pattern = r'<a\s+href="(' + re.escape(md5_path) + r')"[^>]*>([^<]+)</a>'
                title_match = re.search(title_pattern, html_content)

                if title_match:
                    title = title_match.group(2).strip()
                else:
                    title = "未知书名"

                language = "未知"
                format_type = "未知"
                size = "未知"

                link_pos = html_content.find(md5_path)
                if link_pos != -1:
                    context = html_content[link_pos:link_pos + 500]

                    format_match = re.search(r'\b(PDF|EPUB|MOBI|AZW3|DJVU)\b', context, re.IGNORECASE)
                    if format_match:
                        format_type = format_match.group(1).upper()

                    size_match = re.search(r'(\d+\.?\d*[KMB]B)', context, re.IGNORECASE)
                    if size_match:
                        size = size_match.group(1)

                    lang_match = re.search(r'([^\s]+)\s*\[([a-z]{2})\]', context)
                    if lang_match:
                        language = f"{lang_match.group(1)} [{lang_match.group(2)}]"

                books.append({
                    'md5_url': md5_url,
                    'title': title,
                    'language': language,
                    'format': format_type,
                    'size': size
                })

        except Exception as e:
            self.log(f"  ⚠ 解析搜索结果时出错: {e}")

        return books

    def find_best_match(self, books, csv_title):
        """找到最佳匹配的书籍"""
        if not books:
            return None

        csv_title_clean = self.clean_title(csv_title)

        scored_books = []
        for i, book in enumerate(books):
            book_title_clean = self.clean_title(book['title'])

            score = 0
            if csv_title_clean == book_title_clean:
                score += 100
            elif csv_title_clean in book_title_clean or book_title_clean in csv_title_clean:
                score += 80
            else:
                similarity = self.calculate_similarity(csv_title_clean, book_title_clean)
                score += int(similarity * 50)

            if book['format'] == 'PDF':
                score += 5

            book['score'] = score
            scored_books.append(book)

        scored_books.sort(key=lambda x: x['score'], reverse=True)

        if scored_books:
            return scored_books[0]

        return None

    def clean_title(self, title):
        """清理书名"""
        title = re.sub(r'[^\w一-鿿]', '', title)
        title = title.lower().strip()
        return title

    def calculate_similarity(self, title1, title2):
        """计算相似度"""
        if not title1 or not title2:
            return 0

        try:
            from difflib import SequenceMatcher
            return SequenceMatcher(None, title1, title2).ratio()
        except:
            common_chars = set(title1) & set(title2)
            total_chars = set(title1) | set(title2)
            return len(common_chars) / len(total_chars) if total_chars else 0

    def get_slow_download_link(self, md5_url, cookies, headers):
        """获取慢速下载链接"""
        self.log(f"[获取慢速下载链接] {md5_url}")

        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = requests.get(md5_url, cookies=cookies, headers=headers, timeout=30)

                if response.status_code >= 500:
                    self.log(f"  ⚠ 服务器错误 ({response.status_code}), 第{attempt+1}次重试...")
                    time.sleep(5 * (attempt + 1))
                    continue

                if '502 Bad Gateway' in response.text or 'Bad Gateway' in response.text:
                    self.log(f"  ⚠ 网关错误, 第{attempt+1}次重试...")
                    time.sleep(5 * (attempt + 1))
                    continue

                match = re.search(r'href="(/slow_download/[^"]+)"', response.text)
                if match:
                    slow_download_path = match.group(1)
                    slow_download_url = 'https://zh.annas-archive.gl' + slow_download_path
                    self.log(f"  ✓ 找到慢速下载页面")
                    return slow_download_url
                else:
                    self.log(f"  ✗ 未找到慢速下载链接")
                    return None

            except requests.exceptions.RequestException as e:
                self.log(f"  ⚠ 请求异常: {e}, 第{attempt+1}次重试...")
                time.sleep(5 * (attempt + 1))
            except Exception as e:
                self.log(f"  ✗ 获取慢速下载链接出错: {e}")
                return None

        self.log(f"  ✗ 获取慢速下载链接失败，已达最大重试次数")
        return None

    def download_book_with_timeout(self, slow_download_url, book_info, download_dir, cookies, headers, retry_times, timeout_minutes):
        """带超时和重试的下载函数"""
        import signal

        def timeout_handler(signum, frame):
            raise TimeoutError(f"下载超时（{timeout_minutes}分钟）")

        # Windows系统不支持signal.alarm，使用threading.Timer实现超时
        class TimeoutException(Exception):
            pass

        def download_with_timeout():
            for attempt in range(retry_times):
                if self.stop_flag:
                    return False

                if attempt > 0:
                    self.log(f"  🔄 第{attempt + 1}次尝试...")
                else:
                    self.log(f"  📥 开始下载...")

                success = self.download_book(slow_download_url, book_info, download_dir, cookies, headers)
                if success:
                    return True

                if attempt < retry_times - 1:
                    self.log(f"  ⏳ 等待3秒后重试...")
                    time.sleep(3)

            return False

        # 使用线程实现超时控制
        result = [False]  # 使用列表来在嵌套函数中存储结果
        exception = [None]

        def worker():
            try:
                result[0] = download_with_timeout()
            except Exception as e:
                exception[0] = e

        import threading
        thread = threading.Thread(target=worker)
        thread.daemon = True
        thread.start()

        # 等待线程完成或超时
        thread.join(timeout_minutes * 60)

        if thread.is_alive():
            self.log(f"  ⏰ 下载超时（{timeout_minutes}分钟），跳过此书")
            return False

        if exception[0]:
            self.log(f"  ❌ 下载出错: {exception[0]}")
            return False

        return result[0]

    def download_book(self, slow_download_url, book_info, download_dir, cookies, headers):
        """下载图书文件"""
        isbn = book_info['isbn']
        title = book_info['title']

        try:
            session = requests.Session()
            session.cookies.update(cookies)

            download_headers = headers.copy()
            download_headers['referer'] = slow_download_url

            max_retries = 5
            response = None

            for attempt in range(max_retries):
                try:
                    response = session.get(slow_download_url, headers=download_headers, timeout=30)

                    if response.status_code >= 500 or '502 Bad Gateway' in response.text:
                        self.log(f"  ⚠ 服务器错误, 第{attempt+1}次重试...")
                        time.sleep(5 * (attempt + 1))
                        continue

                    break

                except Exception as e:
                    self.log(f"  ⚠ 请求异常: {e}, 第{attempt+1}次重试...")
                    time.sleep(5 * (attempt + 1))
                    continue

            if response is None or '502 Bad Gateway' in response.text:
                self.log("  ✗ 无法连接到服务器")
                return False

            max_attempts = 3
            for attempt in range(max_attempts):
                countdown_match = re.search(r'<span\s+class="js-partner-countdown">(\d+)</span>\s+秒后下载', response.text)
                if countdown_match:
                    countdown = int(countdown_match.group(1))
                    self.log(f"  ✓ 检测到倒计时: {countdown} 秒")

                    wait_time = countdown + 2
                    self.log(f"  等待 {wait_time} 秒...")
                    time.sleep(wait_time)

                    response = session.get(slow_download_url, headers=download_headers, timeout=30)

                    if response.status_code >= 500 or '502 Bad Gateway' in response.text:
                        self.log(f"  ⚠ 服务器错误，继续等待...")
                        continue
                else:
                    self.log(f"  ✓ 未检测到倒计时，尝试提取下载链接")
                    break

            self.log(f"  📊 HTTP状态码: {response.status_code}")

            if "立即下载" not in response.text and "download" not in response.text.lower():
                self.log("  ✗ 页面不包含下载链接")
                return False

            download_patterns = [
                r'<a\s+[^>]*?href="(https://[^"]+)"[^>]*target="_blank"[^>]*>📚立即下载</a>',
                r'<a\s+[^>]*?href="(https://[^"]+)"[^>]*>📚立即下载</a>',
                r'<a\s+[^>]*?href="(https://[^"]+)"[^>]*target="_blank"[^>]*>立即下载</a>',
                r'<a\s+[^>]*?href="(https://[^"]+)"[^>]*>立即下载</a>',
                r'<a\s+[^>]*?href="(https://[^"]+)"[^>]*>.*?下载.*?</a>',
                r'href="(https://[^"]+\.(pdf|epub|mobi|azw3)[^"]*)"',
            ]

            final_download_url = None
            for pattern in download_patterns:
                match = re.search(pattern, response.text, re.IGNORECASE)
                if match:
                    final_download_url = match.group(1)
                    self.log(f"  ✓ 找到下载链接")
                    break

            if not final_download_url:
                self.log("  ✗ 无法从页面中提取下载链接")
                return False

            download_headers['accept'] = 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8'

            max_download_retries = 3
            download_response = None

            for download_attempt in range(max_download_retries):
                try:
                    download_response = session.get(final_download_url, headers=download_headers,
                                                   allow_redirects=True, timeout=60)

                    if download_response.status_code >= 500 or '502 Bad Gateway' in download_response.text:
                        self.log(f"  ⚠ 下载链接服务器错误, 第{download_attempt+1}次重试...")
                        time.sleep(3 * (download_attempt + 1))
                        continue

                    break

                except Exception as e:
                    self.log(f"  ⚠ 下载异常: {e}, 第{download_attempt+1}次重试...")
                    time.sleep(3 * (download_attempt + 1))
                    continue

            if download_response is None or download_response.status_code >= 500 or len(download_response.content) == 0:
                self.log("  ✗ 下载失败")
                return False

            # 检查下载内容是否有效（防止下载错误页面）
            content_size = len(download_response.content)

            # 检查是否是HTML错误页面
            content_preview = download_response.content[:200]
            if content_preview.startswith(b'<!DOCTYPE') or content_preview.startswith(b'<html'):
                self.log(f"  ✗ 下载内容为HTML页面，可能是错误页面")
                self.log(f"  📋 内容预览: {content_preview[:100]}")
                return False

            # 检查文件大小是否过小（小于1KB通常不是有效图书文件）
            if content_size < 1024:
                self.log(f"  ✗ 下载文件过小: {content_size} 字节")
                self.log(f"  📋 内容预览: {content_preview[:100]}")
                return False

            base_filename = unquote(final_download_url.split('/')[-1])

            file_extension = ''
            if '.' in base_filename:
                file_extension = '.' + base_filename.rsplit('.', 1)[-1].lower()
            else:
                file_extension = '.epub'

            simple_filename = f"{isbn}{file_extension}"

            file_path = os.path.join(download_dir, simple_filename)
            with open(file_path, 'wb') as f:
                f.write(download_response.content)

            file_size = os.path.getsize(file_path)

            # 验证文件格式
            is_valid = False
            with open(file_path, 'rb') as f:
                header = f.read(100)

            if simple_filename.endswith('.epub'):
                if header.startswith(b'PK'):
                    is_valid = True
                    self.log(f"  ✓ 文件格式确认：EPUB")
                else:
                    self.log(f"  ✗ 文件头不是EPUB格式")
                    # 删除无效文件
                    os.remove(file_path)
                    return False
            elif simple_filename.endswith('.pdf'):
                if header.startswith(b'%PDF'):
                    is_valid = True
                    self.log(f"  ✓ 文件格式确认：PDF")
                else:
                    self.log(f"  ✗ 文件头不是PDF格式")
                    # 删除无效文件
                    os.remove(file_path)
                    return False
            elif simple_filename.endswith('.mobi'):
                # MOBI文件格式检查比较复杂，这里只检查大小
                if file_size > 1024:
                    is_valid = True
                    self.log(f"  ✓ 文件格式：MOBI (大小验证)")
                else:
                    self.log(f"  ✗ 文件太小")
                    # 删除无效文件
                    os.remove(file_path)
                    return False
            else:
                # 其他格式，只检查大小
                if file_size > 1024:
                    is_valid = True
                    self.log(f"  ✓ 文件格式：{file_extension.upper()}")
                else:
                    self.log(f"  ✗ 文件太小")
                    # 删除无效文件
                    os.remove(file_path)
                    return False

            if is_valid:
                # 检查文件大小，过滤小于5KB的无效文件
                min_size_kb = 5
                min_size_bytes = min_size_kb * 1024

                if file_size < min_size_bytes:
                    self.log(f"  ✗ 文件太小: {file_size} 字节 < {min_size_bytes} 字节 ({min_size_kb}KB)")
                    self.log(f"  🗑️  删除无效文件: {simple_filename}")
                    # 删除小文件
                    try:
                        os.remove(file_path)
                        self.log(f"  ✓ 文件已删除")
                    except Exception as e:
                        self.log(f"  ⚠️  删除文件失败: {e}")
                    return False

                self.log(f"  ✓ 下载成功: {simple_filename} ({file_size} 字节)")
                return True
            else:
                self.log(f"  ✗ 文件验证失败")
                # 删除无效文件
                if os.path.exists(file_path):
                    os.remove(file_path)
                return False

        except Exception as e:
            self.log(f"  ✗ 下载出错: {e}")
            return False

    def save_success_isbns(self, success_isbns, download_dir):
        """保存成功的ISBN到文件"""
        try:
            isbn_file_path = os.path.join(download_dir, "成功下载的ISBN.txt")
            with open(isbn_file_path, 'w', encoding='utf-8') as f:
                for isbn in success_isbns:
                    f.write(isbn + '\n')

            self.log(f"\n✓ 成功的ISBN已保存到: 成功下载的ISBN.txt")
            self.log(f"  共保存 {len(success_isbns)} 个ISBN")

        except Exception as e:
            self.log(f"\n❌ 保存ISBN文件失败: {e}")


def main():
    root = tk.Tk()
    app = BookDownloadGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
