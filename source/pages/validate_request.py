import pandas as pd
import streamlit as st
from repositories.mongo_repository import MongoConnection
from streamlit_modal import Modal
from services.hitter import Hitter
from datetime import datetime
from helpers.tools import Functions
from models import emotes


def app():
    mongo_con = MongoConnection()
    func = Functions()
    datas = mongo_con.get_datas(conn=mongo_con.connect())
    df = pd.DataFrame([data for data in datas])
    st.set_page_config(
        layout="wide",
    )
    st.title(f"REQUESTS {emotes.JARUM}")

    modal_approve = Modal(key="approve_modal", title="Confirmation Approval")
    modal_decline = Modal(key="decline_modal", title="Confirmation Decline")

    # Function to handle the action button click

    def handle_button_approve(user, data):
        st.session_state.user = user
        st.session_state.show_modal_approve = True
        st.session_state.data = data

    # Initial state for the confirmation dialog
    if 'show_modal_approve' not in st.session_state:
        st.session_state.show_modal_approve = False
        st.session_state.user = None
        st.session_state.data = None

    def handle_button_decline(_id, data):
        st.session_state._id = _id
        st.session_state.show_modal_decline = True
        st.session_state.data = data

    if 'show_modal_decline' not in st.session_state:
        st.session_state.show_modal_decline = False
        st.session_state._id = None
        st.session_state.data = None

    cols = st.columns((2, 2, 4, 2, 2, 1.5, 3))
    headers = ["USERNAME", "TYPE REQUEST", "TABLE NAME", "DATABASE", "CREATED AT", "APPROVE", 'DECLINE']
    for col, header in zip(cols, headers):
        col.write(header)

    # Display the table with action buttons
    for index, row in df.iterrows():
        data = row.to_dict()
        table_name, database_name = func.get_database_info(data=data)

        col1, col2, col3, col4, col5, col6, col7 = st.columns([2, 2, 4, 2, 2, 1.5, 3])
        col1.write(data['requestorName'])
        col2.write(data['typeRequest'])
        col3.write(table_name)
        col4.write(database_name)
        col5.write(datetime.fromtimestamp(data['createdAt'] / 1000))
        # button approve
        if col6.button(emotes.APPROVE, key=index):
            handle_button_approve(data['requestorName'], data)
            modal_approve.open()
        # button decline
        if col7.button(emotes.DECLINE, key=data['_id']):
            handle_button_decline(data['_id'], data)
            modal_decline.open()

    # Show confirmation dialog using modal
    if st.session_state.show_modal_approve:
        data = st.session_state.data
        request_type = data.get('typeRequest')
        config = data.get('config')
        config.update({"id_requestor": data['_id']})
        table_name, database_name = func.get_database_info(data=data)
        created_at = data['createdAt']
        date_time = datetime.utcfromtimestamp(created_at / 1000)
        formatted_date = date_time.strftime('%Y-%m-%d %H:%M:%S')

        if modal_approve.is_open():
            with modal_approve.container():
                st.write(f"approve this request ?")
                review = {
                    "username": data['requestorName'],
                    "created_at": formatted_date,
                    "database_name": database_name,
                    "table_name": table_name
                }
                st.table(review)

                if request_type == 'upload-data':
                    with st.form(key='schema_database'):
                        schema = st.text_input(label='schema: default is public')
                        submit_button = st.form_submit_button(label='Submit')

                        if submit_button:
                            config.update({"pg_schema": schema})
                            print(f">>> schema set into {schema}")

                    st.write("document: ")
                    document = func.get_s3_file(
                        data.get('config', {}).get('s3Path'),
                        string_columns=data.get('config', {}).get('config', {}).get('data_type').get('STRING') if data.get('config', {}).get(
                            'config', {}).get('data_type').get('STRING') else '',
                        delimiter=data.get('config', {}).get('config', {}).get('delimiter') if data.get('config', {}).get(
                            'config', {}).get('delimiter') else ','
                    )
                    st.dataframe(document)
                st.write("Param Airflow: ")
                st.write(config)

                # button yes or no
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("Yes"):
                        hitter = Hitter()
                        is_airflow_hitted = hitter.hit_airflow(
                            doc_id=data['_id'],
                            doc_config=config,
                            request_type=data['typeRequest']
                        )
                        if is_airflow_hitted:
                            mongo_con.update_data(
                                conn=mongo_con.connect(),
                                data=data
                            )
                            st.success(f"request Approved !!")
                            st.session_state.show_modal_approve = False  # Reset the confirmation state

                with col2:
                    if st.button("No"):
                        st.write("approval cancelled !")
                        st.session_state.show_modal_approve = False  # Reset the confirmation state
                        modal_approve.close()

    if st.session_state.show_modal_decline:
        data = st.session_state.data
        request_type = data.get('typeRequest')
        config = data.get('config')
        config.update({"id_requestor": data['_id']})
        table_name, database_name = func.get_database_info(data=data)
        created_at = data['createdAt']
        date_time = datetime.utcfromtimestamp(created_at / 1000)
        formatted_date = date_time.strftime('%Y-%m-%d %H:%M:%S')

        if modal_decline.is_open():
            with modal_decline.container():
                st.write(f"decline this request ?")
                review = {
                    "username": data['requestorName'],
                    "created_at": formatted_date,
                    "database_name": database_name,
                    "table_name": table_name
                }
                st.table(review)

                if request_type == 'upload-data':
                    st.write("document: ")
                    document = func.get_s3_file(
                        data.get('config', {}).get('s3Path'),
                        string_columns=data.get('config', {}).get('config', {}).get('data_type').get('STRING') if data.get('config', {}).get(
                            'config', {}).get('data_type').get('STRING') else '',
                        delimiter=data.get('config', {}).get('config', {}).get('delimiter') if data.get('config', {}).get(
                            'config', {}).get('delimiter') else ','
                    )
                    st.dataframe(document)

                st.write("Param Airflow: ")
                st.write(config)

                # button yer or no
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("Yes"):
                        mongo_con.delete_data(conn=mongo_con.connect(), data=data)
                        st.success(f"request declined !!")
                        st.session_state.show_modal_decline = False  # Reset the confirmation state

                with col2:
                    if st.button("No"):
                        st.write("decline cancelled !!")
                        st.session_state.show_modal_decline = False  # Reset the confirmation state
                        modal_decline.close()


if __name__ == "__main__":
    app()
