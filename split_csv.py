import pandas as pd
import os
from pathlib import Path

# 配置参数
input_file = r'c:\Users\admin\py\图书\下载(anna)\cleaned_file.csv'
output_dir = r'H:\cleaned_file'
rows_per_file = 3000

# 创建输出目录
os.makedirs(output_dir, exist_ok=True)

# 读取CSV文件
print(f"正在读取文件: {input_file}")
df = pd.read_csv(input_file, encoding='utf-8')
total_rows = len(df)
print(f"总行数: {total_rows}")

# 计算需要拆分成多少个文件
num_files = (total_rows + rows_per_file - 1) // rows_per_file
print(f"将拆分为 {num_files} 个文件")

# 拆分并保存文件
for i in range(num_files):
    start_idx = i * rows_per_file
    end_idx = min((i + 1) * rows_per_file, total_rows)

    # 获取当前分片的数据
    chunk = df.iloc[start_idx:end_idx]

    # 生成文件名
    output_file = os.path.join(output_dir, f'cleaned_file_part_{i+1}.csv')

    # 保存为CSV
    chunk.to_csv(output_file, index=False, encoding='utf-8')

    print(f"已保存: {output_file} (行 {start_idx+1}-{end_idx})")

print(f"\n完成！所有文件已保存到: {output_dir}")
