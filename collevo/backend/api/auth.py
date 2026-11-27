from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from .deps import get_engine, get_current_user, create_access_token

router = APIRouter(prefix="/api/auth", tags=["auth"])


# Simple data models for incoming requests
class SignupRequest(BaseModel):
    username: str
    password: str
    name: str
    programme: str = ""
    year: int = 1
    bio: str = ""
    skills: str = ""


class LoginRequest(BaseModel):
    username: str
    password: str


class UpdateProfileRequest(BaseModel):
    name: str = None
    programme: str = None
    year: int = None
    bio: str = None
    skills: str = None


@router.post("/signup", status_code=status.HTTP_201_CREATED)
def signup(req: SignupRequest, engine=Depends(get_engine)):
    # 1. Call engine.signup (which checks HashTable and adds to Graph & Trie)
    try:
        user = engine.signup(
            username=req.username,
            password=req.password,
            name=req.name,
            programme=req.programme,
            year=req.year,
            bio=req.bio,
            skills=req.skills
        )
        # 2. Generate login token for the new user
        token = create_access_token({"sub": user["username"]})
        return {
            "success": True,
            "token": token,
            "user": user
        }
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/login")
def login(req: LoginRequest, engine=Depends(get_engine)):
    # 1. Check credentials using our Hash Table
    user = engine.login(req.username, req.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )
    # 2. Return a JWT token so user stays logged in
    token = create_access_token({"sub": user["username"]})
    return {
        "success": True,
        "token": token,
        "user": user
    }


@router.get("/me")
def get_me(current_user=Depends(get_current_user)):
    # Returns the profile of the currently logged-in student
    return {"user": current_user}


@router.put("/profile")
def update_profile(req: UpdateProfileRequest, current_user=Depends(get_current_user), engine=Depends(get_engine)):
    # Update profile details
    try:
        updated = engine.update_profile(
            username=current_user["username"],
            name=req.name,
            programme=req.programme,
            year=req.year,
            bio=req.bio,
            skills=req.skills
        )
        return {"success": True, "user": updated}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/user/{username}")
def get_user_profile(username: str, current_user=Depends(get_current_user), engine=Depends(get_engine)):
    # Look up another student's profile
    # Also calculates:
    #   - relationship status (connected, pending, none)
    #   - mutual connections (set intersection)
    #   - BFS degree of separation (1st, 2nd, 3rd degree friend)
    profile = engine.get_profile(username)
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    rel_status = engine.get_relationship_status(current_user["username"], username)
    mutual = engine.get_mutual_connections(current_user["username"], username)
    degree_info = engine.get_connection_degree(current_user["username"], username)

    return {
        "user": profile,
        "relationship_status": rel_status,
        "mutual_connections": mutual,
        "degree_info": degree_info
    }
