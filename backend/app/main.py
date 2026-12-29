import os
from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from auth.usuario_controller import router as auth_router
from auth.dependencies import lectura_o_admin, documentos_permiso, require_role
from auth.usuario import UserRole
from app.controllers import conductores_controller, vehiculos_controller, viajes_controller, documentos_conductores_controller, documentos_vehiculos_controller, documentos_viajes_controller, gastos_controller, ingresos_controller, finanzas_controller, clientes_controller
from app.database.database import Base, engine

def create_tables():
    try:
        Base.metadata.create_all(bind=engine)
    except Exception as e:
        print(f"Error al crear las tablas: {e}")

app = FastAPI(swagger_ui_parameters={"syntaxHighlight": {"theme": "monokai"}})

create_tables()

@app.exception_handler(IntegrityError)
async def datos_en_conflicto(request: Request, exc: IntegrityError):
    """Duplicados y referencias inexistentes: 409 en lugar de 500."""
    return JSONResponse(
        status_code=409,
        content={"detail": "La operación choca con datos existentes (valor duplicado o referencia inexistente)."}
    )

solo_admin = [Depends(require_role(UserRole.ADMINISTRADOR))]
lectura = [Depends(lectura_o_admin)]
documentos = [Depends(documentos_permiso)]

app.include_router(auth_router, prefix="/auth", tags=["Autenticacion"])
app.include_router(conductores_controller.router, prefix="/api", tags=["Conductores"], dependencies=lectura)
app.include_router(documentos_conductores_controller.router, prefix="/api", tags=["Documentos Conductores"], dependencies=documentos)
app.include_router(vehiculos_controller.router, prefix="/api", tags=["Vehiculos"], dependencies=lectura)
app.include_router(documentos_vehiculos_controller.router, prefix="/api", tags=["Documentos Vehiculos"], dependencies=documentos)
app.include_router(viajes_controller.router, prefix="/api", tags=["Viajes"], dependencies=lectura)
app.include_router(documentos_viajes_controller.router, prefix="/api", tags=["Documentos Viajes"], dependencies=documentos)
app.include_router(gastos_controller.router, prefix="/api", tags=["Gastos"], dependencies=solo_admin)
app.include_router(clientes_controller.router, prefix="/api", tags=["Clientes"], dependencies=solo_admin)
app.include_router(ingresos_controller.router, prefix="/api", tags=["Ingresos"], dependencies=solo_admin)
app.include_router(finanzas_controller.router, prefix="/api", tags=["Finanzas"], dependencies=solo_admin)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in os.getenv("ALLOWED_ORIGINS", "*").split(",") if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health_check():
    """Health check para el API Gateway: verifica también la base de datos."""
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception:
        return JSONResponse(status_code=503, content={"status": "unhealthy", "service": "gestion"})
    return {"status": "healthy", "service": "gestion"}
