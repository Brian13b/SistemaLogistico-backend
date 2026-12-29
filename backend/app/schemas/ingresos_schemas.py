from pydantic import BaseModel, Field
from typing import Optional
from datetime import date, datetime

class IngresoBase(BaseModel):
    tipo_ingreso: str = "VIAJE"
    descripcion: Optional[str] = None
    monto: float
    fecha: date
    cliente_cuit: Optional[str] = None
    imagen_url: Optional[str] = None

class IngresoCreate(IngresoBase):
    viaje_id: Optional[int] = None

class IngresoFactura(BaseModel):
    """Cobro de una factura, informado por el servicio de facturación."""
    monto: float = Field(..., gt=0)
    fecha: date
    descripcion: str
    cliente_cuit: Optional[str] = None
    viaje_id: Optional[int] = None

class IngresoUpdate(IngresoBase):
    pass

class IngresoResponse(IngresoBase):
    id: int
    viaje_id: Optional[int]
    factura_id: Optional[int] = None
    creado_en: datetime
    
    class Config:
        from_attributes = True