from pydantic import BaseModel,EmailStr,Field, ConfigDict
from datetime import datetime
from typing import Optional,Annotated


class PostBase(BaseModel):
    title:str
    content:str
    published:bool = True

class PostCreate(PostBase):
    pass

class PostUpdate(PostBase):
    pass

class ResponsePost(PostBase):
    id: int
    created_at: datetime
    owner_id: int

    model_config = ConfigDict(from_attributes=True)

class UserCreate(BaseModel):
    email : EmailStr
    password : str

class ResponseUser(BaseModel):
    id:int
    email: EmailStr
    
    model_config = ConfigDict(from_attributes=True)

class Login(BaseModel):
    email : EmailStr
    password : str


class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    id: Optional[int] = None

class Vote(BaseModel):
    post_id: int
    dir: Annotated[int, Field(strict=True, ge=0, le=1)]