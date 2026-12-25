import os
import jwt

from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv

from pwdlib import PasswordHash

from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer

from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models.user import User


load_dotenv()

SECRET_KEY = os.environ["JWT_SECRET_KEY"]

ALGORITHM = "HS256"

ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "480")
)

password_hasher = PasswordHash.recommended()

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/auth/login"
)


def hash_password(password):

    return password_hasher.hash(password)


def verify_password(password, hashed_password):

    return password_hasher.verify(
        password, hashed_password
    )


def create_access_token(username):

    payload = {
        "sub": username,
        "exp": datetime.now(timezone.utc)
        + timedelta(
            minutes=ACCESS_TOKEN_EXPIRE_MINUTES
        )
    }

    return jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):

    credentials_error = HTTPException(
        status_code=401,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"}
    )

    try:

        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM],
            options={"require": ["exp", "sub"]}
        )

        username = payload.get("sub")

        if not username:
            raise credentials_error

    except jwt.InvalidTokenError:

        raise credentials_error

    user = db.query(User).filter(
        User.username == username
    ).first()

    if not user:
        raise credentials_error

    return user


def require_admin(
    user: User = Depends(get_current_user)
):

    if user.role != "admin":

        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )

    return user