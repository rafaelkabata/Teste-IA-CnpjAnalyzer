@echo off
echo ========================================
echo  CNPJ Analyzer - Parando Sistema
echo ========================================
echo.
echo Parando Backend (Python)...
taskkill /F /FI "WINDOWTITLE eq CNPJ Analyzer - Backend*" > nul 2>&1

echo Parando Frontend (Node)...
taskkill /F /FI "WINDOWTITLE eq CNPJ Analyzer - Frontend*" > nul 2>&1

echo.
echo Sistema parado!
echo.
pause
