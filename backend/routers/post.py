
from fastapi import APIRouter, status, HTTPException, Depends
import models, schema, oauth2
from sqlalchemy.orm import Session
from database import get_db
from typing import List

router = APIRouter(
    prefix="/posts",
    tags=["Posts"]
)


@router.get("/", response_model=List[schema.ResponsePost])
def get_posts(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(oauth2.get_current_user)
):
    posts = db.query(models.Post).all()
    return posts


@router.get("/{id}", response_model=schema.ResponsePost)
def get_post(
    id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(oauth2.get_current_user)
):
    single_post = db.query(models.Post).filter(
        models.Post.id == id
    ).first()

    if not single_post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Post with id {id} not found"
        )

    return single_post


@router.post("/", response_model=schema.ResponsePost,
             status_code=status.HTTP_201_CREATED)
def create_post(
    post: schema.PostCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(oauth2.get_current_user)
):
    new_post = models.Post(
        title=post.title,
        content=post.content,
        published=post.published,
        owner_id=current_user.id
    )

    db.add(new_post)
    db.commit()
    db.refresh(new_post)

    return new_post


@router.put("/{id}", response_model=schema.ResponsePost)
def update_post(
    id: int,
    post: schema.PostUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(oauth2.get_current_user)
):
    updated_post = db.query(models.Post).filter(
        models.Post.id == id
    ).first()

    if not updated_post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Post with id {id} not found"
        )

    if updated_post.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not allowed to update this post"
        )

    updated_post.title = post.title
    updated_post.content = post.content
    updated_post.published = post.published

    db.commit()
    db.refresh(updated_post)

    return updated_post


@router.delete("/{id}")
def delete_post(
    id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(oauth2.get_current_user)
):
    deleted_post = db.query(models.Post).filter(
        models.Post.id == id
    ).first()

    if not deleted_post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Post with id {id} not found"
        )

    if deleted_post.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not allowed to delete this post"
        )

    db.delete(deleted_post)
    db.commit()

    return {"message": f"Post with id {id} deleted successfully"}