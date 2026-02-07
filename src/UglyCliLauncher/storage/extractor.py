import zipfile
from pathlib import Path
from typing import Tuple


def extract_leaf_files_from_jar(
    folder_name: str,
    jar_path: Path,
    output_dir: Path,
) -> Tuple[int, int]:
    """
    从JAR文件中提取指定文件夹下的所有叶子文件到输出目录。

    Args:
        folder_name: JAR内要提取的文件夹路径（例如 'assets' 或 'META-INF'）
        jar_path: JAR文件路径
        output_dir: 输出目录路径

    Returns:
        (成功提取的文件数, 总发现的文件数)
    """
    if not jar_path.exists():
        print(f"错误: JAR文件不存在 - {jar_path}")
        return (0, 0)

    if not jar_path.is_file():
        print(f"错误: 路径不是文件 - {jar_path}")
        return (0, 0)

    # 验证folder_name
    if not folder_name or folder_name.strip() == "":
        print("错误: 文件夹名不能为空")
        return (0, 0)

    # 规范化folder_name：去除开头的斜杠，确保以斜杠结尾
    folder_name = folder_name.lstrip("/")
    if not folder_name.endswith("/"):
        folder_name = folder_name + "/"

    output_dir.mkdir(parents=True, exist_ok=True)

    total_files = 0
    extracted_files = 0

    try:
        with zipfile.ZipFile(jar_path, "r") as jar:
            for member in jar.namelist():
                # 检查是否在目标文件夹下
                if not member.startswith(folder_name):
                    continue

                # 跳过目录条目
                if member.endswith("/"):
                    continue

                total_files += 1

                # 获取文件名（扁平化）
                filename = Path(member).name
                if not filename:  # 空文件名，跳过
                    continue

                target_path = output_dir / filename

                # 跳过已存在的文件
                if target_path.exists():
                    print(f"跳过已存在文件: {filename}")
                    continue

                # 提取文件内容
                try:
                    data = jar.read(member)
                    target_path.write_bytes(data)
                    extracted_files += 1
                    print(f"提取成功: {filename}")
                except Exception as e:
                    print(f"提取失败 {filename}: {e}")

    except zipfile.BadZipFile:
        print(f"错误: 无效的ZIP/JAR文件 - {jar_path}")
        return (0, total_files)
    except Exception as e:
        print(f"处理JAR文件时出错 {jar_path}: {e}")
        return (extracted_files, total_files)

    print(f"完成: 成功提取 {extracted_files}/{total_files} 个文件到 {output_dir}")
    return (extracted_files, total_files)
