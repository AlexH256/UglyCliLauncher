import aiohttp, asyncio, time
from pathlib import Path

def check_dir(direc: Path) :
    return direc.exists() and direc.is_dir()

def check_file(file: Path) :
    return file.exists() and file.is_file()

async def sing_download(file: Path, url: str, session, max_retrise = 3) :
    # 下载文件
    for attempt in range(max_retrise) :
        try :
            async with session.get(url) as response :
                if response.status == 200 :
                    total_size = int(response.headers.get('content-length'))
                    downloaded = 0
                    with open(file, 'wb') as f :
                        async for chunk in response.content.iter_chunked(1024 * 1024) :
                            f.write(chunk)
                            downloaded += len(chunk)
                            print(downloaded, end = '\r')
            return True
        except Exception as e :
            if attempt < max_retrise :
                time.sleep(2 ** attempt)
            else :
                return False

async def download_file(download_list: list, cache: Path, max_connect = 16, timeout = 25) :
    cache.mkdir(parents = True, exist_ok = True)

    connector = aiohttp.TCPConnector(limit = max_connect)
    async with aiohttp.ClientSession(connector = connector) as session :
        task_list = []
        for item in download_list :
            file = item[0]
            url = item[1]
            filename = file.name

            print(cache / filename)

            task = asyncio.create_task(
                sing_download(cache / filename, url, session)
            )
            task_list.append(task)
        
        results = asyncio.gather(*task_list)

        return results