from configparser import ConfigParser # чтобы разобрать текст из файла конфиг.ини и превратить в читаемый формат
from importlib.resources import files # помогает искать путь до нужного файла


class Config:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            settings = cls._read_ini()
            instance = super().__new__(cls)
            instance._settings = settings
            cls._instance = instance

        return cls._instance

    @staticmethod
    def _read_ini():
        config_file = files("src.main") / "resources" / "config.ini"
        settings = ConfigParser()

        with config_file.open("r", encoding="utf-8-sig") as file:
            settings.read_file(file)

        return settings

    @classmethod
    def fetch(cls, key: str):
        config = cls()
        return config._settings["api"][key]
