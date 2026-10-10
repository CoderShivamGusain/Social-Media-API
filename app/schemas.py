from pydantic import BaseModel
from datetime import datetime

######## payload validation via pydantic schemas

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