from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional
import json

from app.database.database import get_db
from app.schemas.ingresos_schemas import IngresoCreate, IngresoFactura, IngresoResponse
from app.models.ingresos import Ingreso
from app.models.viajes import Viaje
from app.crud import ingresos_crud

router = APIRouter(prefix="/ingresos", tags=["Ingresos"])

@router.post("/", response_model=IngresoResponse)
async def crear_ingreso_endpoint(ingreso_data: str = Form(...), archivo: Optional[UploadFile] = File(None), db: Session = Depends(get_db)):
    try:
        ingreso_dict = json.loads(ingreso_data)
        ingreso_schema = IngresoCreate(**ingreso_dict)
        return await ingresos_crud.crear_ingreso_con_archivo(db, ingreso_schema, archivo)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="JSON inválido")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/", response_model=List[IngresoResponse])
def leer_ingresos(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return ingresos_crud.obtener_ingresos(db, skip, limit)

@router.put("/factura/{factura_id}", response_model=IngresoResponse)
def guardar_ingreso_de_factura(factura_id: int, datos: IngresoFactura, db: Session = Depends(get_db)):
    """Crea o actualiza el ingreso de una factura: repetirlo no duplica."""
    ingreso = db.query(Ingreso).filter(Ingreso.factura_id == factura_id).first()
    if ingreso is None:
        ingreso = Ingreso(factura_id=factura_id)
        db.add(ingreso)
    valores = datos.model_dump()
    # El viaje pudo haberse borrado después de facturar
    if valores["viaje_id"] and db.get(Viaje, valores["viaje_id"]) is None:
        valores["viaje_id"] = None
    for campo, valor in valores.items():
        setattr(ingreso, campo, valor)
    ingreso.tipo_ingreso = "VIAJE" if ingreso.viaje_id else "FACTURA"
    db.commit()
    db.refresh(ingreso)
    return ingreso

@router.delete("/factura/{factura_id}", status_code=204)
def borrar_ingreso_de_factura(factura_id: int, db: Session = Depends(get_db)):
    db.query(Ingreso).filter(Ingreso.factura_id == factura_id).delete()
    db.commit()
