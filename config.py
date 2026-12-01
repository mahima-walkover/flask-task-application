
import os
from dotenv import load_dotenv
from sqlalchemy import URL

load_dotenv()


class Config:

    SECRET_KEY = os.getenv("SECRET_KEY")

    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()

    SQLALCHEMY_DATABASE_URI = URL.create(
        drivername="mysql+pymysql",
        username=os.getenv("DB_USERNAME"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", 3306)),
        database=os.getenv("DB_NAME")
    )

    SQLALCHEMY_ENGINE_OPTIONS = {"hide_parameters": True}

    SQLALCHEMY_TRACK_MODIFICATIONS = False
