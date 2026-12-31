from sqlalchemy import (Column,Integer,String,Boolean,ForeignKey,JSON,TIMESTAMP,text)

from database import Base

class Post(Base):
    __tablename__ = "posts"

    id = Column(Integer,primary_key=True, nullable = False, autoincrement = True)
    title = Column(String, nullable = False)
    content = Column(String,nullable = False)
    published= Column(Boolean, default=True, nullable = False,server_default='TRUE' )
    created_at = Column(TIMESTAMP(timezone=True),nullable=False, server_default=text('now()'))
    owner_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable = False)


class User(Base):
    __tablename__ = "users"
    id = Column(Integer,primary_key=True, nullable = False, autoincrement = True)
    email = Column(String, nullable = False, unique=True)
    password = Column(String, nullable = False)
    created_at = Column(TIMESTAMP(timezone=True),nullable=False, server_default=text('now()'))




class Vote(Base):
    __tablename__ = "votes"

    user_id = Column(Integer,ForeignKey("users.id", ondelete="CASCADE"),primary_key=True)

    post_id = Column(Integer,ForeignKey("posts.id", ondelete="CASCADE"),primary_key=True)



class EmailWebhookEvent(Base):
    __tablename__ = "email_webhook_events"

    id = Column(Integer, primary_key = True, nullable = False, autoincrement = True)
    webhook_id = Column(String, nullable = False, unique = True)
    event_type = Column(String, nullable = False)
    email_id = Column(String, nullable = True)
    payload = Column(JSON, nullable = False)
    created_at = Column(TIMESTAMP(timezone=True), nullable = False, server_default=text('now()'))
