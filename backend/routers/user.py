from fastapi import APIRouter,Response,status,HTTPException,Depends
import models,schema,utils
from sqlalchemy.orm import Session
from database import engine,get_db
from email_service import send_welcome_email
import logging

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix = "/users",
    tags = ["Users"]
)

@router.post("/", response_model=schema.ResponseUser)
def create_user(user: schema.UserCreate, db: Session = Depends(get_db)):

    existing_user = db.query(models.User).filter(
        models.User.email == user.email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )

    new_user = models.User(email=user.email,password=utils.hash(user.password))

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    try:
        send_welcome_email(new_user.email)
    except Exception:
        logger.exception("Welcome email could not be sent")

    return new_user



@router.get("/{id}",response_model=schema.ResponseUser)
def get_user(id:int,db:Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == id).first()
    if not user:
        raise HTTPException(status_code = status.HTTP_404_NOT_FOUND, detail = f"user where id = {id} not found")
    return user

@router.get("/",response_model=list[schema.ResponseUser])
def get_users(db:Session = Depends(get_db)):
    users = db.query(models.User).all()
    return users

@router.put("/{id}",response_model = schema.ResponseUser)
def update_user(id:int,user:schema.UserCreate, db:Session = Depends(get_db)):
    updated_user = db.query(models.User).filter(models.User.id == id).first()
    if updated_user == None:
        raise HTTPException(status_code = status.HTTP_404_NOT_FOUND
                            , detail = f"user where id = {id} not found")
    else:
        updated_user.email = user.email
        updated_user.password = utils.hash(user.password)
        db.commit()
        db.refresh(updated_user)
    return updated_user

@router.delete("/{id}")
def delete_user(id:int,db:Session = Depends(get_db)):
    deleted_user = db.query(models.User).filter(models.User.id == id).first()
    if deleted_user == None:
        raise HTTPException(status_code = status.HTTP_404_NOT_FOUND, detail = f"user where id = {id} not found")
    else:
        db.delete(deleted_user)
        db.commit()
        return {"message": f"user with id {id} deleted successfully"}