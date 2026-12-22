from pydantic import BaseModel, EmailStr, ConfigDict, conint
from datetime import datetime
from typing import Optional

######## payload validation via pydantic schemas

## for Users
class UserCreate(BaseModel):
    email: EmailStr
    password: str 

class UserOut(BaseModel):
    id :int 
    email: EmailStr
    created_at: datetime

    # class Config:
    #     orm_mode = True

    model_config = ConfigDict(from_attributes=True)

class UserLogin(BaseModel):
    email : EmailStr 
    password: str 

## for posts
class Posts(BaseModel):
    title: str 
    content : str 
    is_published : bool = True  # default value 

class UpdatePosts(BaseModel):
    title: str | None = None
    content: str | None = None
    is_published : bool | None= None

class PostsResponse(Posts):
    id : int 
    created_at: datetime
    owner_id : int 
    owner : UserOut
    # class Config:
    #     orm_mode = True
    model_config = ConfigDict(from_attributes=True)

class PostOut(BaseModel):
    Post : PostsResponse
    votes : int 

    model_config = ConfigDict(from_attributes=True)



# validation class for sending token for the first time
class Token(BaseModel):
    access_token: str 
    token_type: str 

# validation class for getting login via token for the future 
class TokenData(BaseModel):
    id : Optional[int] = None 

# Validation for the vote payload , directions (dir)->  1: giving vote, 0 : not giving vote 
class Vote(BaseModel):
    post_id : int 
    dir : conint(le=1, ge=0) # type: ignore 