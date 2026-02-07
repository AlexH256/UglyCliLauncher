import tempfile
import zipfile
from pathlib import Path
from UglyCliLauncher.storage.extractor import extract_leaf_files_from_jar


def test_extract_leaf_files_from_jar():
    # 创建临时目录
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)

        # 创建一个模拟的JAR文件
        jar_path = tmp_path / "test.jar"
        with zipfile.ZipFile(jar_path, "w") as jar:
            # 添加一些文件到 assets/ 文件夹
            jar.writestr("assets/textures/block/stone.png", b"stone data")
            jar.writestr("assets/textures/item/diamond.png", b"diamond data")
            jar.writestr("assets/sounds/ambient/cave.ogg", b"cave sound")
            jar.writestr("META-INF/MANIFEST.MF", b"manifest")
            jar.writestr("README.txt", b"readme")

        # 创建输出目录
        output_dir = tmp_path / "output"

        # 测试提取 assets/ 文件夹
        extracted, total = extract_leaf_files_from_jar("assets", jar_path, output_dir)

        # 验证结果
        assert extracted == 3
        assert total == 3
        assert (output_dir / "stone.png").exists()
        assert (output_dir / "diamond.png").exists()
        assert (output_dir / "cave.ogg").exists()
        assert not (output_dir / "MANIFEST.MF").exists()
        assert not (output_dir / "README.txt").exists()

        # 测试跳过已存在文件
        extracted2, total2 = extract_leaf_files_from_jar("assets", jar_path, output_dir)
        assert extracted2 == 0  # 所有文件都已存在，应该跳过
        assert total2 == 3

        print("所有测试通过")


if __name__ == "__main__":
    test_extract_leaf_files_from_jar()
