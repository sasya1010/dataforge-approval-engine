import pymongo
from pymongo import MongoClient, DESCENDING
from config import config


class MongoConnection:
    def __init__(self):
        pass

    def connect(self):
        client = pymongo.MongoClient(config.MONGO_URL)
        db = client[config.MONGO_DB]

        return db

    def get_datas(self, conn: MongoClient):
        coll = conn[config.MONGO_VIEW]
        datas = coll.find({
            "isAccepted": False
        }).sort("createdAt", DESCENDING)
        if datas:
            return datas

    def get_all_request(self, conn: MongoClient, filter_request):
        coll = conn[config.MONGO_VIEW]
        datas = coll.find({
            "typeRequest": filter_request
        }).sort("createdAt", DESCENDING).limit(10)
        if datas:
            return datas

    def update_data(self, conn: MongoClient, data: dict):
        coll = conn[config.MONGO_COLL]
        update_result = coll.update_many(
            {"_id": data['_id']},
            {
                "$set": {
                    "status": "accepted",
                    "isAccepted": True
                }
            }
        )
        print(f"accepted: {data}")

    def delete_data(self, conn: MongoClient, data):
        coll = conn[config.MONGO_COLL]
        update_result = coll.update_many(
            {"_id": data['_id']},
            {
                "$set": {
                    "status": "declined",
                    "isAccepted": True
                }
            }
        )
        print(f"refused: {data}")
