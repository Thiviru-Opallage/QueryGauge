from dataclasses import dataclass
from os import environ
from pathlib import Path


def read_flag(name: str, default: bool) -> bool:
    value = environ.get(name)
    if value is None:
        return default
    match value.strip().lower():
        case "true" | "1":
            return True
        case "false" | "0":
            return False
        case _:
            raise ValueError(f"{name} must be true or false")


@dataclass(frozen=True)
class Settings:
    database_path: Path = Path("querygauge.sqlite3")
    demo: bool = True
    lab_enabled: bool = True

    @classmethod
    def from_env(cls) -> "Settings":
        demo = read_flag("QUERYGAUGE_DEMO", default=True)
        return cls(
            database_path=Path(environ.get("QUERYGAUGE_DB_PATH", "querygauge.sqlite3")),
            demo=demo,
            lab_enabled=read_flag("QUERYGAUGE_LAB", default=demo),
        )
