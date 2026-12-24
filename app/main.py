from fastapi import FastAPI
# from .database import Base, engine
from .routes import post, user , auth, vote

from fastapi.middleware.cors import CORSMiddleware

## Creating Tables in the DB using sqlalchemy
# Base.metadata.create_all(bind= engine)

## creating fastapi instance 

app = FastAPI()

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# List exact frontend URLs (no trailing slashes)
# origins = [
#     "https://google.com/",  # e.g., googel server
#     "http://localhost:5173",  # e.g., Vite dev server
#     "https://your-production-domain.com",
# ]

origins = ["*"] # making it public api 

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(post.router)
app.include_router(user.router)
app.include_router(auth.router)
app.include_router(vote.router)


@app.get("/")
async def root():
    return {"message": "hey bro, let's learn the python fastAPI.. "}

