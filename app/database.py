from sqlalchemy import  create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv
import os 
from urllib.parse import quote_plus

load_dotenv()

dbname= os.getenv('dbname') 
user=os.getenv("user")
password=os.getenv("password")
port = os.getenv("port")
host=os.getenv("host")


password = quote_plus(password)

# SQLALCHEMY_DB_URL = "postgresql://<username>:<password>@<ipaddress/hostname>/<database_name>" 


SQLALCHEMY_DB_URL = f"postgresql://{user}:{password}@{host}/{dbname}"

# engine to connect the db
engine = create_engine(url=SQLALCHEMY_DB_URL)

# for each session in a db 
SessionLocal = sessionmaker(autoflush=False, bind=engine) 

# base class 

Base = declarative_base()

#dependency for the endpoints

def get_db():
    db = SessionLocal()
    try:
        yield db 
    finally:
        db.close()