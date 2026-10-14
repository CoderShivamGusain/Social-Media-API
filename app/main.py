from fastapi import FastAPI, Response,status, HTTPException, Depends
# from fastapi.params import Body
from typing import List
from .schemas import Posts , UpdatePosts, PostsResponse
import time
import psycopg
from psycopg.rows import dict_row
from dotenv  import load_dotenv
import os 

from .database import Base, engine, get_db
from . import models, schemas, utils
from .models import Post
from sqlalchemy.orm import session

Base.metadata.create_all(bind= engine)

load_dotenv()

app = FastAPI()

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
# @app.get('/sqlalchemy')
# def get_data(db:session= Depends(get_db)):
#     return {"status":"successful sqlalchemy" }


@app.get("/")
async def root():
    return {"message": "hey bro, let's learn the python fastAPI.. "}


#############################  ROUTES FOR Posts ###########################
##############------------  GET REQUESTS --------------------------##############  


####### To get all the posts

#  with SQL 

# @app.get("/posts")
# async def get_post():
#     cursor.execute("""SELECT * FROM posts """)
#     posts = cursor.fetchall()
#     return {"data": posts}

# with ORM
@app.get("/posts",response_model=List[PostsResponse])
async def get_post(db :session = Depends(get_db)):
    post = db.query(models.Post).all()
    return post



####### To get a post with a id 


#  with SQL

# @app.get("/posts/{id}")
# async def get_post(id:int,response: Response):
#     post = findPostbyId(id)
#     if post == None:
#         # response.status_code = status.HTTP_404_NOT_FOUND
#         # return {"post_data": f"post with id: {id}, not found"}
#         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"post with id:{id}, not found")
#     return {"post_data": post}


#  with ORM 

@app.get("/posts/{id}",response_model=PostsResponse)
async def get_post(id:int,db: session= Depends(get_db)):
    post = db.query(models.Post).filter(models.Post.id == id).first()
    if post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"post with id :{id},not found")

    return post




##############------------  POST REQUESTS  --------------------------##############  




####### To create a post 


# with SQL 

# @app.post("/posts",status_code=status.HTTP_201_CREATED)
# async def create_post(payLoad : Posts):
#     cursor.execute(""" INSERT INTO posts (title, content, is_published) 
#                         VALUES (%s, %s, %s)     
#                         RETURNING * """, (payLoad.title, payLoad.content,payLoad.is_published)
#                 )
#     new_post = cursor.fetchone()
#     conn.commit()
#     return {"data": new_post}    


# with ORM 

@app.post("/posts",status_code=status.HTTP_201_CREATED,response_model=PostsResponse)
async def create_post(payload : Posts,db : session= Depends(get_db)):

    # new_post = models.Post(title=payload.title, content= payload.content,is_published = payload.is_published)
    new_post = models.Post(**payload.dict())
    db.add(new_post)
    db.commit()
    db.refresh(new_post)
    return new_post





##############------------  DELETE REQUESTS  --------------------------##############  


####### To delete a post 

# with SQL 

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

####### with ORM 

@app.delete("/posts/{id}",status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id: int, db: session= Depends(get_db)):

    post = db.query(models.Post).filter(models.Post.id == id).first()
    if post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"post with id:{id}, not found")
    db.delete(post)
    db.commit()
    return Response()



##############------------  UPDATE REQUESTS  --------------------------##############  

####### To update a post completely


##  with SQL 
 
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


##  with ORM

@app.put("/posts/{id}",response_model=PostsResponse) 
def update_post(id:int,payload: Posts, db: session=Depends(get_db)):
    post = db.query(models.Post).filter(models.Post.id ==id).first()
    if post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"post with id:{id}, not found")
    post.title = payload.title
    post.content =payload.content 
    post.is_published = payload.is_published
    db.commit()
    db.refresh(post)
    return post



##############------------  PATCH REQUESTS  --------------------------##############  

###########  To update a post partially 

##  with SQL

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


## with ORM 

@app.patch("/posts/{id}",response_model=PostsResponse)
def update_post(id:int, payload : UpdatePosts, db: session= Depends(get_db)):
    post = db.query(models.Post).filter(models.Post.id ==id).first()
    if post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"post with id:{id}, not found")

    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(post,k,v)

    db.commit()
    db.refresh(post)
    return post



#############################  ROUTES FOR Users ###########################

# create user
@app.post("/users", status_code=status.HTTP_201_CREATED, response_model= schemas.UserOut)
def createUser(user: schemas.UserCreate, db: session = Depends(get_db)):
    # hashing the password before inserting to db 
    hashed_pass = utils.hash(user.password)
    user.password = hashed_pass

    new_user = models.Users(**user.dict())
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

# check user by id 
@app.get("/users/{id}",response_model=schemas.UserOut)
def get_user(id:int , db: session= Depends(get_db)):
    user = db.query(models.Users).filter(models.Users.id == id).first()
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"user with id : {id}, not found")
    return user 