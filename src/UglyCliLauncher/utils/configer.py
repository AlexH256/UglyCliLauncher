import configparser
import platformdirs
from pathlib import Path

config_dir = Path(platformdirs.user_config_dir("ucl"))
cache_dir = Path(platformdirs.user_cache_dir("ucl"))
home = Path.home()


def read_config():
    conf_path = config_dir / "config.ini"
    conf = configparser.ConfigParser()
    if conf_path.exists() and conf_path.is_file():
        conf.read(conf_path)
    return conf
