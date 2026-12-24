from sqlalchemy import  create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from urllib.parse import quote_plus
from app.config import settings

dbname= settings.DB_NAME 
user= settings.DB_USER
password=settings.DB_PASSWORD
port = settings.DB_PORT
host = settings.HOST 


password = quote_plus(password)

# SQLALCHEMY_DB_URL = "postgresql://<username>:<password>@<ipaddress/hostname>/<database_name>" 


SQLALCHEMY_DB_URL = f"postgresql://{user}:{password}@{host}/{dbname}"

# # engine to connect the db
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

# ######## database connection without sqlalchemy or Base URL
# import time
# import psycopg
# from psycopg.rows import dict_row

# while True:
#     try:
#         conn = psycopg.connect(
#             dbname= os.getenv('dbname'), 
#             user=os.getenv("user"),
#             password=os.getenv("password"),
#             port = os.getenv("port"), 
#             host=os.getenv("host"), 
#             row_factory = dict_row
#         )

#         cursor = conn.cursor()
#         print("connections successfull")
#         break 
#     except Exception as err:
#         print("db Connection FAILD")
#         print('Error : ',err)
#         time.sleep(1)

# ######## helper functions

# def findPostbyId(id: int): 
#     cursor.execute(""" SELECT * FROM posts WHERE id = (%s) """,(id,))
#     d = cursor.fetchone()
#     return d 

# ######## routes


# ########### test the ORM connection 
# # @app.get('/sqlalchemy')
# # def get_data(db:session= Depends(get_db)):
# #     return {"status":"successful sqlalchemy" }

