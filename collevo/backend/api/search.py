from fastapi import APIRouter, Depends, Query
from .deps import get_engine

router = APIRouter(prefix="/api/search", tags=["search"])


@router.get("")
def search_users(q: str = Query("", description="Search prefix"), limit: int = 10, engine=Depends(get_engine)):
    # Autocomplete search using our Trie
    results = engine.search_users(prefix=q, limit=limit)
    return {"query": q, "results": results}
