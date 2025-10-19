@echo off
echo ========================================
echo  CNPJ Analyzer - Iniciando Sistema
echo ========================================
echo.
echo [1/2] Iniciando Backend (porta 8000)...
start "CNPJ Analyzer - Backend" cmd /k "cd /d %~dp0 && uvicorn app.main:app --reload"
timeout /t 3 /nobreak > nul

echo [2/2] Iniciando Frontend (porta 3000)...
start "CNPJ Analyzer - Frontend" cmd /k "cd /d %~dp0cnpj-analyzer-frontend && npm run dev"

echo.
echo ========================================
echo  Sistema Iniciado!
echo ========================================
echo.
echo Backend:  http://localhost:8000/docs
echo Frontend: http://localhost:3000
echo.
echo Aguarde 10 segundos e acesse:
echo http://localhost:3000
echo.
echo Pressione qualquer tecla para abrir o navegador...
pause > nul

start http://localhost:3000

echo.
echo Sistema rodando!
echo Para parar, feche as janelas do Backend e Frontend.
echo.
