from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from .deps import get_engine, get_current_user

router = APIRouter(prefix="/api/posts", tags=["posts"])


class CreatePostRequest(BaseModel):
    content: str


class AddCommentRequest(BaseModel):
    content: str
    parent_id: str = None


@router.post("", status_code=status.HTTP_201_CREATED)
def create_post(req: CreatePostRequest, current_user=Depends(get_current_user), engine=Depends(get_engine)):
    # Create a new post
    try:
        post = engine.create_post(username=current_user["username"], content=req.content)
        return {"success": True, "post": post}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.delete("/{post_id}")
def delete_post(post_id: str, current_user=Depends(get_current_user), engine=Depends(get_engine)):
    # Delete own post
    try:
        res = engine.delete_post(username=current_user["username"], post_id=post_id)
        return {"success": True, **res}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))


@router.get("/feed")
def get_home_feed(limit: int = 50, current_user=Depends(get_current_user), engine=Depends(get_engine)):
    # Home feed: uses Binary Max-Heap to extract newest posts from connections
    feed = engine.get_feed(username=current_user["username"], limit=limit)
    return {"feed": feed}


@router.get("/user/{username}")
def get_user_posts(username: str, current_user=Depends(get_current_user), engine=Depends(get_engine)):
    # Get all posts made by a specific student
    posts = engine.get_user_posts(username=username, current_user=current_user["username"])
    return {"posts": posts}


@router.post("/{post_id}/like")
def like_post(post_id: str, current_user=Depends(get_current_user), engine=Depends(get_engine)):
    # Like a post
    try:
        res = engine.like_post(username=current_user["username"], post_id=post_id)
        return {"success": True, **res}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.delete("/{post_id}/like")
def unlike_post(post_id: str, current_user=Depends(get_current_user), engine=Depends(get_engine)):
    # Unlike a post
    try:
        res = engine.unlike_post(username=current_user["username"], post_id=post_id)
        return {"success": True, **res}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.post("/{post_id}/comments", status_code=status.HTTP_201_CREATED)
def add_comment(post_id: str, req: AddCommentRequest, current_user=Depends(get_current_user), engine=Depends(get_engine)):
    # Add a comment or reply to a post
    try:
        comment = engine.add_comment(
            username=current_user["username"],
            post_id=post_id,
            content=req.content,
            parent_id=req.parent_id
        )
        return {"success": True, "comment": comment}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/{post_id}/comments")
def get_comments(post_id: str, engine=Depends(get_engine)):
    # Get all comments for a post
    comments = engine.get_comments(post_id)
    return {"comments": comments}
