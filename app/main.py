from fastapi import FastAPI, Response,status, HTTPException
from fastapi.params import Body
from pydantic import BaseModel


app = FastAPI()

######## payload validation 

class Posts(BaseModel):
    title: str 
    content : str 
    # publish : bool = True  # default value 


######## database 

my_posts= [{"title": "title 1", "content": "content 1", "id" : 1 },{"title": "title 2", "content": "content 2", "id" : 2 }]


######## helper fn 

def idAssignment(payLoad, id):
    payLoad = payLoad.dict() 
    payLoad["id"]= id 
    return payLoad

def findPostbyId(id): 
    for d in my_posts:
        if d["id"] == id:
            return d 

def findPostIndex(id):
    for i, d in enumerate(my_posts):
        if d["id"] == id:
            return i 

######## routes

@app.get("/")
async def root():
    return {"message": "hey bro, let's learn the python fastAPI.. "}


@app.get("/posts")
async def get_post():
    return {"data": my_posts}


@app.get("/posts/{id}")
async def get_post(id:int,response: Response):
    post = findPostbyId(id)
    if post == None:
        # response.status_code = status.HTTP_404_NOT_FOUND
        # return {"post_data": f"post with id: {id}, not found"}
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"post with id:{id}, not found")
    return {"post_data": post}


@app.post("/posts",status_code=status.HTTP_201_CREATED)
async def create_post(payLoad : Posts):  # validated with pydantic 
    id = my_posts[-1]["id"] +1 
    payLoad=idAssignment(payLoad,id)
    my_posts.append(payLoad)
    return {"Post": "new Post created successfully", "data": my_posts[-1]}

@app.delete("/posts/{id}",status_code = status.HTTP_204_NO_CONTENT)
async def delete_post(id:int):
    if id == None:
        raise HTTPException(status_code=  status.HTTP_401_UNAUTHORIZED, detail="pls pass the valid Id")
    idx = findPostIndex(id)
    if idx == None:
        raise HTTPException(status_code= status.HTTP_404_NOT_FOUND, detail=f"post with id:{id} not found")
    my_posts.pop(idx)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.put("/posts/{id}")
def update_post(id:int, post : Posts):
    idx = findPostIndex(id)
    if idx ==None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"post with id: {id},not found")

    post = post.dict()
    post['id'] = id 
    my_posts[idx] = post
    return {"data": post}