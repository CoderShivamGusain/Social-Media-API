from fastapi import FastAPI, Response,status, HTTPException, Depends
from fastapi.params import Body
from pydantic import BaseModel
import time
import psycopg
from psycopg.rows import dict_row
from dotenv  import load_dotenv
import os 

from .database import Base, engine, get_db
from . import models
from .models import Post
from sqlalchemy.orm import session

Base.metadata.create_all(bind= engine)

load_dotenv()

app = FastAPI()

######## payload validation 

class Posts(BaseModel):
    title: str 
    content : str 
    is_published : bool = True  # default value 

class UpdatePosts(BaseModel):
    title: str | None = None
    content: str | None = None
    is_published : bool | None= None

######## database 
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

@app.get('/sqlalchemy')
def get_data(db:session= Depends(get_db)):
    return {"status":"successful sqlalchemy" }


@app.get("/")
async def root():
    return {"message": "hey bro, let's learn the python fastAPI.. "}


@app.get("/posts")
async def get_post():
    cursor.execute("""SELECT * FROM posts """)
    posts = cursor.fetchall()
    return {"data": posts}


@app.get("/posts/{id}")
async def get_post(id:int,response: Response):
    post = findPostbyId(id)
    if post == None:
        # response.status_code = status.HTTP_404_NOT_FOUND
        # return {"post_data": f"post with id: {id}, not found"}
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"post with id:{id}, not found")
    return {"post_data": post}


@app.post("/posts",status_code=status.HTTP_201_CREATED)
async def create_post(payLoad : Posts):
    cursor.execute(""" INSERT INTO posts (title, content, is_published) 
                        VALUES (%s, %s, %s)     
                        RETURNING * """, (payLoad.title, payLoad.content,payLoad.is_published)
                )
    new_post = cursor.fetchone()
    conn.commit()
    return {"data": new_post}    

@app.delete("/posts/{id}",status_code= status.HTTP_204_NO_CONTENT )
def delete_post(id: int):
    if id < 1:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="pls pass the valid Id")
    cursor.execute("""DELETE FROM posts WHERE id = (%s) RETURNING * """,(id,))
    post = cursor.fetchone()
    if post == None:
        raise HTTPException(status_code =status.HTTP_404_NOT_FOUND, detail =  f"post with id:{id}, not found")
    conn.commit()
    return Response(status_code= status.HTTP_204_NO_CONTENT) 



@app.put("/posts/{id}")
def update_post(id:int, payload : Posts):
    if id < 1:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="pls pass valid Id")

    cursor.execute(""" UPDATE posts SET title = (%s),content =(%s) WHERE id = (%s) RETURNING *""",(payload.title,payload.content,id))
    post = cursor.fetchone()
    if post ==None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"post with id: {id},not found")
    conn.commit()
    return {"data": post}

@app.patch("/posts/{id}")
def update_post(id:int,payload: UpdatePosts):
    if id < 1:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="pls pass valid Id")
    cursor.execute("""UPDATE posts SET title = COALESCE(%s, title), 
                                        content = COALESCE(%s, content),
                                        is_published = COALESCE(%s, is_published) 
                                        WHERE id = (%s) RETURNING * """,
                                        (payload.title, payload.content, payload.is_published, id)
                   )
    post = cursor.fetchone()
    if post == None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"post with id:{id}, not found")
    conn.commit()
    return {"data": post}