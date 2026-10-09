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

######## database connection without sqlalchemy or Base URL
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
@app.get('/sqlalchemy')
def get_data(db:session= Depends(get_db)):
    return {"status":"successful sqlalchemy" }


@app.get("/")
async def root():
    return {"message": "hey bro, let's learn the python fastAPI.. "}




######### To get all the post  with SQL 

# @app.get("/posts")
# async def get_post():
#     cursor.execute("""SELECT * FROM posts """)
#     posts = cursor.fetchall()
#     return {"data": posts}

#########  To get all the post with ORM
@app.get("/posts")
async def get_post(db :session = Depends(get_db)):
    post = db.query(models.Post).all()
    return {"data": post}







############  To get a post with a id , with SQL

# @app.get("/posts/{id}")
# async def get_post(id:int,response: Response):
#     post = findPostbyId(id)
#     if post == None:
#         # response.status_code = status.HTTP_404_NOT_FOUND
#         # return {"post_data": f"post with id: {id}, not found"}
#         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"post with id:{id}, not found")
#     return {"post_data": post}


############  To get a post with a id , with ORM 

@app.get("/posts/{id}")
async def get_post(id:int,db: session= Depends(get_db)):
    post = db.query(models.Post).filter(models.Post.id == id).first()
    if post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"post with id :{id},not found")

    return {'data': post}






############## To create post with SQL 

# @app.post("/posts",status_code=status.HTTP_201_CREATED)
# async def create_post(payLoad : Posts):
#     cursor.execute(""" INSERT INTO posts (title, content, is_published) 
#                         VALUES (%s, %s, %s)     
#                         RETURNING * """, (payLoad.title, payLoad.content,payLoad.is_published)
#                 )
#     new_post = cursor.fetchone()
#     conn.commit()
#     return {"data": new_post}    


########### To create post with ORM 

@app.post("/posts",status_code=status.HTTP_201_CREATED)
async def create_post(payload : Posts,db : session= Depends(get_db)):

    # new_post = models.Post(title=payload.title, content= payload.content,is_published = payload.is_published)
    new_post = models.Post(**payload.dict())
    db.add(new_post)
    db.commit()
    db.refresh(new_post)
    return {"data": new_post}






############## To delete post with SQL 

# @app.delete("/posts/{id}",status_code= status.HTTP_204_NO_CONTENT )
# def delete_post(id: int):
#     if id < 1:
#         raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="pls pass the valid Id")
#     cursor.execute("""DELETE FROM posts WHERE id = (%s) RETURNING * """,(id,))
#     post = cursor.fetchone()
#     if post == None:
#         raise HTTPException(status_code =status.HTTP_404_NOT_FOUND, detail =  f"post with id:{id}, not found")
#     conn.commit()
#     return Response(status_code= status.HTTP_204_NO_CONTENT) 

############# To delete post with ORM 

@app.delete("/posts/{id}",status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id: int, db: session= Depends(get_db)):

    post = db.query(models.Post).filter(models.Post.id == id).first()
    if post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"post with id:{id}, not found")
    db.delete(post)
    db.commit()
    return Response()






############# To update post with SQL 
 
# @app.put("/posts/{id}")
# def update_post(id:int, payload : Posts):
#     if id < 1:
#         raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="pls pass valid Id")

#     cursor.execute(""" UPDATE posts SET title = (%s),content =(%s) WHERE id = (%s) RETURNING *""",(payload.title,payload.content,id))
#     post = cursor.fetchone()
#     if post ==None:
#         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"post with id: {id},not found")
#     conn.commit()
#     return {"data": post}


############# To update post with ORM

@app.put("/posts/{id}") 
def update_post(id:int,payload: Posts, db: session=Depends(get_db)):
    post = db.query(models.Post).filter(models.Post.id ==id).first()
    if post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"post with id:{id}, not found")
    post.title = payload.title
    post.content =payload.content 
    post.is_published = payload.is_published
    db.commit()
    db.refresh(post)
    return {"updated_post": post }

###########  To update (PATCH req) post with SQL

# @app.patch("/posts/{id}")
# def update_post(id:int,payload: UpdatePosts):
#     if id < 1:
#             raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="pls pass valid Id")
#     cursor.execute("""UPDATE posts SET title = COALESCE(%s, title), 
#                                         content = COALESCE(%s, content),
#                                         is_published = COALESCE(%s, is_published) 
#                                         WHERE id = (%s) RETURNING * """,
#                                         (payload.title, payload.content, payload.is_published, id)
#                    )
#     post = cursor.fetchone()
#     if post == None:
#         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"post with id:{id}, not found")
#     conn.commit()
#     return {"data": post}


###########  To update (PATCH req) post with ORM 

@app.patch("/posts/{id}")
def update_post(id:int, payload : UpdatePosts, db: session= Depends(get_db)):
    post = db.query(models.Post).filter(models.Post.id ==id).first()
    if post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"post with id:{id}, not found")

    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(post,k,v)

    db.commit()
    db.refresh(post)
    return {"data":post}