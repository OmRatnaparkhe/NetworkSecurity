import os
import sys
import json
import certifi # Used to make secure http connections
import pandas as pd
import pymongo
from networksecurity.exception.exception import NetworkSecurityException
from networksecurity.logging.logger import logging
from dotenv import load_dotenv
load_dotenv()

url = os.getenv('MONGO_URI')

ca = certifi.where()

class NetworkDataExtract():
    def __init__(self):
        try:
            pass
        except Exception as e:
            raise NetworkSecurityException(e,sys)
        
    def csv_to_json_converter(self,filepath:str):
        try:
            data=pd.read_csv(filepath)
            data.reset_index(drop=True,inplace=True)
            records=list(json.loads(data.T.to_json()).values())
            logging.info("CSV to JSON conversion done!")
            return records
        except Exception as e:
            raise NetworkSecurityException(e,sys)
        
    def insert_data_mongodb(self,records,database,collection):
        try:
            self.database = database
            self.collection = collection
            self.records = records
            
            self.mongo_client = pymongo.MongoClient(url)
            self.database = self.mongo_client[self.database]
            
            self.collection = self.database[self.collection]
            self.collection.insert_many(self.records)
            logging.info("Data is inserted into MongoDB cluster")
            return (len(self.records))
        except Exception as e:
            raise NetworkSecurityException(e,sys)
        
        
if __name__=="__main__":
    FILE_PATH="NETWORK_DATA/phisingData.csv"
    DATABASE="OmRatnaparkhe"
    COLLECTION="NetworkSecurity"
    networkobj = NetworkDataExtract()
    records = networkobj.csv_to_json_converter(filepath=FILE_PATH)
    no_of_records = networkobj.insert_data_mongodb(records=records,database=DATABASE,collection=COLLECTION)
    print(no_of_records)