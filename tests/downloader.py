import requests, asyncio, time
from pathlib import Path

def check_dir(direc: Path) :
    return direc.exists() and direc.is_dir()

def check_file(file: Path) :
    return file.exists() and file.is_file()

def download(path: Path, url: str, max_retrise = 3, timeout = 20) :
    # 下载文件
    for attempt in range(max_retrise) :
        try :
            response = requests.get(
                url,
                stream=True,
                timeout=timeout
            )
            response.raise_for_status()

            with open(path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
            
            return True
        except requests.exceptions.RequestException as e :
            if attempt < max_retrise :
                time.sleep(2 ** attempt)
            else :
                return False

def download_file(file: Path, url: str, cache: Path) :
    download(file, url)
    if not check_dir(cache) :
        cache.mkdir(parents=True)