import pandas as pd
import streamlit as st
from repositories.mongo_repository import MongoConnection
from services.hitter import Hitter
from config import config
from datetime import datetime
from helpers.tools import Functions
from models import emotes


def app():
    functions = Functions()
    hitter = Hitter()

    mongo_con = MongoConnection()
    datas = mongo_con.get_all_request(
        conn=mongo_con.connect(),
        filter_request="upload-data"
    )
    df = pd.DataFrame([data for data in datas])
    st.title(f"UPLOAD AIRFLOW LOGS {emotes.LOGS}")

    # create header
    cols = st.columns((3.5, 2, 5, 2, 1.2, 1.5, 1, 2))
    headers = ["ID", "USERNAME", "TABLE NAME", "CREATED AT", "VALIDATE", "STRUCTURED", "LOAD", "UNSTRUCTURED"]
    for col, header in zip(cols, headers):
        col.write(header)

    # Display the table with action buttons
    for index, row in df.iterrows():
        data = row.to_dict()
        dag_run_id = data.get('dag_run_id')
        requests_type = data.get('typeRequest')
        logs = hitter.get_task_logs(
            dag_run_id=dag_run_id,
            requests_type=requests_type
        )
        if logs:
            col1, col2, col3, col4, col5, col6, col7, col8 = st.columns([3.5, 2, 5, 2, 1.2, 1.5, 1, 2])
            col1.write(data['_id'])
            col2.write(data['requestorName'])
            col3.write(data.get('config').get('table_name'))
            col4.write(datetime.fromtimestamp(data['createdAt'] / 1000))

            logs_data = logs.get('task_instances')
            for log in logs_data:
                if log['task_id'] == "validate":
                    col5.write(log['state'])
                if log['task_id'] == "is_structured":
                    col6.write(log['state'])
                if log['task_id'] == "load":
                    col7.write(log['state'])
                if log['task_id'] == "is_unstructured":
                    col8.write(log['state'])


if __name__ == "__main__":
    app()
