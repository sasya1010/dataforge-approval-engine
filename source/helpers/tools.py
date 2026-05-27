from datetime import datetime
from config import config
import pandas as pd
from io import BytesIO
import traceback
import polars as pl
import s3fs
import numpy as np
from typing import Dict, Optional
from loguru import logger
from models import emotes


class Functions:
    def __init__(self):
        pass

    def convert_iso(self, value):
        # "2024-06-11T10:38:07.709176+00:00"
        original_datetime = value
        parsed_datetime = datetime.fromisoformat(original_datetime)
        new_datetime = parsed_datetime.strftime('%Y-%m-%d 00:00:00')
        return new_datetime

    def get_config(self, data: dict):
        pass

    def get_database_info(self, data:dict):
        request_type = data['typeRequest']
        if request_type == 'upload-data':
            table_name = data.get('config', {}).get('table_name')
            database_name = data.get('config', {}).get('pg_database_name')
        elif request_type == 'migration-table':
            source = data.get('config').get('migration_table').get('source')
            source_conn = source.get('connection')
            dest = data.get('config').get('migration_table').get('dest')
            dest_conn = dest.get('connection')
            table_name = f"{source.get('schema')}.{source.get('table_name')}  {emotes.PANAH}  {dest.get('schema')}.{dest.get('table_name')}"
            database_name = f"{source_conn.get('database_name')} {emotes.PANAH} {dest_conn.get('database_name')}"
        elif request_type == "upload-data-batch":
            table_name = data.get('config').get('table_name')
            database_name = data.get('config').get('database_name')
        elif request_type == "ingest-shp":
            table_name = data.get('config').get('table_name')
            database_name = data.get('config').get('database_name')

        return table_name, database_name
    
    def parse_list(self, string_columns: str) -> Dict[str, pl.datatypes.DataType]:
        """
        Ubah input 'col1,col2,col3' ‑> {'col1': pl.Utf8, ...}.

        Kalau ada spasi berlebih atau kolom kosong akan dibuang.
        """
        cols = [c.strip() for c in string_columns.split(",") if c.strip()]
        return {c: pl.Utf8 for c in cols}

    def get_s3_file(self, s3_path: str, string_columns: Optional[str] = None, delimiter: str = ",", n_rows_preview: int = 5,) -> pl.DataFrame:
        try:
            client_kwargs = {
                "key": config.KEY_S3,
                "secret": config.SECRET_S3,
                "endpoint_url": config.ENDPOINT_URL_S3,
            }
            s3 = s3fs.S3FileSystem(**client_kwargs)

            dtype = (
                self.parse_list(string_columns) if string_columns else None
            )
            logger.info("schema_overrides: %s", dtype)
            with s3.open(s3_path, "rb") as f:
                file_bytes = BytesIO(f.read())

            if s3_path.lower().endswith((".xlsx", ".xls")):
                df = pl.read_excel(
                    file_bytes, schema_overrides=dtype, raise_if_empty=False
                )
            elif s3_path.lower().endswith(".csv"):
                df = pl.read_csv(
                    file_bytes, separator=delimiter, schema_overrides=dtype, raise_if_empty=False
                )
            elif s3_path.lower().endswith(".json"):
                df = pl.read_json(file_bytes)
                if dtype:
                    df = df.with_columns(
                        [pl.col(col).cast(pl.Utf8) for col in dtype.keys()]
                    )
            else:
                raise ValueError(f"Unsupported file extension in {s3_path}")

            return df.head(n_rows_preview)

        except Exception as e:
            logger.error(f"Error while reading {s3_path}: {e}")
            logger.error(traceback.format_exc())
            raise  

if __name__ == '__main__':
    Functions().get_s3_file("s3://de-research/de-request/test/Alfa Pambudi/test_alfa_hehe.xlsx")


