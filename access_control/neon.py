"""Load local Neon credentials without overriding the process environment."""
import os

from dotenv import load_dotenv
from psycopg.conninfo import conninfo_to_dict


def load_environment(base_dir):
    load_dotenv(base_dir / ".env.local", override=False)
    load_dotenv(base_dir / ".env", override=False)


def database_from_url(url):
    params = conninfo_to_dict(url)
    names = {"dbname": "NAME", "user": "USER", "password": "PASSWORD",
             "host": "HOST", "port": "PORT"}
    database = {"ENGINE": "django.db.backends.postgresql"}
    for source, target in names.items():
        if source in params:
            database[target] = params.pop(source)
    params.setdefault("sslmode", "require")
    params.setdefault("connect_timeout", "10")
    database["OPTIONS"] = params
    database["CONN_MAX_AGE"] = 0
    return database
