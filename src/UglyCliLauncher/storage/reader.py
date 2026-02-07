from pathlib import Path
import configparser
import platformdirs
import json

config_dir = Path(platformdirs.user_config_dir("ucl"))
cache_dir = Path(platformdirs.user_cache_dir("ucl"))
home = Path.home()

def read_config() -> configparser.ConfigParser:
    conf_path = config_dir / "config.ini"
    conf = configparser.ConfigParser()
    if conf_path.exists() and conf_path.is_file():
        conf.read(conf_path)
    return conf


def read_json(file: Path):
    with open(file, "r", encoding="utf-8") as f:
        js = json.load(f)
    return js
