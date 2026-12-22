from typing import List, Optional
from .. import models, schemas, oauth2
from sqlalchemy.orm import Session
from sqlalchemy import func 
from ..database import get_db
from fastapi import HTTPException, Depends, Response, status,APIRouter

router = APIRouter(
    prefix= '/posts',
    tags=["Posts"]
)


#############################  ROUTES FOR Posts ###########################
##############------------  GET REQUESTS --------------------------##############  


####### To get all the posts

#  with SQL 

# @app.get("/")
# async def get_post():
#     cursor.execute("""SELECT * FROM posts """)
#     posts = cursor.fetchall()
#     return {"data": posts}

# with ORM
@router.get("/",response_model=List[schemas.PostOut])
async def get_post(db :Session = Depends(get_db),limit: int = 10, skip : int = 0, search : Optional[str]="" ):
    # post = db.query(models.Post).filter(models.Post.title.contains(search)).limit(limit).offset(skip).all()
    post = db.query(models.Post,func.count(models.Votes.post_id).label('votes')).join(models.Votes, models.Post.id == models.Votes.post_id,isouter=True).group_by(models.Post.id).filter(models.Post.title.contains(search)).limit(limit).offset(skip).all()
    return post



####### To get a post with a id 


#  with SQL

# @router.get("/{id}")
# async def get_post(id:int,response: Response):
#     post = findPostbyId(id)
#     if post == None:
#         # response.status_code = status.HTTP_404_NOT_FOUND
#         # return {"post_data": f"post with id: {id}, not found"}
#         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"post with id:{id}, not found")
#     return {"post_data": post}


#  with ORM 

@router.get("/{id}",response_model=schemas.PostOut)
async def get_post(id:int,db: Session= Depends(get_db),limit: int = 10, skip : int = 0, search : Optional[str]=""):
    # post = db.query(models.Post).filter(models.Post.id == id).first()
    post = db.query(models.Post,func.count(models.Votes.post_id).label('votes')).join(models.Votes, models.Post.id == models.Votes.post_id,isouter=True).group_by(models.Post.id).filter(models.Post.id == id).first()
    if post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"post with id :{id},not found")

    return post




##############------------  POST REQUESTS  --------------------------##############  




####### To create a post 


# with SQL 

# @router.post("/",status_code=status.HTTP_201_CREATED)
# async def create_post(payLoad : Posts):
#     cursor.execute(""" INSERT INTO posts (title, content, is_published) 
#                         VALUES (%s, %s, %s)     
#                         RETURNING * """, (payLoad.title, payLoad.content,payLoad.is_published)
#                 )
#     new_post = cursor.fetchone()
#     conn.commit()
#     return {"data": new_post}    


# with ORM 

@router.post("/",status_code=status.HTTP_201_CREATED,response_model=schemas.PostsResponse)
async def create_post(payload : schemas.Posts, db : Session= Depends(get_db),user: int = Depends(oauth2.get_current_user)):

    # new_post = models.Post(title=payload.title, content= payload.content,is_published = payload.is_published)
    new_post = models.Post(owner_id = user.id,**payload.dict())
    db.add(new_post)
    db.commit()
    db.refresh(new_post)
    return new_post





##############------------  DELETE REQUESTS  --------------------------##############  


####### To delete a post 

# with SQL 

# @router.delete("/{id}",status_code= status.HTTP_204_NO_CONTENT )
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

@router.delete("/{id}",status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id: int, db: Session= Depends(get_db),user: int = Depends(oauth2.get_current_user)):
    
    post = db.query(models.Post).filter(models.Post.id == id).first()
    if post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"post with id:{id}, not found")

    #check delete authorization
    if post.owner_id != user.id :
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail=f"not authorized to delete the post with id: {id}")
        
    db.delete(post)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)



##############------------  UPDATE REQUESTS  --------------------------##############  

####### To update a post completely


##  with SQL 
 
# @router.put("/{id}")
# def update_post(id:int, payload : schemas.Posts):
#     if id < 1:
#         raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="pls pass valid Id")

#     cursor.execute(""" UPDATE posts SET title = (%s),content =(%s) WHERE id = (%s) RETURNING *""",(payload.title,payload.content,id))
#     post = cursor.fetchone()
#     if post ==None:
#         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"post with id: {id},not found")
#     conn.commit()
#     return {"data": post}


##  with ORM

@router.put("/{id}",response_model=schemas.PostsResponse) 
async def update_post(id:int,payload: schemas.Posts, db: Session=Depends(get_db),user: int = Depends(oauth2.get_current_user)):
    post = db.query(models.Post).filter(models.Post.id ==id).first()
    if post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"post with id:{id}, not found")

    #check updation authorization
    if post.owner_id != user.id :
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail=f"not authorized to delete the post with id: {id}")
        
    post.title = payload.title
    post.content =payload.content 
    post.is_published = payload.is_published
    post.owner_id = user.id 
    db.commit()
    db.refresh(post)
    return post



##############------------  PATCH REQUESTS  --------------------------##############  

###########  To update a post partially 

##  with SQL

# @router.patch("/{id}")
# def update_post(id:int,payload: schemas.UpdatePosts):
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

@router.patch("/{id}",response_model=schemas.PostsResponse)
async def update_post(id:int, payload : schemas.UpdatePosts, db: Session= Depends(get_db),user: int = Depends(oauth2.get_current_user)):
    post = db.query(models.Post).filter(models.Post.id ==id).first()
    if post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"post with id:{id}, not found")
    
    #check updation authorization
    if post.owner_id != user.id :
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail=f"not authorized to delete the post with id: {id}")
    
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(post,k,v)

    db.commit()
    db.refresh(post)
    return post
