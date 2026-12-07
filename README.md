# Proyecto Canchas — Iteración 1 Usuarios (Grupo 12)



## IMPORTANTE: ¡siempre reinstalar dependencias!

`node_modules` y el entorno virtual **no viajan por git**. Después de cada `git pull` (o al clonar la primera vez), ejecutar:

```
cd pflask-frontend
npm install
```

y en el backend:

```
cd pflask
pip install -r requirements.txt
```

Si no lo haces, el frontend muestra errores tipo `Failed to resolve import "..."` (por ejemplo `react-hook-form`, `yup`, `@hookform/resolvers`) y el backend `ModuleNotFoundError` (por ejemplo `jwt`).

Reinicia Flask y el frontend como siempre.

## Instalación

Hacen falta Python 3 y Node.js. No instales PostgreSQL: la base ya está en Neon y la aplicación la lee con `pflask/.env`. Hace falta internet.

Abre dos terminales de PowerShell en la carpeta del repositorio, la que contiene `pflask` (backend) y `pflask-frontend` (frontend).

No ejecutes los archivos de `db/`. `db/proyecto_canchas_unificado.sql` borra las tablas.

### Backend

En la primera terminal:

```powershell
cd pflask
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Si PowerShell bloquea la activación:

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

Crea el archivo `pflask/.env` y pega este contenido (pide la cadena real de conexión al equipo; no la subas al repositorio):

```env
DATABASE_URL=postgresql://USUARIO:CONTRASENA@HOST:5432/neondb?sslmode=require
SECRET_KEY=dev-secret-canchas-local
FRONTEND_URL=http://localhost:5173
JWT_EXPIRES_HOURS=12
RESET_TOKEN_EXPIRES_SECONDS=1800
MAX_LOGIN_ATTEMPTS=5
BLOQUEO_MINUTOS=15
```

Crea el archivo `pflask/config/correo.env` y pega este contenido (usa una contraseña de aplicación propia; no subas credenciales reales):

```env
SMTP_HOST=smtp.gmail.com
SMTP_PORT=465
SMTP_USER=TU_CORREO@gmail.com
SMTP_PASSWORD=TU_CONTRASENA_DE_APLICACION
SMTP_FROM=TU_CORREO@gmail.com
SMTP_USE_TLS=false
SMTP_USE_SSL=true
FRONTEND_URL=http://localhost:5173
SECRET_KEY=dev-secret-canchas-local
```

Arranca el servidor con `flask run` y deja esa terminal abierta:

```powershell
flask run
```

Si no se activó el entorno:

```powershell
.\venv\Scripts\python.exe -m flask run
```

El servidor quedó encendido cuando aparece `Running on http://127.0.0.1:5000`. El puerto es el 5000.

### Frontend

En la segunda terminal, desde la carpeta del repositorio:

```powershell
cd pflask-frontend
npm install
npm run dev
```

Abre http://localhost:5173.

## Cuentas

Se puede entrar con el usuario o con el correo. La contraseña de las tres cuentas es `demo1234`.

| Rol | Usuario | Correo | Contraseña |
|---|---|---|---|
| Administrador | admin1 | admin@example.com | demo1234 |
| Cliente | cliente1 | cliente1@example.com | demo1234 |
| Empleado | empleado1 | empleado1@example.com | demo1234 |
