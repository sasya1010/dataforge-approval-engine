from pydantic_settings import BaseSettings, SettingsConfigDict


class BaseConfig(BaseSettings):
    MONGO_URL: str
    MONGO_DB: str
    MONGO_VIEW: str
    MONGO_COLL: str
    URL_API: str
    DAG_ID_ELASTIC: str
    DAG_ID_POSTGRE: str
    DAG_ID_UPLOAD: str
    DAG_ID_MIGRATION: str
    DAG_ID_UPLOAD_BATCH: str
    DAG_ID_SHP: str
    DAG_USERNAME: str
    DAG_PASSWORD: str
    KEY_S3: str
    SECRET_S3: str
    ENDPOINT_URL_S3: str

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra='ignore'
    )
