from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, Integer, String
from sqlalchemy.orm import relationship

from app.database.database import Base


class Cliente(Base):
    __tablename__ = "clientes"

    id = Column(Integer, primary_key=True, index=True)
    razon_social = Column(String(150), nullable=False)
    nombre_comercial = Column(String(150))
    cuit = Column(String(11), nullable=False, unique=True)
    # Códigos de ARCA (CondicionIVAReceptorId)
    condicion_iva = Column(Integer, nullable=False, default=1)
    domicilio = Column(String(200), nullable=False)
    telefono = Column(String(50))
    email = Column(String(100))
    activo = Column(Boolean, nullable=False, default=True)
    creado_en = Column(DateTime, default=datetime.now)
    actualizado_en = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    viajes = relationship("Viaje", back_populates="cliente")
