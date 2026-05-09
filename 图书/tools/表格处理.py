import pandas as pd

file_path = r'E:\dangdang图书\文学-古诗词.xlsx'

# 读取Excel文件
df = pd.read_excel(file_path)

# 处理A列（第一列）
# 将每个链接的第一个字符"/"移除
df.iloc[:, 0] = df.iloc[:, 0].apply(lambda x: str(x)[1:] if pd.notna(x) and str(x).startswith('/') else x)

# 保存修改后的文件
df.to_excel(file_path, index=False)

print("处理完成！已移除A列链接的第一个字符'/'")
