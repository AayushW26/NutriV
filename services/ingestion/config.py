from dataclasses import dataclass
from os import getenv


@dataclass(frozen=True)
class IngestionConfig:
    mysql_host: str
    mysql_user: str
    mysql_password: str
    mysql_database: str
    mysql_port: int
    ifct_path: str
    indb_path: str
    off_base_url: str


def load_config() -> IngestionConfig:
    return IngestionConfig(
        mysql_host=getenv("NUTRICHECK_MYSQL_HOST", "localhost"),
        mysql_user=getenv("NUTRICHECK_MYSQL_USER", "root"),
        mysql_password=getenv("NUTRICHECK_MYSQL_PASSWORD", ""),
        mysql_database=getenv("NUTRICHECK_MYSQL_DATABASE", "nutricheck"),
        mysql_port=int(getenv("NUTRICHECK_MYSQL_PORT", "3306")),
        ifct_path=getenv("IFCT_PATH", ""),
        indb_path=getenv("INDB_PATH", ""),
        off_base_url=getenv("OFF_BASE_URL", "https://world.openfoodfacts.org"),
    )
