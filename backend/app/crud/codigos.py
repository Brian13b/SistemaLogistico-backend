import re
from sqlalchemy.orm import Session


def siguiente_codigo(db: Session, modelo, prefijo: str) -> str:
    """Código correlativo: PREFIJO001, PREFIJO002... Los códigos cargados a mano no cuentan."""
    patron = re.compile(re.escape(prefijo) + r"(\d+)$")
    existentes = db.query(modelo.codigo).filter(modelo.codigo.like(f"{prefijo}%")).all()
    numeros = [int(m.group(1)) for (c,) in existentes if c and (m := patron.match(c))]
    return f"{prefijo}{max(numeros, default=0) + 1:03d}"
