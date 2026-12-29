# Sistema Logístico · Gestión

Servicio principal del negocio: usuarios, flota, viajes, clientes y finanzas.

Parte de [Sistema Logístico](https://github.com/Brian13b/SistemaLogistico), una plataforma de gestión de flotas basada en microservicios.

## Funcionalidades

- Autenticación con JWT y roles **administrador** y **conductor**
- Vehículos, conductores y viajes, con documentación almacenada en Google Drive
- Clientes con validación de CUIT y condición frente al IVA
- Gastos e ingresos; los cobros de facturas se registran automáticamente
- Resumen financiero de 1 a 12 meses
- Recuperación de contraseña por correo

## Tecnologías

Python · FastAPI · SQLAlchemy · Alembic · PostgreSQL · Pydantic

## Ejecución local

El entorno completo se levanta desde [devops](https://github.com/Brian13b/SistemaLogistico-devops). Para ejecutar solo este servicio:

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --port 8001
python crear_admin.py   # primer administrador
```

## Variables de entorno

| Variable | Descripción |
| :--- | :--- |
| `DATABASE_URL_BACKEND` | Conexión a PostgreSQL |
| `JWT_SECRET_KEY` | Clave compartida entre los servicios |
| `JWT_EXPIRE_MINUTES` | Duración de la sesión |
| `ALLOWED_ORIGINS`, `FRONTEND_URL` | Origen y URL de la aplicación web |
| `EMAIL_*`, `SMTP_*` | Correo de recuperación |
| `GOOGLE_*` | Cuenta de servicio de Google Drive |

Documentación interactiva de la API en `/docs`. Los cambios de esquema están en `backend/migrations`.

---

## Autor

**Brian Battauz** · [GitHub](https://github.com/Brian13b)

Un desarrollo de **GB Soluciones Digitales** · Instagram: [@gbsolucionesdigitales](https://www.instagram.com/gbsolucionesdigitales)
