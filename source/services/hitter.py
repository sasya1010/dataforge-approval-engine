import requests

from config import config
from datetime import datetime, timezone


class Hitter:
    def __init__(self):
        # self.url = f"{config.URL_API}/{dag_id}/dagRuns"
        self.dag_types = {
            "upload-data": config.DAG_ID_UPLOAD,
            "migration-table": config.DAG_ID_MIGRATION,
            "upload-data-batch": config.DAG_ID_UPLOAD_BATCH,
            "ingest-shp": config.DAG_ID_SHP
        }
        self.__URL_API: str = "http://192.168.114.41:8080/api/v1/dags"
        self.__URL_API_V2: str = config.URL_API.replace("v1", "v2")
        self.__URL_TOKEN: str = "http://10.100.1.119:8080/auth/token"
        self.__USERNAME: str = "engine-de"
        self.__PASSWORD: str = "engineDEeBdesk@2025"

    def get_token(self): 

        response_token = requests.post(
            url=self.__URL_TOKEN,
            json={
                "username": self.__USERNAME,
                "password": self.__PASSWORD
            }
        )
        token = response_token.json()['access_token']
        return token

    def hit_airflow(self, doc_id, doc_config, request_type):

        data = {
            "dag_run_id": f"task-{datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%fZ')}",
            # "logical_date": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
        }

        if request_type == "upload-data":
            data["conf"] = doc_config
        elif request_type in ["migration-table", "upload-data-batch"]:
            data["conf"] = {"id_requestor": doc_id}
        elif request_type == "ingest-shp":
            data["conf"] = {"id_requestor": doc_id}
            
        response = requests.post(
            url=f"{self.__URL_API}/{self.dag_types[request_type]}/dagRuns",
            json=data,
            headers={
                'Content-Type': 'application/json'
            },
            auth=(self.__USERNAME, self.__PASSWORD)
        )
        if response.status_code == 200:
            return True
        print(response.text)
        return False

    def get_task_logs(self, dag_run_id, requests_type):

        headers = {
            'Content-Type': 'application/json'
        }
        response = requests.get(
            url=f'{self.__URL_API}/{self.dag_types[requests_type]}/dagRuns/{dag_run_id}/taskInstances',
            params={'limit': '100'},
            headers=headers,
            auth=(self.__USERNAME, self.__PASSWORD)
        )
        if response.status_code == 200:
            return response.json()
