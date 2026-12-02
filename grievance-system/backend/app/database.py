from pymongo import MongoClient
import os
from dotenv import load_dotenv

load_dotenv()

client = MongoClient(os.getenv("MONGO_URI"))
db = client["grievance_system"]

citizens_collection = db["citizens"]
admins_collection = db["admins"]
grievances_collection = db["grievances"]