from fastapi import APIRouter, Depends
from pydantic import BaseModel
from .deps import get_engine, get_current_user

router = APIRouter(prefix="/api/navigation", tags=["navigation"])


class PushNavRequest(BaseModel):
    page: str


@router.post("/push")
def push_navigation(req: PushNavRequest, current_user=Depends(get_current_user), engine=Depends(get_engine)):
    # Push page onto the user's stack
    res = engine.push_navigation(current_user["username"], req.page)
    return {"success": True, **res}


@router.post("/back")
def pop_navigation(current_user=Depends(get_current_user), engine=Depends(get_engine)):
    # Pop most recent page from stack (Back button action)
    res = engine.pop_navigation(current_user["username"])
    return {"success": True, **res}


@router.get("/stack")
def get_navigation_stack(current_user=Depends(get_current_user), engine=Depends(get_engine)):
    # Inspect the navigation stack contents
    stack_items = engine.get_navigation_stack(current_user["username"])
    return {"stack": stack_items}
