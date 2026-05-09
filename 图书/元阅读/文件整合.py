import os
import glob

def integrate_txt_files():
    """
    整合当前文件夹下的所有txt文件，将其内容合并到一个文件中
    """
    # 获取当前脚本所在目录
    current_dir = os.path.dirname(os.path.abspath(__file__))

    # 查找所有txt文件
    txt_files = glob.glob(os.path.join(current_dir, "*.txt"))

    # 排除整合后的输出文件
    output_file = os.path.join(current_dir, "整合结果.txt")
    txt_files = [f for f in txt_files if f != output_file]

    # 按文件名排序
    txt_files.sort()

    print(f"找到 {len(txt_files)} 个txt文件")

    # 整合文件内容
    with open(output_file, 'w', encoding='utf-8') as outfile:
        for i, txt_file in enumerate(txt_files, 1):
            filename = os.path.basename(txt_file)
            print(f"正在处理: {filename} ({i}/{len(txt_files)})")

            # 写入文件分隔符
            outfile.write(f"\n{'='*80}\n")
            outfile.write(f"文件: {filename}\n")
            outfile.write(f"{'='*80}\n\n")

            # 读取并写入文件内容
            try:
                with open(txt_file, 'r', encoding='utf-8') as infile:
                    content = infile.read()
                    outfile.write(content)
                    outfile.write('\n')
            except Exception as e:
                print(f"读取文件 {filename} 时出错: {e}")
                outfile.write(f"[读取文件时出错: {e}]\n")

    print(f"\n整合完成！结果已保存到: 整合结果.txt")
    print(f"总共处理了 {len(txt_files)} 个文件")

def integrate_txt_files_simple():
    """
    简单整合：直接连接所有txt文件内容，不添加分隔符
    """
    current_dir = os.path.dirname(os.path.abspath(__file__))

    # 查找所有txt文件
    txt_files = glob.glob(os.path.join(current_dir, "*.txt"))

    # 排除整合后的输出文件
    output_file = os.path.join(current_dir, "整合结果_简单版.txt")
    txt_files = [f for f in txt_files if f != output_file]

    # 同时也排除带分隔符的整合结果文件
    result_file = os.path.join(current_dir, "整合结果.txt")
    txt_files = [f for f in txt_files if f != result_file]

    txt_files.sort()

    print(f"找到 {len(txt_files)} 个txt文件")

    with open(output_file, 'w', encoding='utf-8') as outfile:
        for i, txt_file in enumerate(txt_files, 1):
            filename = os.path.basename(txt_file)
            print(f"正在处理: {filename} ({i}/{len(txt_files)})")

            try:
                with open(txt_file, 'r', encoding='utf-8') as infile:
                    content = infile.read()
                    outfile.write(content)
                    if i < len(txt_files):  # 不是最后一个文件时添加换行
                        outfile.write('\n')
            except Exception as e:
                print(f"读取文件 {filename} 时出错: {e}")

    print(f"\n整合完成！结果已保存到: 整合结果_简单版.txt")

if __name__ == "__main__":
    print("开始整合txt文件...")
    print("1. 带分隔符的整合（推荐）")
    print("2. 简单整合（直接连接）")
    print("3. 执行两种整合方式\n")

    # 执行带分隔符的整合
    integrate_txt_files()
    print("\n" + "-"*80 + "\n")

    # 执行简单整合
    integrate_txt_files_simple()
