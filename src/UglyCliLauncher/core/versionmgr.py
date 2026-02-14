from pathlib import Path
from shutil import rmtree
from UglyCliLauncher.storage import *
from UglyCliLauncher.adapter import *
import asyncio

config = read_config()
root = Path(config["path"]["root"])
versions_path = root / "versions"


class Version:
    def __init__(self, version: str):
        self.version = version
        self.version_dir = versions_path / self.version
        self.json_path = versions_path / self.version / f"{self.version}.json"
        self.data = read_json(self.json_path)

        self.client_url = self.data["downloads"]["client"]["url"]
        self.client_path = versions_path / version / f"{self.version}.json"

        self.assetIndex_url = self.data["assetIndex"]["url"]
        self.assetIndex_id = self.data["assetIndex"]["id"]
        self.assetIndex_path = (
            root / "assets" / "indexes" / f"{self.assetIndex_id}.json"
        )
        self.assetIndex_copy = (
            root / "assets" / "indexes" / f"{self.assetIndex_id}.json"
        )

        self.get_libraries()

        logger.info(f"version: {self.version} 初始化完成")

    def _download_need(self, want):
        download_list = []
        for item in want:
            if not (item[0].exists() and item[0].is_file):
                download_list.append(item)

        result = asyncio.run(download_files(download_list))
        return result

    # ----------------------------------------------------------------------
    def get_libraries(self):
        self.lib_download_list = []
        self.lib_name_list = []
        self.native_list = []
        natives_str = ""
        for item in self.data["libraries"]:
            element = item["downloads"]["artifact"]
            name = item["name"]
            file = root / "libraries" / str(element["path"])
            url = element["url"]
            self.lib_download_list.append((file, url))
            self.lib_name_list.append(name)

            try:
                rule = item["rules"]
                action = rule[0]["action"]
                os = rule[0]["os"]["name"]
                if os == "linux" and action == "allow" and ("aarch" not in name):
                    self.native_list.append(file)
                    natives_str += "\n├─" + str(file)
            except KeyError:
                pass
        logger.info("natives文件读取完成" + natives_str)
        logger.info("库文件读取完成")

    def download_libraries(self):
        logger.info("开始下载库文件")
        result = self._download_need(self.lib_download_list)
        logger.info("库文件下载完成", result)

    def pick_natives(self):
        logger.info("正在清除缓存")
        rmtree(self.version_dir / "natives")
        logger.info("清除完成")
        logger.info("开始解压native文件")
        result = asyncio.run(
            extract_from_multiple_jars(
                "linux",
                self.native_list,
                self.version_dir / "natives",
                max_concurrent=12,
            )
        )
        logger.info("native文件解压完成", result)

    # ----------------------------------------------------------------------
    def download_assestIndex(self):
        logger.info("开始下载资源索引文件")
        result = download_file(self.assetIndex_path, self.assetIndex_url)
        logger.info("资源索引文件下载完成", result)

    def get_objects(self):
        data = read_json(self.assetIndex_path)
        self.objects_download_list = []
        for item in data["objects"]:
            hashv = item["hash"]
            file = root / "assets" / "objects" / hashv[:2] / hashv
            url = f"https://resources.download.minecraft.net/{hashv[:2]}/{hashv}"
            self.objects_download_list.append((file, url))
            logger.info("资源文件读取完成")

    def download_object(self):
        logger.info("开始下载资源文件")
        result = self._download_need(self.objects_download_list)
        logger.info("资源文件下载完成", result)

    # ----------------------------------------------------------------------
    def download_client(self):
        logger.info("开始下载客户端文件")
        result = download_file(self.client_path, self.client_url)
        logger.info("下载完成", result)
