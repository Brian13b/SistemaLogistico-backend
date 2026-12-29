from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.clientes import Cliente as ClienteModel
from app.schemas.clientes_schemas import Cliente, ClienteCreate

router = APIRouter(prefix="/clientes")


def _buscar(db: Session, cliente_id: int) -> ClienteModel:
    cliente = db.get(ClienteModel, cliente_id)
    if cliente is None:
        raise HTTPException(status_code=404, detail="Cliente no encontrado")
    return cliente


def _verificar_cuit_libre(db: Session, cuit: str, propio: int = None):
    otro = db.query(ClienteModel).filter(ClienteModel.cuit == cuit, ClienteModel.id != (propio or 0)).first()
    if otro:
        raise HTTPException(status_code=409, detail=f"Ya existe un cliente con ese CUIT: {otro.razon_social}")


@router.get("", response_model=list[Cliente])
def listar(db: Session = Depends(get_db)):
    return db.query(ClienteModel).order_by(ClienteModel.razon_social).all()


@router.get("/{cliente_id}", response_model=Cliente)
def obtener(cliente_id: int, db: Session = Depends(get_db)):
    return _buscar(db, cliente_id)


@router.post("", response_model=Cliente, status_code=201)
def crear(datos: ClienteCreate, db: Session = Depends(get_db)):
    _verificar_cuit_libre(db, datos.cuit)
    cliente = ClienteModel(**datos.model_dump())
    db.add(cliente)
    db.commit()
    db.refresh(cliente)
    return cliente


@router.put("/{cliente_id}", response_model=Cliente)
def actualizar(cliente_id: int, datos: ClienteCreate, db: Session = Depends(get_db)):
    cliente = _buscar(db, cliente_id)
    _verificar_cuit_libre(db, datos.cuit, propio=cliente_id)
    for campo, valor in datos.model_dump().items():
        setattr(cliente, campo, valor)
    db.commit()
    db.refresh(cliente)
    return cliente


@router.delete("/{cliente_id}", status_code=204)
def eliminar(cliente_id: int, db: Session = Depends(get_db)):
    cliente = _buscar(db, cliente_id)
    if cliente.viajes:
        raise HTTPException(status_code=409, detail="El cliente tiene viajes. Marcalo como inactivo en lugar de borrarlo.")
    db.delete(cliente)
    db.commit()
