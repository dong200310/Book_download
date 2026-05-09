import re

def is_english(text):
    """检查文本是否只包含英文字符和常见标点"""
    # 移除空格和常见标点符号后，检查是否只包含英文字母
    cleaned = re.sub(r'[\s\-\'\.,:;!?()""''《》·]', '', text)
    return bool(cleaned) and all(ord(char) < 128 for char in cleaned)

def parse_line(line):
    """解析每一行，提取书名和作者"""
    line = line.strip()

    # 跳过空行、分隔线和文件说明行
    if not line or line.startswith('=') or line.startswith('文件:'):
        return None

    # 格式: 《书名》作者 (不要求序号)
    match = re.match(r'《(.*?)》(.+)', line)
    if match:
        return {
            'title': match.group(1),
            'author': match.group(2),
            'original': line
        }
    return None

def filter_english_books(input_file, output_file=None):
    """过滤掉书名和作者都是英文的小说"""
    # 读取文件
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
    except FileNotFoundError:
        print(f"错误: 找不到文件 {input_file}")
        return
    except Exception as e:
        print(f"读取文件时出错: {e}")
        return

    # 保留原始行（包括空行和分隔线）
    filtered_lines = []
    removed_count = 0

    for line in lines:
        parsed = parse_line(line)
        if parsed:
            title_is_english = is_english(parsed['title'])
            author_is_english = is_english(parsed['author'])

            # 如果书名和作者都是英文，则过滤掉
            if title_is_english and author_is_english:
                removed_count += 1
                print(f"过滤: 《{parsed['title']}》 - {parsed['author']}")
            else:
                filtered_lines.append(line)
        else:
            # 保留空行、分隔线等非书籍记录
            filtered_lines.append(line)

    # 写入文件
    if output_file is None:
        output_file = input_file

    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            for line in filtered_lines:
                f.write(line)
        print(f"\n处理完成!")
        print(f"总共过滤掉 {removed_count} 条记录")
        print(f"保留 {len([l for l in filtered_lines if parse_line(l)])} 条书籍记录")
        print(f"结果已保存到: {output_file}")
    except Exception as e:
        print(f"写入文件时出错: {e}")

if __name__ == "__main__":
    input_file = r"C:\Users\admin\py\图书\掌阅\掌阅.txt"

    # 可以指定输出文件，如果为None则覆盖原文件
    output_file = None  # 或者指定新文件路径，例如: r"C:\Users\admin\py\图书\读书派\book_info_output\读书派_filtered.txt"

    filter_english_books(input_file, output_file)
