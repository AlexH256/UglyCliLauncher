from UglyCliLauncher.adapter import *
from UglyCliLauncher.storage import *
import asyncio

config = read_config()
root = Path(config['path']['root'])
versions_path = root / 'versions'
manifest_url = config['download']['version_manifest']

def sync() :
    # 同步版本清单
    result = download_file(
        root / 'manifest' / 'version_manifest.json',
        manifest_url
    )
    if result :
        print('success')
    else :
        print('fail')

def list_available(type) :
    # 列出可下载版本
    show = []
    data = read_json(root / 'manifest' / 'version_manifest.json')

    if type == 'all' :
        for ver in data['versions'] :
            show.append('{:<25} {:<15}'.format(ver['id'], ver['type']))

    else :
        for ver in data['versions'] :
            if type == ver['type'] :
                show.append('{:<25} {:<15}'.format(ver['id'], ver['type']))

    if len(show) == 0 :
        print(f'cannot find: {type}')
    else :
        print("{:<25} {:<15}".format('version name', 'type'))
        print("-" * 40)
        for line in show :
            print(line)

def install_json(version) :
    data = read_json(root / 'manifest' / 'version_manifest.json')

    url = None
    for item in data['versions'] :
        if item['id'] == version :
            url = item['url']
            break
    
    if url is not None :
        out = download_file(versions_path / version / f'{version}.json',
                               url
        )
        result = (out, 'from_download')
    else :
        result = (False, 'not_found')
    
    return result

def install_jar(version) :
    data = read_json(versions_path / version / f'{version}.json')
    file = versions_path / version / f'{version}.jar'

    result = download_file(file, data['downloads']['client']['url'])

    return result

def install_lib(version) :
    data = read_json(versions_path / version / f'{version}.json')
    
    download_list = []
    name_list = []
    for item in data['libraries'] :
        element = item['downloads']['artifact']
        name = item['name']
        file = root / 'libraries' / str(element['path'])
        url = element['url']
        if not (file.exists() and file.is_file) :
            download_list.append((file, url))
    
    asyncio.run(download_files(download_list))