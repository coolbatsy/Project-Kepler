import os
from urllib.parse import urlparse, parse_qs
import pymysql
import pymysql.cursors

_schema_initialized = False

USERS_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS users (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  username VARCHAR(32) NOT NULL,
  username_lower VARCHAR(32) NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  avatar VARCHAR(64) NOT NULL DEFAULT 'avatar-01.jpg',
  bio VARCHAR(160) NULL DEFAULT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  last_login_at TIMESTAMP NULL DEFAULT NULL,
  PRIMARY KEY (id),
  UNIQUE KEY uq_users_username_lower (username_lower)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
"""


def get_mysql_config():
    """Parses MySQL connection settings from MYSQL_URL or individual MYSQL_* env vars."""
    mysql_url = os.environ.get("MYSQL_URL", "").strip()
    if mysql_url:
        parsed = urlparse(mysql_url)
        query = parse_qs(parsed.query)
        ssl_mode = (query.get("ssl-mode", [""])[0] or query.get("ssl", [""])[0]).lower()
        use_ssl = ssl_mode not in ("disabled", "false", "0")
        return {
            "host": parsed.hostname,
            "port": parsed.port or 3306,
            "user": parsed.username,
            "password": parsed.password or "",
            "database": parsed.path.lstrip("/") if parsed.path else "kepler_db",
            "use_ssl": use_ssl,
        }

    host = os.environ.get("MYSQL_HOST", "").strip()
    user = os.environ.get("MYSQL_USER", "").strip()
    database = os.environ.get("MYSQL_DATABASE", "").strip()
    if not (host and user and database):
        return None

    port_raw = os.environ.get("MYSQL_PORT", "3306").strip()
    ssl_env = os.environ.get("MYSQL_SSL", "true").strip().lower()
    use_ssl = ssl_env not in ("false", "0", "no", "disabled")
    return {
        "host": host,
        "port": int(port_raw) if port_raw.isdigit() else 3306,
        "user": user,
        "password": os.environ.get("MYSQL_PASSWORD", ""),
        "database": database,
        "use_ssl": use_ssl,
    }


def is_db_configured():
    return get_mysql_config() is not None


def get_connection():
    """Opens a PyMySQL connection and ensures the users table exists."""
    global _schema_initialized
    cfg = get_mysql_config()
    if not cfg:
        raise RuntimeError(
            "MySQL database is not configured. Set MYSQL_URL or MYSQL_HOST, MYSQL_USER, MYSQL_PASSWORD, and MYSQL_DATABASE."
        )

    connect_kwargs = {
        "host": cfg["host"],
        "port": cfg["port"],
        "user": cfg["user"],
        "password": cfg["password"],
        "database": cfg["database"],
        "charset": "utf8mb4",
        "cursorclass": pymysql.cursors.DictCursor,
        "autocommit": True,
        "connect_timeout": 6,
        "read_timeout": 10,
        "write_timeout": 10,
    }

    if cfg["use_ssl"]:
        ssl_ca = os.environ.get("MYSQL_SSL_CA", "").strip()
        if ssl_ca and os.path.exists(ssl_ca):
            connect_kwargs["ssl"] = {"ca": ssl_ca}
        else:
            connect_kwargs["ssl"] = {"ssl": {}}

    conn = pymysql.connect(**connect_kwargs)
    if not _schema_initialized:
        with conn.cursor() as cur:
            cur.execute(USERS_TABLE_SQL)
        _schema_initialized = True
    return conn
