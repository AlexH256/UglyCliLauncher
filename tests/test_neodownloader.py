from UglyCliLauncher.utils.downloader import download_file
from pathlib import Path

download_file(Path('/home/alex/test.deb'), 'https://vscode.download.prss.microsoft.com/dbazure/download/stable/c9d77990917f3102ada88be140d28b038d1dd7c7/code_1.108.2-1769004815_amd64.deb', Path('/home/alex/cache'))