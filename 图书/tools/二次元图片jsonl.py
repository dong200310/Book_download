import json
import random
import string
import tarfile
from pathlib import Path
from PIL import Image

def generate_image_id(length=20):
    """
    生成唯一的图片ID
    第一位必须是大小写字母，其余可以是数字和字母

    Args:
        length: ID长度，默认20

    Returns:
        生成的图片ID
    """
    # 第一位：字母
    first_char = random.choice(string.ascii_letters)

    # 其余位：字母和数字
    remaining_chars = ''.join(random.choices(string.ascii_letters + string.digits, k=length - 1))

    return first_char + remaining_chars

def get_image_resolution(image_path):
    """获取图片分辨率"""
    try:
        with Image.open(image_path) as img:
            width, height = img.size
            return f"{width}x{height}"
    except Exception as e:
        print(f"Warning: Could not get resolution for {image_path}: {e}")
        return "unknown"

def process_anime_directory(root_dir):
    """
    处理二次元图片目录，为每张图片生成同名的JSON文件

    目录结构预期：
    二次元/
    ├── 2D角色/
    │   ├── 坂田银时/
    │   │   ├── image1.jpg
    │   │   └── image2.png
    ├── 3D角色/
    └── Coser/

    处理后：
    二次元/
    ├── 2D角色/
    │   ├── 坂田银时/
    │   │   ├── 0.jpg
    │   │   ├── 0.json
    │   │   ├── 1.jpg
    │   │   └── 1.json

    Args:
        root_dir: 根目录路径
    """
    root_path = Path(root_dir)

    # 支持的图片格式
    image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.webp'}

    # 按分类组织图片
    # 结构: {category_level_0: {category_level_1: [image_paths]}}
    category_dict = {}

    # 遍历所有文件
    for image_path in root_path.rglob('*'):
        # 只处理图片文件
        if image_path.suffix.lower() not in image_extensions:
            continue

        # 获取相对路径
        relative_path = image_path.relative_to(root_path)
        path_parts = relative_path.parts

        # 解析路径信息
        # 期望格式: category_level_0/category_level_1/filename.ext
        if len(path_parts) >= 2:
            category_level_0 = path_parts[0]  # 2D角色/3D角色/Coser
            category_level_1 = path_parts[1]  # 角色名称

            # 初始化字典结构
            if category_level_0 not in category_dict:
                category_dict[category_level_0] = {}
            if category_level_1 not in category_dict[category_level_0]:
                category_dict[category_level_0][category_level_1] = []

            category_dict[category_level_0][category_level_1].append(image_path)

    # 处理每个分类
    for category_level_0, characters in category_dict.items():
        print(f"\n处理分类: {category_level_0}")

        # 统计每个分类的图片数量
        total_images = sum(len(images) for images in characters.values())
        print(f"总图片数: {total_images}")

        # 为每个角色处理图片
        for category_level_1, image_paths in characters.items():
            print(f"  角色: {category_level_1}, 图片数: {len(image_paths)}")

            # 从0开始编号
            for idx, image_path in enumerate(image_paths):
                # 生成唯一ID
                image_id = generate_image_id(length=20)

                # 获取图片分辨率
                resolution = get_image_resolution(image_path)

                # 构建JSON数据（caption直接使用category_level_1的内容）
                json_data = {
                    "image_id": image_id,
                    "category_level_0": category_level_0,
                    "category_level_1": category_level_1,
                    "category_level_2": "",
                    "caption": category_level_1,
                    "resolution": resolution
                }

                # 新的文件名（从0开始）
                new_filename = str(idx)
                extension = image_path.suffix

                # 新的图片路径
                new_image_path = image_path.parent / f"{new_filename}{extension}"

                # JSON文件路径
                json_path = image_path.parent / f"{new_filename}.json"

                # 重命名图片（如果需要）
                if image_path != new_image_path:
                    try:
                        image_path.rename(new_image_path)
                        print(f"    重命名: {image_path.name} -> {new_image_path.name}")
                    except Exception as e:
                        print(f"    警告: 无法重命名 {image_path.name}: {e}")
                        new_image_path = image_path

                # 写入JSON文件
                with open(json_path, 'w', encoding='utf-8') as f:
                    json.dump(json_data, f, ensure_ascii=False, indent=2)

                print(f"    生成: {new_image_path.name} + {json_path.name}")

    print(f"\n完成! 所有JSON文件已生成")

def create_tar_packages(root_dir):
    """
    按照category_level_0分类创建tar包

    Args:
        root_dir: 根目录路径
    """
    root_path = Path(root_dir)

    # 分类目录
    category_dirs = {
        "2D角色": "2D_character",
        "3D角色": "3D_character",
        "Coser": "coser"
    }

    for category_cn, category_en in category_dirs.items():
        category_path = root_path / category_cn

        if not category_path.exists():
            print(f"警告: 分类目录不存在: {category_path}")
            continue

        # tar文件名
        tar_filename = root_path / f"{category_en}.tar"

        # 创建tar文件
        with tarfile.open(tar_filename, "w") as tar:
            for item in category_path.rglob('*'):
                if item.is_file():
                    # 添加文件到tar，使用相对路径
                    arcname = item.relative_to(category_path)
                    tar.add(item, arcname=arcname)
                    print(f"  添加到tar: {arcname}")

        print(f"创建tar包: {tar_filename}")

    print(f"\n完成! 所有tar包已创建")

if __name__ == "__main__":
    # 设置路径
    root_directory = r"C:\Users\admin\Desktop\二次元"

    # 执行处理：为每张图片生成同名JSON文件
    process_anime_directory(root_directory)

    # 如果需要创建tar包，取消下面的注释
    # create_tar_packages(root_directory)
