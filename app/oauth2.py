from datetime import datetime, timedelta
from . import schemas, database, models
from fastapi import Depends , HTTPException, status
from fastapi.security import OAuth2PasswordBearer 
from sqlalchemy.orm import Session
import jwt 
import os
from dotenv import load_dotenv 

load_dotenv()

token_time = os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES")
secret_key = os.getenv("SECRET_KEY")
algorithm = os.getenv("ALGORITHM")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

def create_access_token(data: dict):
    to_encode = data.copy()

    expire = datetime.utcnow() + timedelta(minutes=float(token_time))

    to_encode.update({"exp":expire})

    return jwt.encode(to_encode,secret_key,algorithm=algorithm)

def varify_access_token(token : str, credentials_exceptions):

    try: 
        payload = jwt.decode(token,secret_key,algorithms=algorithm)
        id : str = payload.get("user_id")
        if id is None:
            raise credentials_exceptions
        token_data = schemas.TokenData(id= id)
    except: 
        raise credentials_exceptions 
    return token_data

def get_current_user(token : str = Depends(oauth2_scheme), db : Session = Depends(database.get_db)):
    credentials_exceptions = HTTPException(status_code=status.HTTP_403_FORBIDDEN, 
                                           detail= "could not validate credential", 
                                           headers={"www.Authenticate":"bearer"}
                                           )
    token = varify_access_token(token , credentials_exceptions)
    user = db.query(models.Users).filter(models.Users.id == token.id).first()

    return user