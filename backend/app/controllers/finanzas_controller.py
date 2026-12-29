from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, extract, desc, case
from datetime import date
from typing import Dict, Any, Optional
from app.database.database import get_db
from app.models.gastos import Gasto
from app.models.ingresos import Ingreso
from app.models.viajes import Viaje

router = APIRouter(prefix="/finanzas", tags=["Finanzas"])

@router.get("/dashboard")
def obtener_metricas_dashboard(mes: Optional[int] = None, anio: Optional[int] = None,
                               meses: int = Query(1, ge=1, le=12), db: Session = Depends(get_db)):
    """Totales de los últimos `meses` meses, terminando en el mes elegido (por defecto, el actual)."""
    # Se calcula en cada pedido, no al arrancar el servidor
    hoy = date.today()
    mes = mes or hoy.month
    anio = anio or hoy.year
    try:
        primero = anio * 12 + (mes - 1) - (meses - 1)
        desde = date(primero // 12, primero % 12 + 1, 1)
        siguiente = anio * 12 + mes
        hasta = date(siguiente // 12, siguiente % 12 + 1, 1)  # exclusivo

        en_periodo = lambda columna: (columna >= desde, columna < hasta)
        # Un e-cheq a futuro todavía no es plata cobrada
        ingresos_periodo = (*en_periodo(Ingreso.fecha), Ingreso.fecha <= hoy)

        total_ingresos = db.query(func.sum(Ingreso.monto)).filter(*ingresos_periodo).scalar() or 0.0
        total_gastos = db.query(func.sum(Gasto.monto)).filter(*en_periodo(Gasto.fecha)).scalar() or 0.0
        por_acreditar = db.query(func.sum(Ingreso.monto)).filter(Ingreso.fecha > hoy).scalar() or 0.0

        def por_mes(modelo, filtros):
            anio_col, mes_col = extract('year', modelo.fecha), extract('month', modelo.fecha)
            filas = db.query(anio_col, mes_col, func.sum(modelo.monto)).filter(*filtros).group_by(anio_col, mes_col)
            return {(int(a), int(m)): total for a, m, total in filas}

        ingresos_mensuales = por_mes(Ingreso, ingresos_periodo)
        gastos_mensuales = por_mes(Gasto, en_periodo(Gasto.fecha))
        ingresos_vs_gastos = []
        for indice in range(primero, siguiente):
            clave = (indice // 12, indice % 12 + 1)
            ingresos_vs_gastos.append({"mes": f"{clave[1]}/{clave[0]}",
                                       "ingresos": ingresos_mensuales.get(clave, 0.0),
                                       "gastos": gastos_mensuales.get(clave, 0.0)})

        gastos_por_tipo = [
            {"nombre": tipo, "valor": monto} for tipo, monto in
            db.query(Gasto.tipo_gasto, func.sum(Gasto.monto)).filter(*en_periodo(Gasto.fecha)).group_by(Gasto.tipo_gasto)
        ]

        combustible = db.query(Gasto.fecha, func.sum(Gasto.monto)).filter(
            Gasto.tipo_gasto == 'COMBUSTIBLE', *en_periodo(Gasto.fecha)
        ).group_by(Gasto.fecha).order_by(Gasto.fecha)
        consumo_diario = [
            {"dia": str(f.day) if meses == 1 else f"{f.day}/{f.month}", "consumo": monto} for f, monto in combustible
        ]

        total_viajes = db.query(func.count(Viaje.id)).filter(*en_periodo(Viaje.fecha_salida)).scalar() or 0

        # Los ultimos viajes
        ultimos_viajes = db.query(Viaje).order_by(Viaje.fecha_salida.desc()).limit(10).all()

        return {
            "metricas": {
                "ingresos_mes": total_ingresos,
                "gastos_mes": total_gastos,
                "balance": total_ingresos - total_gastos,
                "total_viajes": total_viajes,
                "por_acreditar": por_acreditar
            },
            "graficos": {
                "ingresos_gastos": ingresos_vs_gastos,
                "gastos_por_tipo": gastos_por_tipo,
                "consumo_combustible": consumo_diario
            },
            "viajes_tabla": ultimos_viajes
        }

    except Exception as e:
        print(f"Error en el dashboard: {e}")
        raise HTTPException(status_code=500, detail="No se pudieron calcular las métricas")
