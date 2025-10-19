# CNPJ Analyzer - Script de Inicialização
Write-Host "========================================" -ForegroundColor Cyan
Write-Host " CNPJ Analyzer - Iniciando Sistema" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Backend
Write-Host "[1/2] Iniciando Backend (porta 8000)..." -ForegroundColor Yellow
$backendPath = Join-Path $PSScriptRoot ""
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$backendPath'; uvicorn app.main:app --reload" -WindowStyle Normal
Start-Sleep -Seconds 3

# Frontend
Write-Host "[2/2] Iniciando Frontend (porta 3000)..." -ForegroundColor Yellow
$frontendPath = Join-Path $PSScriptRoot "cnpj-analyzer-frontend"
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$frontendPath'; npm run dev" -WindowStyle Normal
Start-Sleep -Seconds 2

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host " Sistema Iniciado!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Backend:  http://localhost:8000/docs" -ForegroundColor White
Write-Host "Frontend: http://localhost:3000" -ForegroundColor White
Write-Host ""
Write-Host "Aguarde 10 segundos para os servidores iniciarem..." -ForegroundColor Yellow
Start-Sleep -Seconds 10

Write-Host ""
Write-Host "Abrindo navegador..." -ForegroundColor Green
Start-Process "http://localhost:3000"

Write-Host ""
Write-Host "Sistema rodando!" -ForegroundColor Green
Write-Host "Para parar, feche as janelas do Backend e Frontend." -ForegroundColor Yellow
Write-Host ""
Write-Host "Pressione qualquer tecla para fechar esta janela..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
