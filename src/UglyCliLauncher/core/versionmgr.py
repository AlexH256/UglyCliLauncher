from . import Path, read_json, read_config, download_file, download_files
import asyncio

config = read_config()
root = Path(config['path']['root'])
versions_path = root / 'versions'
manifest_url = config['download']['version_manifest']

class Version :
    def __init__(self, version: str):
        self.version = version
        self.path = versions_path / self.version / f'{self.version}.json'
        self.data = read_json(self.path)

        self.client_url = self.data['downloads']['client']['url']
        self.client_path = versions_path / version / f'{self.version}.json'

        self.assetIndex_url = self.data['assetIndex']['url']
        self.assetIndex_id = self.data['assetIndex']['id']
        self.assetIndex_path = root / 'assets' / 'indexes' / f'{self.assetIndex_id}.json'
        self.assetIndex_copy = root / 'assets' / 'indexes' / f'{self.assetIndex_id}.json'

        self.get_libraries()
    
    def _download_need(self, want) :
        download_list = []
        for item in want :
            if not (item[0].exists() and item[0].is_file) :
                download_list.append(item)
        
        asyncio.run(download_files(download_list))
        
    def get_libraries(self) :
        self.lib_download_list = []
        self.lib_name_list = []
        self.native_list = []
        for item in self.data['libraries'] :
            element = item['downloads']['artifact']
            name = item['name']
            file = root / 'libraries' / str(element['path'])
            url = element['url']
            self.lib_download_list.append((file, url))
            self.lib_name_list.append(name)

            action = item['rules']['action']
            os = item['rules']['os']['name']
            if os == 'linux' and  ('x86' in name) and action == 'allow' :
                self.native_list.append(file)
    
    def download_libraries(self) :
        self._download_need(self.lib_download_list)

    def download_assestIndex(self) :
        download_file(self.assetIndex_path, self.assetIndex_url)
    
    def get_objects(self) :
        data = read_json(self.assetIndex_path)
        self.objects_download_list = []
        for item in data['objects'] :
            hashv = item['hash']
            file = root / 'assets' / 'objects' / hashv[:2] / hashv
            url = f'https://resources.download.minecraft.net/{hashv[:2]}/{hashv}'
            self.objects_download_list.append((file, url))

    def download_object(self) :
        self._download_need(self.objects_download_list)