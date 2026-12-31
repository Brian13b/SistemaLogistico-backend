from pydantic import BaseModel, model_validator


class VaciosComoNulos(BaseModel):
    """El formulario manda "" en los campos opcionales que quedan sin completar."""

    @model_validator(mode="before")
    @classmethod
    def vacios_como_nulos(cls, datos):
        if isinstance(datos, dict):
            return {k: (None if v == "" else v) for k, v in datos.items()}
        return datos
