"""Crea el primer administrador: python crear_admin.py"""
from getpass import getpass

from app.database.database import Base, engine, localSession
import app.main  # noqa: F401  (registra todos los modelos)
from auth.security import get_password_hash
from auth.usuario import User, UserRole


def main():
    Base.metadata.create_all(bind=engine)
    db = localSession()
    if db.query(User).filter(User.role == UserRole.ADMINISTRADOR).first():
        print("Ya existe un administrador. No se creó nada.")
        return
    usuario = input("Usuario: ").strip()
    email = input("Email: ").strip()
    clave = getpass("Contraseña (mínimo 8 caracteres): ")
    if not usuario or not email or len(clave) < 8:
        print("Datos incompletos o contraseña corta. No se creó nada.")
        return
    db.add(User(username=usuario, email=email, hashed_password=get_password_hash(clave), role=UserRole.ADMINISTRADOR))
    db.commit()
    print(f"Administrador '{usuario}' creado.")


if __name__ == "__main__":
    main()
