@echo off
set PROJECT_DIR=C:\Users\HP\Desktop\pcf\proyecto-canchas
echo ==========================================
echo INTEGRACION COMPLETA - Proyecto Canchas
echo ==========================================
echo.
echo 1. Configurando entorno virtual Python...
cd /d "%PROJECT_DIR%\pflask"
if not exist venv python -m venv venv
call venv\Scripts\activate
echo.
echo 2. Instalando dependencias Python...
pip install -r requirements.txt
echo.
echo 3. Configurando frontend Node.js...
cd /d "%PROJECT_DIR%\pflask-frontend"
npm install
echo.
echo 4. Verificando estructura...
echo.
echo BACKEND FILES:
dir /b "pflask\app.py" >nul && echo "  app.py: OK" || echo "  app.py: MISSING"
dir /b "pflask\extensions.py" >nul && echo "  extensions.py: OK" || echo "  extensions.py: MISSING"
dir /b "pflask\models\*.py" >nul && echo "  models: OK" || echo "  models: MISSING"
dir /b "pflask\controllers\*.py" >nul && echo "  controllers: OK" || echo "  controllers: MISSING"
dir /b "pflask\services\*.py" >nul && echo "  services: OK" || echo "  services: MISSING"
dir /b "pflask\validators\*.py" >nul && echo "  validators: OK" || echo "  validators: MISSING"
echo.
echo FRONTEND FILES:
dir /b "pflask-frontend\src\main.tsx" >nul && echo "  main.tsx: OK" || echo "  main.tsx: MISSING"
dir /b "pflask-frontend\src\App.tsx" >nul && echo "  App.tsx: OK" || echo "  App.tsx: MISSING"
dir /b "pflask-frontend\package.json" >nul && echo "  package.json: OK" || echo "  package.json: MISSING"
echo.
echo 5. Verificando archivo .env...
if exist "pflask\.env" (
    echo "  .env: EXISTE"
    type "pflask\.env"
) else (
    echo "  .env: NO ENCONTRADO - Copiando .env.example..."
    if exist "pflask\.env.example" (
        copy "pflask\.env.example" "pflask\.env"
        echo "    .env creado a partir de .env.example"
    )
)
echo.
echo ==========================================
echo INSTALACION COMPLETADA
echo ==========================================
pause