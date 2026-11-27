from fastapi import APIRouter, Depends, HTTPException, status
from .deps import get_engine, get_current_user

router = APIRouter(prefix="/api/connections", tags=["connections"])


@router.post("/request/{to_user}")
def send_request(to_user: str, current_user=Depends(get_current_user), engine=Depends(get_engine)):
    # Send a connection request to another student (adds directed edge in Graph)
    try:
        res = engine.send_request(from_user=current_user["username"], to_user=to_user)
        return {"success": True, **res}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/accept/{from_user}")
def accept_request(from_user: str, current_user=Depends(get_current_user), engine=Depends(get_engine)):
    # Accept incoming request (turns into undirected edge in Graph)
    try:
        res = engine.accept_request(from_user=from_user, to_user=current_user["username"])
        return {"success": True, **res}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/reject/{from_user}")
def reject_request(from_user: str, current_user=Depends(get_current_user), engine=Depends(get_engine)):
    # Reject incoming request (removes directed edge)
    res = engine.reject_request(from_user=from_user, to_user=current_user["username"])
    return {"success": True, **res}


@router.post("/cancel/{to_user}")
def cancel_request(to_user: str, current_user=Depends(get_current_user), engine=Depends(get_engine)):
    # Cancel request that you sent
    res = engine.cancel_request(from_user=current_user["username"], to_user=to_user)
    return {"success": True, **res}


@router.delete("/{username}")
def remove_connection(username: str, current_user=Depends(get_current_user), engine=Depends(get_engine)):
    # Remove an existing friend connection
    res = engine.remove_connection(user1=current_user["username"], user2=username)
    return {"success": True, **res}


@router.get("")
def get_my_connections(current_user=Depends(get_current_user), engine=Depends(get_engine)):
    # List all friends directly connected to logged-in user
    connections = engine.get_connections(current_user["username"])
    return {"connections": connections}


@router.get("/pending")
def get_pending_requests(current_user=Depends(get_current_user), engine=Depends(get_engine)):
    # List incoming friend requests waiting for your approval
    pending = engine.get_pending_requests(current_user["username"])
    return {"requests": pending}


@router.get("/sent")
def get_sent_requests(current_user=Depends(get_current_user), engine=Depends(get_engine)):
    # List outgoing requests waiting for others to accept
    sent = engine.get_sent_requests(current_user["username"])
    return {"requests": sent}


@router.get("/mutual/{username}")
def get_mutual_connections(username: str, current_user=Depends(get_current_user), engine=Depends(get_engine)):
    # Find mutual friends using set intersection
    mutual = engine.get_mutual_connections(current_user["username"], username)
    return {"mutual_connections": mutual}


@router.get("/degree/{username}")
def get_degree_of_connection(username: str, current_user=Depends(get_current_user), engine=Depends(get_engine)):
    # BFS: finds shortest path & degrees of separation (1st, 2nd, 3rd degree)
    degree_info = engine.get_connection_degree(current_user["username"], username)
    return degree_info


@router.get("/suggestions")
def get_suggestions(limit: int = 10, current_user=Depends(get_current_user), engine=Depends(get_engine)):
    # 'People You May Know': friends-of-friends ranked by mutual connections
    suggestions = engine.suggest_people(current_user["username"], limit=limit)
    return {"suggestions": suggestions}
