from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

_PESOS = (5, 4, 3, 2, 7, 6, 5, 4, 3, 2)


def cuit_valido(cuit: str) -> bool:
    if len(cuit) != 11 or not cuit.isdigit():
        return False
    resto = 11 - sum(int(d) * p for d, p in zip(cuit, _PESOS)) % 11
    return int(cuit[10]) == {11: 0, 10: 9}.get(resto, resto)


class ClienteBase(BaseModel):
    razon_social: str = Field(..., min_length=2, max_length=150)
    nombre_comercial: Optional[str] = Field(None, max_length=150)
    cuit: str
    condicion_iva: Literal[1, 4, 5, 6, 13] = 1
    domicilio: str = Field(..., min_length=3, max_length=200)
    telefono: Optional[str] = Field(None, max_length=50)
    email: Optional[str] = Field(None, max_length=100)
    activo: bool = True

    model_config = ConfigDict(str_strip_whitespace=True)


class ClienteCreate(ClienteBase):
    @field_validator("cuit", mode="before")
    @classmethod
    def normalizar_cuit(cls, v):
        limpio = str(v).replace("-", "").replace(" ", "")
        if not cuit_valido(limpio):
            raise ValueError("CUIT inválido: revisá los 11 dígitos")
        return limpio


class Cliente(ClienteBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
