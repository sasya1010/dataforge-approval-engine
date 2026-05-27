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
        filter_request='migration-table'
    )
    df = pd.DataFrame([data for data in datas])
    st.title(f"MIGRATION AIRFLOW LOGS {emotes.LOGS}")

    # create header
    cols = st.columns((5, 3, 9, 3, 1.5, 2, 4))
    headers = ["ID", "USERNAME", "TABLE NAME", "CREATED AT", "START", "MIGRATION", "DONE"]
    for col, header in zip(cols, headers):
        col.write(header)

    # Display the table with action buttons
    for index, row in df.iterrows():
        data = row.to_dict()
        source = data.get('config').get('migration_table').get('source')
        dest = data.get('config').get('migration_table').get('dest')
        table_name = f"{source.get('schema')}.{source.get('table_name')}  {emotes.PANAH}  {dest.get('schema')}.{dest.get('table_name')}"
        dag_run_id = data.get('dag_run_id')
        requests_type = data.get('typeRequest')
        logs = hitter.get_task_logs(
            dag_run_id=dag_run_id,
            requests_type=requests_type
        )
        if logs:
            col1, col2, col3, col4, col5, col6, col7 = st.columns([5, 3, 9, 3, 1.5, 2, 4])
            col1.write(data['_id'])
            col2.write(data['requestorName'])
            col3.write(table_name)
            col4.write(datetime.fromtimestamp(data['createdAt'] / 1000))

            logs_data = logs.get('task_instances')
            for log in logs_data:
                if log['task_id'] == "start_progress":
                    col5.write(log['state'])
                if log['task_id'] == "run-engine-migration":
                    col6.write(log['state'])
                if log['task_id'] == "done_progress":
                    col7.write(log['state'])

if __name__ == "__main__":
    app()
