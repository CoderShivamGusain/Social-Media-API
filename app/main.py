from fastapi import FastAPI
# from .database import Base, engine
from .routes import post, user , auth, vote

## Creating Tables in the DB using sqlalchemy
# Base.metadata.create_all(bind= engine)

## creating fastapi instance 

app = FastAPI()

app.include_router(post.router)
app.include_router(user.router)
app.include_router(auth.router)
app.include_router(vote.router)


@app.get("/")
async def root():
    return {"message": "hey bro, let's learn the python fastAPI.. "}

