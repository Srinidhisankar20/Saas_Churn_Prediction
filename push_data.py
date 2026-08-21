import os
import sys
import json
import certifi
import pandas as pd
import numpy as np
import pymongo
from CustomerChurnPrediction.exception.exception import CustomerChurnException
from CustomerChurnPrediction.logging.logger import logging
from dotenv import load_dotenv
load_dotenv()

MONGO_DB_URL = os.getenv("MONGO_DB_URL")

ca = certifi.where() 

class ChurnDataExtract():
    def __init__(self):
        try:
            pass
        except Exception as e:
            raise CustomerChurnException(e, sys)
    def cv_to_json_convertor(self,file_path):
        try:
            data = pd.read_csv(file_path)
            data.reset_index(drop=True, inplace=True)
            records = list(json.loads(data.to_json(orient="records")))
            return records
        except Exception as e:
            raise CustomerChurnException(e, sys)
    def insert_data_into_mongodb(self, records, database, collection):
        try:
            self.mongo_client = pymongo.MongoClient(
                MONGO_DB_URL,
                tlsCAFile=certifi.where(),
                serverSelectionTimeoutMS=10000
            )

            self.mongo_client.admin.command("ping")
            print("MongoDB connection successful")

            self.database = self.mongo_client[database]
            self.collection = self.database[collection]

            batch_size = 500

            for i in range(0, len(records), batch_size):
                batch = records[i:i + batch_size]
                self.collection.insert_many(batch)
                print(f"Inserted {i + len(batch)} records")

            return len(records)


        except Exception as e:
            raise CustomerChurnException(e, sys)
if __name__ == "__main__":
    FILE_PATH = os.path.join("Customerdata", "SaaS_customer_data.csv")
    DATABASE = "CustomerChurnPrediction"
    COLLECTION = "CustomerChurnPredictionData"
    churn_data_extract = ChurnDataExtract()
    records = churn_data_extract.cv_to_json_convertor(file_path = FILE_PATH)
    no_of_records = churn_data_extract.insert_data_into_mongodb(records=records,database=DATABASE,collection=COLLECTION)
    print(f"Number of records inserted: {no_of_records}")
