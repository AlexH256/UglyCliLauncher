from UglyCliLauncher.storage.extractor import extract_from_multiple_jars, Path
import asyncio

paths = [
    Path('/home/alex/test/1.jar'),
    Path('/home/alex/test/2.jar'),
    Path('/home/alex/test/3.jar'),
    Path('/home/alex/test/4.jar')
]
results = asyncio.run(extract_from_multiple_jars('linux',
                                                 paths,
                                                 Path('/home/alex/test/out'),
                                                ))