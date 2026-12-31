from fastapi import HTTPException
from sqlalchemy.orm import Session
from datetime import date, datetime
from app.crud.codigos import siguiente_codigo
from app.models.viajes import Viaje
from app.schemas.viajes_schemas import ViajeCreate

def crear_viaje(db: Session, viaje: ViajeCreate):
    datos = viaje.model_dump()
    if not datos.get("codigo"):
        datos["codigo"] = siguiente_codigo(db, Viaje, f"VJ-{viaje.fecha_salida.year}-")
    db_viaje = Viaje(**datos)
    db.add(db_viaje)
    db.commit()
    db.refresh(db_viaje)
    return db_viaje

def obtener_viajes(db: Session):
    return db.query(Viaje).order_by(Viaje.fecha_salida.desc()).all()


def obtener_viaje(db: Session, viaje_id: int):
    return db.query(Viaje).filter(Viaje.id == viaje_id).first()

def buscar_viajes_por_origen(db: Session, origen: str):
    return db.query(Viaje).filter(Viaje.origen.ilike(f"%{origen}%")).all()

def buscar_viajes_por_destino(db: Session, destino: str):
    return db.query(Viaje).filter(Viaje.destino.ilike(f"%{destino}%")).all()

def obtener_viajes_por_estado(db: Session, estado: str):
    return db.query(Viaje).filter(Viaje.estado == estado).all()

def obtener_viajes_por_rango_fechas(db: Session, fecha_inicio: date, fecha_fin: date):
    return db.query(Viaje).filter(Viaje.fecha_salida >= fecha_inicio, Viaje.fecha_llegada <= fecha_fin).all()

def actualizar_viaje(db: Session, viaje_id: int, viaje: ViajeCreate):
    db_viaje = db.query(Viaje).filter(Viaje.id == viaje_id).first()
    if not db_viaje:
        return None
    datos = viaje.model_dump(exclude_unset=True)
    if not datos.get("codigo"):
        datos.pop("codigo", None)
    for campo, valor in datos.items():
        setattr(db_viaje, campo, valor)
    db_viaje.fecha_actualizacion = datetime.now()
    db.commit()
    db.refresh(db_viaje)
    return db_viaje

def cambiar_estado(db: Session, viaje_id: int, estado: str):
    db_viaje = obtener_viaje(db, viaje_id)
    if not db_viaje:
        return None
    db_viaje.estado = estado
    db_viaje.fecha_actualizacion = datetime.now()
    db.commit()
    db.refresh(db_viaje)
    return db_viaje

def eliminar_viaje(db: Session, viaje_id: int):
    db_viaje = db.query(Viaje).filter(Viaje.id == viaje_id).first()
    if not db_viaje:
        return None
    if db_viaje.documentos:
        raise HTTPException(status_code=409, detail="El viaje tiene documentos. Eliminalos antes de borrar el viaje.")
    db.delete(db_viaje)
    db.commit()
    return db_viaje
