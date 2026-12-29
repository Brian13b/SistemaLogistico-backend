from fastapi import Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from sqlalchemy.orm import Session

from auth.usuario import UserRole
from auth.crud import get_user_by_username
from app.database.database import get_db
from core.config import settings

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Credenciales de autenticación inválidas",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(
            token, 
            settings.JWT_SECRET_KEY, 
            algorithms=[settings.JWT_ALGORITHM]
        )
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    user = get_user_by_username(db, username)
    if user is None:
        raise credentials_exception
    return user

def require_role(role: UserRole):
    def role_checker(current_user = Depends(get_current_user)):
        if current_user.role != role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No tienes permiso para realizar esta acción"
            )
        return current_user
    return role_checker

_SIN_PERMISO = HTTPException(
    status_code=status.HTTP_403_FORBIDDEN,
    detail="No tienes permiso para realizar esta acción"
)

def lectura_o_admin(request: Request, current_user = Depends(get_current_user)):
    """Cualquier usuario autenticado puede leer; solo el administrador modifica."""
    if request.method not in ("GET", "HEAD") and current_user.role != UserRole.ADMINISTRADOR:
        raise _SIN_PERMISO
    return current_user

def documentos_permiso(request: Request, current_user = Depends(get_current_user)):
    """Documentos: solo administrador, salvo el aviso de próximos vencimientos."""
    aviso = request.method == "GET" and "/proximos_vencimientos/" in request.url.path
    if not aviso and current_user.role != UserRole.ADMINISTRADOR:
        raise _SIN_PERMISO
    return current_user
