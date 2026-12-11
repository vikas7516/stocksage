from typing import Any, Dict, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError
from app.core.config import settings

router = APIRouter(prefix="/api/auth", tags=["auth"])
security = HTTPBearer()
optional_security = HTTPBearer(auto_error=False)


def _decode_supabase_jwt(token: str) -> Dict[str, Any]:
    return jwt.decode(
        token,
        settings.supabase_jwt_secret,
        algorithms=["HS256"],
        options={"verify_aud": False},
    )


def verify_jwt(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """
    Verifies the Supabase JWT token.
    Supabase signs JWTs with HS256 using the JWT secret.
    The token payload contains: sub (user_id), email, exp, etc.
    """
    token = credentials.credentials
    try:
        payload = _decode_supabase_jwt(token)
        payload["_raw_token"] = token
        return payload
    except JWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token: {str(e)}",
            headers={"WWW-Authenticate": "Bearer"},
        )


def optional_jwt(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(optional_security),
) -> Optional[Dict[str, Any]]:
    """Returns decoded JWT payload + raw token if a valid Bearer token is present, else None."""
    if not credentials or not credentials.credentials or not settings.supabase_jwt_secret:
        return None
    try:
        payload = _decode_supabase_jwt(credentials.credentials)
        payload["_raw_token"] = credentials.credentials
        return payload
    except JWTError:
        return None


@router.get("/me")
def get_current_user(user=Depends(verify_jwt)):
    """Returns the current user's info from JWT payload."""
    return {"user_id": user.get("sub"), "email": user.get("email")}
