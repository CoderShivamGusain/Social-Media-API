from fastapi import FastAPI
from .database import Base, engine
from .routes import post, user , auth

## Creating Tables in the DB 
Base.metadata.create_all(bind= engine)

## creating fastapi instance 

app = FastAPI()

app.include_router(post.router)
app.include_router(user.router)
app.include_router(auth.router)


@app.get("/")
async def root():
    return {"message": "hey bro, let's learn the python fastAPI.. "}

