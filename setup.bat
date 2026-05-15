@echo off
REM YqpalAI - Windows stability setup

echo.
echo ======================================
echo  YqpalAI - Stability Setup
echo ======================================
echo.

python --version > nul 2>&1
if errorlevel 1 (
    echo Python is not installed or not in PATH.
    pause
    exit /b 1
)

node --version > nul 2>&1
if errorlevel 1 (
    echo Node.js is not installed or not in PATH.
    pause
    exit /b 1
)

docker compose version > nul 2>&1
if errorlevel 1 (
    echo Docker Compose is not available. Start Docker Desktop and try again.
    pause
    exit /b 1
)

if not exist .env (
    echo Repo-root .env is missing. Copy compose.env.example to .env and set local values first.
    pause
    exit /b 1
)

if not exist backend\.env (
    echo backend\.env is missing. Copy backend\.env.example to backend\.env and make sure DATABASE_URL uses localhost and matches the Docker Postgres credentials from the repo-root .env file.
    pause
    exit /b 1
)

echo Starting PostgreSQL...
docker compose up -d postgres
if errorlevel 1 (
    echo Failed to start PostgreSQL.
    pause
    exit /b 1
)

echo Waiting for PostgreSQL to become ready...
timeout /t 5 > nul

echo.
echo Setting up backend...
cd backend

if not exist .venv (
    echo Creating backend virtual environment...
    python -m venv .venv
)

call .venv\Scripts\activate.bat
if errorlevel 1 (
    echo Failed to activate backend virtual environment.
    pause
    exit /b 1
)

echo Installing backend dependencies...
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo Failed to install backend dependencies.
    pause
    exit /b 1
)

echo Running Alembic migrations...
python -m alembic -c alembic.ini upgrade head
if errorlevel 1 (
    echo Alembic migration failed. Check backend\.env credentials and PostgreSQL status.
    pause
    exit /b 1
)

cd ..

echo.
echo Setting up frontend...
cd frontend

if not exist node_modules (
    echo Installing frontend dependencies...
    call npm install
    if errorlevel 1 (
        echo Failed to install frontend dependencies.
        pause
        exit /b 1
    )
)

echo.
echo ======================================
echo  Setup Complete
echo ======================================
echo.
echo Start the backend:
echo   cd backend
echo   .venv\Scripts\activate.bat
echo   python -m uvicorn main:app --host 0.0.0.0 --port 8000
echo.
echo Start the frontend in another terminal:
echo   cd frontend
echo   npm run dev
echo.
echo Frontend: http://localhost:3000
echo Backend docs: http://localhost:8000/docs
echo.
pause
