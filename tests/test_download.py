from tests.test_multi_downloader import download_file
from pathlib import Path
import asyncio

li = [(Path('test/list.json'), 'https://piston-meta.mojang.com/mc/game/version_manifest.json'), (Path('test/list2.json'), 'https://piston-meta.mojang.com/mc/game/version_manifest.json')]

async def main() :
    out = await download_file(li, Path('/home/alex/urltestcache'))
    print(out)

asyncio.run(main())
print('done')