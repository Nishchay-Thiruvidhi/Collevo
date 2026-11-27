from datetime import datetime, timedelta
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer
from jose import JWTError, jwt

from ..core.engine import CollevoEngine

# Secret key used to sign login tokens
SECRET_KEY = "collevo-chanakya-university-super-secret-key-for-dsa"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_DAYS = 7

# We keep one global engine in memory so all requests share the same data
_engine_instance = None

security = HTTPBearer(auto_error=False)


def get_engine():
    # Return the shared CollevoEngine instance (create it if not created yet)
    global _engine_instance
    if _engine_instance is None:
        _engine_instance = CollevoEngine()
    return _engine_instance


def create_access_token(data, expires_delta=None):
    # Create a JWT token containing user info (like username)
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(days=ACCESS_TOKEN_EXPIRE_DAYS)
    to_encode["exp"] = expire
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def get_current_user(auth=Depends(security), engine=Depends(get_engine)):
    # Dependency function: reads the token from the request header,
    # decodes the username, and looks up the student profile in our HashTable.
    # If invalid or missing, rejects with 401 Unauthorized.

    if not auth or not auth.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Please log in to continue"
        )

    token = auth.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid login token"
            )
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired login token"
        )

    # Fetch user from our custom Hash Table in O(1)
    user = engine.get_profile(username)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    return user


def get_optional_current_user(auth=Depends(security), engine=Depends(get_engine)):
    # Same as above, but doesn't throw an error if the user isn't logged in
    if not auth or not auth.credentials:
        return None
    try:
        payload = jwt.decode(auth.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if not username:
            return None
        return engine.get_profile(username)
    except JWTError:
        return None
