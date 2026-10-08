from .database import Base 
from sqlalchemy import Integer, Boolean, String, Column, func , DateTime


class Post(Base):
    __tablename__ = 'posts'
    
    id =  Column(Integer, nullable= False, primary_key= True, autoincrement=True)
    title  = Column(String, nullable= False)
    content = Column(String,nullable= False)
    is_published = Column(Boolean, nullable=False, server_default='TRUE' )
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable= False)

    
