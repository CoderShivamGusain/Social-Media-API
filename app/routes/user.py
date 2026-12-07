from .. import models, schemas, utils 
from sqlalchemy.orm import Session 
from ..database import get_db
from fastapi import HTTPException, Depends, Response, status,APIRouter
from typing import List

router = APIRouter(
    prefix= '/users',
    tags=["Users"]
)

#############################  ROUTES FOR Users ###########################

# create user
@router.post("/", status_code=status.HTTP_201_CREATED, response_model= schemas.UserOut)
def createUser(user: schemas.UserCreate, db: Session = Depends(get_db)):

    user_found = db.query(models.Users).filter(models.Users.email == user.email).first()
    if user_found : 
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="email already exist")
    
    # hashing the password before inserting to db 
    hashed_pass = utils.hash(user.password)
    user.password = hashed_pass

    new_user = models.Users(**user.dict())
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

# check user by id 
@router.get("/{id}",response_model=schemas.UserOut)
def get_user(id:int , db: Session= Depends(get_db)):
    user = db.query(models.Users).filter(models.Users.id == id).first()
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"user with id : {id}, not found")
    return user 

# get all the users 
@router.get("/",response_model=List[schemas.UserOut])
def get_user(db: Session= Depends(get_db)):
    users = db.query(models.Users.id, models.Users.email, models.Users.created_at).all()
    if users is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"no users found")
    return users