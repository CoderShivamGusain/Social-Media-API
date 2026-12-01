from fastapi import FastAPI
import time
import psycopg
from psycopg.rows import dict_row
from dotenv  import load_dotenv
import os 
from .database import Base, engine
from .routes import post, user , auth

## Creating Tables in the DB 
Base.metadata.create_all(bind= engine)


## creating fastapi instance 

app = FastAPI()
app.include_router(post.router)
app.include_router(user.router)
app.include_router(auth.router)

######## database connection without sqlalchemy or Base URL
load_dotenv()

while True:
    try:
        conn = psycopg.connect(
            dbname= os.getenv('dbname'), 
            user=os.getenv("user"),
            password=os.getenv("password"),
            port = os.getenv("port"), 
            host=os.getenv("host"), 
            row_factory = dict_row
        )

        cursor = conn.cursor()
        print("connections successfull")
        break 
    except Exception as err:
        print("db Connection FAILD")
        print('Error : ',err)
        time.sleep(1)



######## helper functions

def findPostbyId(id: int): 
    cursor.execute(""" SELECT * FROM posts WHERE id = (%s) """,(id,))
    d = cursor.fetchone()
    return d 

######## routes


########### test the ORM connection 
# @app.get('/sqlalchemy')
# def get_data(db:session= Depends(get_db)):
#     return {"status":"successful sqlalchemy" }


@app.get("/")
async def root():
    return {"message": "hey bro, let's learn the python fastAPI.. "}

