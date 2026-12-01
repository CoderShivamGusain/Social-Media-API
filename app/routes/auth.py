from fastapi import APIRouter, HTTPException , Depends,status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import session 
from .. import models, database, schemas, utils , oauth2



router = APIRouter(tags=['Authentication'])

@router.post('/login')
def login(user_credential : OAuth2PasswordRequestForm = Depends(), db: session = Depends(database.get_db)):
    user = db.query(models.Users).filter(models.Users.email == user_credential.username).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail='Invalid Credentials')
    if not utils.verify(user_credential.password, user.password) :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Invalid Credentials")

    #let suppose we create dummy JWT token and now sent it back
    access_token = oauth2.create_access_token(data= {"user_id": user.id})
    return {
            'access_token' : access_token, 
            "token_type": "bearer"
        }