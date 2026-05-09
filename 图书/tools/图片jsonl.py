import os
import json
import uuid
from pathlib import Path
from PIL import Image

def get_image_resolution(image_path):
    """获取图片分辨率"""
    try:
        with Image.open(image_path) as img:
            width, height = img.size
            return f"{width}*{height}"
    except Exception as e:
        print(f"Warning: Could not get resolution for {image_path}: {e}")
        return "unknown"

def generate_image_id():
    """生成唯一的图片ID"""
    return str(uuid.uuid4()).replace('-', '')

def process_directory_to_jsonl(root_dir, output_file, lang="ru"):
    """
    遍历目录，找到所有图片文件，生成对应的jsonl文件

    Args:
        root_dir: 根目录路径
        output_file: 输出的jsonl文件路径
        lang: 语言代码
    """
    root_path = Path(root_dir)

    # 支持的图片格式
    image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.webp'}

    # 存储所有的json记录
    jsonl_records = []

    # 遍历所有文件
    for image_path in root_path.rglob('*'):
        # 只处理图片文件
        if image_path.suffix.lower() not in image_extensions:
            continue

        # 获取相对路径
        relative_path = image_path.relative_to(root_path)
        path_parts = relative_path.parts

        # 解析路径信息
        # 期望格式: image_scene/image_sub_scene/filename.ext
        if len(path_parts) >= 2:
            image_scene = path_parts[0]
            image_sub_scene = path_parts[1] if len(path_parts) > 2 else "general"

            # 确定图片类型
            filename = image_path.stem.lower()
            if 'screenshot' in filename or image_scene.startswith('screenshot'):
                image_type = "screenshot"
            else:
                image_type = "photo"

            # 获取图片分辨率
            resolution = get_image_resolution(image_path)

            # 生成唯一ID
            unique_id = generate_image_id()
            image_id = f"{lang}_{image_scene}_{unique_id}"

            # 构建json记录，image_path 加上 lang 前缀
            record = {
                "lang": lang,
                "image_id": image_id,
                "image_path": f"{lang}/" + str(relative_path).replace('\\', '/'),  # 使用正斜杠，并加上 lang 前缀
                "image_type": image_type,
                "image_scene": image_scene,
                "image_sub_scene": image_sub_scene,
                "resolution": resolution,
                "collect_platform": "phone"
            }

            jsonl_records.append(record)
            print(f"Processed: {image_path.name}")

    # 写入jsonl文件
    output_path = Path(output_file)
    with open(output_path, 'w', encoding='utf-8') as f:
        for record in jsonl_records:
            f.write(json.dumps(record, ensure_ascii=False) + '\n')

    print(f"\n完成! 共处理 {len(jsonl_records)} 个图片文件")
    print(f"输出文件: {output_path}")

def rename_images_with_id(root_dir, jsonl_file):
    """
    将图片文件重命名为对应的 image_id，并更新 jsonl 文件中的 image_path

    Args:
        root_dir: 根目录路径
        jsonl_file: jsonl 文件路径
    """
    root_path = Path(root_dir)
    jsonl_path = Path(jsonl_file)

    # 读取 jsonl 文件
    records = []
    with open(jsonl_path, 'r', encoding='utf-8') as f:
        for line in f:
            records.append(json.loads(line.strip()))

    # 重命名图片并更新记录
    for record in records:
        # 去掉 image_path 中的 lang 前缀（如果存在）
        image_path_value = record['image_path']
        if image_path_value.startswith(f"{record['lang']}/"):
            image_path_value = image_path_value[len(f"{record['lang']}/"):]

        old_image_path = root_path / image_path_value
        image_id = record['image_id']

        # 检查文件是否存在
        if not old_image_path.exists():
            print(f"Warning: File not found: {old_image_path}")
            continue

        # 获取文件扩展名
        extension = old_image_path.suffix

        # 构建新的文件名（使用 image_id）
        new_filename = f"{image_id}{extension}"

        # 获取父目录
        parent_dir = old_image_path.parent
        new_image_path = parent_dir / new_filename

        # 重命名文件
        try:
            old_image_path.rename(new_image_path)
            print(f"Renamed: {old_image_path.name} -> {new_filename}")

            # 更新记录中的 image_path，保持 lang 前缀
            relative_new_path = new_image_path.relative_to(root_path)
            record['image_path'] = f"{record['lang']}/" + str(relative_new_path).replace('\\', '/')
        except Exception as e:
            print(f"Error renaming {old_image_path}: {e}")

    # 写回 jsonl 文件
    with open(jsonl_path, 'w', encoding='utf-8') as f:
        for record in records:
            f.write(json.dumps(record, ensure_ascii=False) + '\n')

    print(f"\n完成! 共处理 {len(records)} 个图片文件")
    print(f"更新的 jsonl 文件: {jsonl_path}")

def add_lang_prefix_to_path(jsonl_file):
    """
    在 jsonl 文件中所有 image_path 前面加上 lang 前缀

    Args:
        jsonl_file: jsonl 文件路径
    """
    jsonl_path = Path(jsonl_file)

    # 读取 jsonl 文件
    records = []
    with open(jsonl_path, 'r', encoding='utf-8') as f:
        for line in f:
            record = json.loads(line.strip())
            # 在 image_path 前面加上 lang 前缀（如果还没有的话）
            if not record['image_path'].startswith(f"{record['lang']}/"):
                record['image_path'] = f"{record['lang']}/{record['image_path']}"
            records.append(record)

    # 写回 jsonl 文件
    with open(jsonl_path, 'w', encoding='utf-8') as f:
        for record in records:
            f.write(json.dumps(record, ensure_ascii=False) + '\n')

    print(f"完成! 共更新 {len(records)} 条记录")
    print(f"更新的 jsonl 文件: {jsonl_path}")

if __name__ == "__main__":
    # 设置路径
    root_directory = r"C:\Users\admin\Desktop\多图片\pt"

    # 从路径中自动提取 lang 参数（路径的最后一部分）
    lang = Path(root_directory).name
    output_jsonl = str(Path(root_directory) / f"{lang}.jsonl")

    # 执行处理
    process_directory_to_jsonl(root_directory, output_jsonl, lang=lang)

    # 重命名图片文件并更新 jsonl
    rename_images_with_id(root_directory, output_jsonl)
