from fastapi import APIRouter, Depends, HTTPException, Header, status
from pydantic import BaseModel, HttpUrl
from typing import Optional, List
import jwt
from django.conf import settings
from datetime import datetime

def get_api_router():
    router = APIRouter()

    from .models import ShortURL
    from django.contrib.auth import get_user_model
    User = get_user_model()

    class CreateShortRequest(BaseModel):
        original_url: HttpUrl
        custom_alias: Optional[str] = None
        expires_at: Optional[datetime] = None

    class ShortOut(BaseModel):
        id: int
        original_url: str
        short_code: str
        clicks: int
        last_clicked: Optional[str] = None
        expires_at: Optional[str] = None

    def get_token_from_header(authorization: Optional[str] = Header(None)):
        if not authorization:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authorization header missing")
        parts = authorization.split()
        if len(parts) != 2 or parts[0].lower() != "bearer":
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authorization header")
        return parts[1]

    def get_current_user(token: str = Depends(get_token_from_header)):
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
            user_id = payload.get("user_id")
            if not user_id:
                raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token payload")
            user = User.objects.get(id=user_id)
            return user
        except jwt.ExpiredSignatureError:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expired")
        except Exception:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    @router.post("/shorten/", response_model=ShortOut)
    def create_short(req: CreateShortRequest, current_user=Depends(get_current_user)):
        if req.custom_alias:
            if ShortURL.objects.filter(short_code=req.custom_alias).exists():
                raise HTTPException(status_code=400, detail="Custom alias already taken")
            obj = ShortURL.objects.create(
                original_url=req.original_url,
                short_code=req.custom_alias,
                owner=current_user,
                expires_at=req.expires_at
            )
        else:
            obj = ShortURL.objects.create(original_url=req.original_url, owner=current_user, expires_at=req.expires_at)
        return ShortOut(
            id=obj.id,
            original_url=obj.original_url,
            short_code=obj.short_code,
            clicks=obj.clicks,
            last_clicked=obj.last_clicked.isoformat() if obj.last_clicked else None,
            expires_at=obj.expires_at.isoformat() if obj.expires_at else None
        )

    @router.post("/shorten/public/", response_model=ShortOut)
    def create_short_public(req: CreateShortRequest):
        if req.custom_alias:
            if ShortURL.objects.filter(short_code=req.custom_alias).exists():
                raise HTTPException(status_code=400, detail="Custom alias already taken")
            obj = ShortURL.objects.create(
                original_url=req.original_url,
                short_code=req.custom_alias,
                expires_at=req.expires_at
            )
        else:
            obj = ShortURL.objects.create(original_url=req.original_url, expires_at=req.expires_at)
        return ShortOut(
            id=obj.id,
            original_url=obj.original_url,
            short_code=obj.short_code,
            clicks=obj.clicks,
            last_clicked=obj.last_clicked.isoformat() if obj.last_clicked else None,
            expires_at=obj.expires_at.isoformat() if obj.expires_at else None
        )

    @router.get("/urls/", response_model=List[ShortOut])
    def list_urls(current_user=Depends(get_current_user)):
        qs = ShortURL.objects.filter(owner=current_user).order_by("-created_at")
        out = []
        for obj in qs:
            out.append(ShortOut(
                id=obj.id,
                original_url=obj.original_url,
                short_code=obj.short_code,
                clicks=obj.clicks,
                last_clicked=obj.last_clicked.isoformat() if obj.last_clicked else None,
                expires_at=obj.expires_at.isoformat() if obj.expires_at else None
            ))
        return out

    @router.get("/urls/{code}/stats", response_model=ShortOut)
    def url_stats(code: str, current_user=Depends(get_current_user)):
        try:
            obj = ShortURL.objects.get(short_code=code, owner=current_user)
        except ShortURL.DoesNotExist:
            raise HTTPException(status_code=404, detail="Not found")
        return ShortOut(
            id=obj.id,
            original_url=obj.original_url,
            short_code=obj.short_code,
            clicks=obj.clicks,
            last_clicked=obj.last_clicked.isoformat() if obj.last_clicked else None,
            expires_at=obj.expires_at.isoformat() if obj.expires_at else None
        )

    return router
