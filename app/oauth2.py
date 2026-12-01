from datetime import datetime, timedelta 
import jwt
import os
from dotenv import load_dotenv 

load_dotenv()

def create_access_token(data: dict):
    to_encode = data.copy()

    expire = datetime.now()+timedelta(minutes =float(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES"))) 

    to_encode.update({"exp":expire})

    return jwt.encode(to_encode,os.getenv("SECRET_KEY"),algorithm=os.getenv("ALGORITHM"))