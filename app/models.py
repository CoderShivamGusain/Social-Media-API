from .database import Base 
from sqlalchemy import Integer, Boolean, String, Column, func , DateTime, ForeignKey
from sqlalchemy.orm import relationship

class Post(Base):
    __tablename__ = 'posts'
    
    id =  Column(Integer, nullable= False, primary_key= True, autoincrement=True)
    title  = Column(String, nullable= False)
    content = Column(String,nullable= False)
    is_published = Column(Boolean, nullable=False, server_default='TRUE' )
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable= False)
    owner_id = Column(Integer, ForeignKey("users.id",ondelete="CASCADE"),nullable=False)
    owner = relationship("Users")

class Users(Base):
    __tablename__ = "users"
    id = Column(Integer, nullable= False, primary_key=True, autoincrement= True)
    email = Column(String, nullable= False, unique= True)
    password = Column(String , nullable=False)
    created_at = Column(DateTime(timezone=True),server_default=func.now(), nullable= False)

class Votes(Base):
    __tablename__ = "votes"
    post_id = Column(Integer,ForeignKey("posts.id",ondelete="CASCADE" ),primary_key= True)
    user_id = Column(Integer,ForeignKey("users.id",ondelete="CASCADE" ),primary_key= True)

    