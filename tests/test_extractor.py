import asyncio
import tempfile
import zipfile
from pathlib import Path
from UglyCliLauncher.storage.extractor import (
    extract_leaf_files_from_jar,
    extract_from_multiple_jars,
)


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


def test_concurrent_extraction():
    """测试并发提取多个JAR文件"""

    async def _test_extract_from_multiple_jars():
        # 创建临时目录
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            # 创建三个模拟的JAR文件
            jar_paths = []
            for i in range(3):
                jar_path = tmp_path / f"test{i}.jar"
                with zipfile.ZipFile(jar_path, "w") as jar:
                    # 每个JAR有不同的文件
                    jar.writestr(
                        f"assets/textures/block/stone{i}.png",
                        f"stone data {i}".encode(),
                    )
                    jar.writestr(
                        f"assets/textures/item/diamond{i}.png",
                        f"diamond data {i}".encode(),
                    )
                    jar.writestr("META-INF/MANIFEST.MF", b"manifest")
                jar_paths.append(jar_path)

            # 创建输出目录
            output_dir = tmp_path / "output"

            # 测试并发提取
            results = await extract_from_multiple_jars(
                "assets", jar_paths, output_dir, max_concurrent=2
            )

            # 验证结果
            assert len(results) == 3
            for i, (success, total) in enumerate(results):
                assert success == 2  # 每个JAR应该成功提取2个文件
                assert total == 2

            # 验证文件都存在
            for i in range(3):
                assert (output_dir / f"stone{i}.png").exists()
                assert (output_dir / f"diamond{i}.png").exists()
                assert not (output_dir / "MANIFEST.MF").exists()

    asyncio.run(_test_extract_from_multiple_jars())


if __name__ == "__main__":
    test_extract_leaf_files_from_jar()
    test_concurrent_extraction()
