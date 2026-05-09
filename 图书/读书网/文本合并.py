import os
import re

def extract_book_name(book_entry):
    """从书籍条目中提取书名，用于去重"""
    # 匹配《书名》格式
    match = re.search(r'《([^》]+)》', book_entry)
    if match:
        return match.group(1).strip()
    return None

def merge_and_deduplicate_txt():
    """合并所有txt文件并根据书名去重"""

    # 获取当前脚本所在目录的上级目录（读书网文件夹）
    base_dir = os.path.dirname(os.path.abspath(__file__))

    # 存储所有书籍条目
    all_books = []
    # 存储已见过的书名，用于去重
    seen_book_names = set()

    # 统计信息
    total_files = 0
    total_entries = 0
    duplicate_count = 0

    print(f"开始处理目录: {base_dir}")
    print("-" * 50)

    # 遍历读书网文件夹下的所有子文件夹
    for folder_name in os.listdir(base_dir):
        folder_path = os.path.join(base_dir, folder_name)

        # 只处理文件夹
        if not os.path.isdir(folder_path):
            continue

        print(f"\n处理文件夹: {folder_name}")

        # 遍历子文件夹中的所有文件
        for filename in os.listdir(folder_path):
            # 只处理txt文件
            if not filename.endswith('.txt'):
                continue

            file_path = os.path.join(folder_path, filename)
            total_files += 1

            try:
                # 读取txt文件
                with open(file_path, 'r', encoding='utf-8') as f:
                    lines = f.readlines()

                # 处理每一行
                for line in lines:
                    line = line.strip()
                    if not line:  # 跳过空行
                        continue

                    total_entries += 1

                    # 提取书名进行去重
                    book_name = extract_book_name(line)

                    if book_name and book_name not in seen_book_names:
                        # 新书名，添加到结果中
                        seen_book_names.add(book_name)
                        all_books.append(line)
                    elif book_name:
                        # 重复书名
                        duplicate_count += 1
                        if duplicate_count <= 5:  # 只显示前5个重复的例子
                            print(f"  重复: 《{book_name}》")

                print(f"  已处理: {filename}")

            except Exception as e:
                print(f"  错误: 无法读取文件 {filename}, 错误: {str(e)}")

    # 输出统计信息
    print("\n" + "=" * 50)
    print("处理完成！")
    print(f"处理的文件总数: {total_files}")
    print(f"读取的总条目数: {total_entries}")
    print(f"去重后的书籍数: {len(all_books)}")
    print(f"重复的书籍数: {duplicate_count}")

    # 保存到新的txt文件
    output_file = os.path.join(base_dir, "读书网.txt")

    with open(output_file, 'w', encoding='utf-8') as f:
        for book in all_books:
            f.write(book + '\n')

    print(f"\n已保存到: {output_file}")
    print(f"文件路径: {os.path.abspath(output_file)}")

if __name__ == "__main__":
    merge_and_deduplicate_txt()
