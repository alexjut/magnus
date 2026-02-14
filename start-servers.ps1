# Magnus ERP - Iniciar Servidores
# Script de PowerShell para Windows

Write-Host "========================================" -ForegroundColor Cyan
Write-Host " Magnus ERP - Iniciando Servidores" -ForegroundColor Cyan  
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Verificar que WSL está disponible
try {
    wsl --status | Out-Null
}
catch {
    Write-Host "❌ ERROR: WSL no está disponible" -ForegroundColor Red
    Write-Host "Por favor instala WSL primero" -ForegroundColor Yellow
    pause
    exit 1
}

Write-Host "✅ WSL detectado" -ForegroundColor Green
Write-Host ""

# Iniciar Backend (Django)
Write-Host "🚀 Iniciando Backend (Django en puerto 8000)..." -ForegroundColor Yellow
$backendJob = Start-Job -ScriptBlock {
    wsl bash -c "cd /home/alexjut/proyectos/antigravity && python3 manage.py runserver 0.0.0.0:8000"
}

Write-Host "   Backend Job ID: $($backendJob.Id)" -ForegroundColor Gray
Start-Sleep -Seconds 3

# Verificar que el backend inició
if ($backendJob.State -eq "Running") {
    Write-Host "✅ Backend iniciado correctamente" -ForegroundColor Green
}
else {
    Write-Host "❌ Error al iniciar el backend" -ForegroundColor Red
    Write-Host "Detalles del error:" -ForegroundColor Yellow
    Receive-Job -Job $backendJob
    pause
    exit 1
}

Write-Host ""

# Iniciar Frontend (Angular)
Write-Host "🚀 Iniciando Frontend (Angular en puerto 4200)..." -ForegroundColor Yellow
$frontendJob = Start-Job -ScriptBlock {
    wsl bash -c "cd /home/alexjut/proyectos/antigravity/frontend && npm run start"
}

Write-Host "   Frontend Job ID: $($frontendJob.Id)" -ForegroundColor Gray
Write-Host "   Esperando compilación de Angular..." -ForegroundColor Gray
Start-Sleep -Seconds 10

# Verificar que el frontend inició
if ($frontendJob.State -eq "Running") {
    Write-Host "✅ Frontend iniciado correctamente" -ForegroundColor Green
}
else {
    Write-Host "❌ Error al iniciar el frontend" -ForegroundColor Red
    Write-Host "Detalles del error:" -ForegroundColor Yellow
    Receive-Job -Job $frontendJob
    Stop-Job -Job $backendJob
    Remove-Job -Job $backendJob
    pause
    exit 1
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host " ✅ Magnus ERP está corriendo!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "  Frontend:  " -NoNewline
Write-Host "http://localhost:4200" -ForegroundColor Cyan
Write-Host "  Backend:   " -NoNewline
Write-Host "http://localhost:8000" -ForegroundColor Cyan
Write-Host "  API Docs:  " -NoNewline
Write-Host "http://localhost:8000/api/schema/swagger-ui/" -ForegroundColor Cyan
Write-Host "  Admin:     " -NoNewline
Write-Host "http://localhost:8000/admin/" -ForegroundColor Cyan
Write-Host ""
Write-Host "  Credenciales de acceso:" -ForegroundColor Yellow
Write-Host "    Email:    alexjut@magnus.com" -ForegroundColor White
Write-Host "    Password: alexjut1030" -ForegroundColor White
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Los servidores están corriendo en segundo plano" -ForegroundColor Yellow
Write-Host "Para ver los logs:" -ForegroundColor Yellow
Write-Host "  Backend:  Receive-Job -Id $($backendJob.Id)" -ForegroundColor Gray
Write-Host "  Frontend: Receive-Job -Id $($frontendJob.Id)" -ForegroundColor Gray
Write-Host ""
Write-Host "Para detener los servidores:" -ForegroundColor Yellow
Write-Host "  Stop-Job -Id $($backendJob.Id)" -ForegroundColor Gray
Write-Host "  Stop-Job -Id $($frontendJob.Id)" -ForegroundColor Gray
Write-Host ""
Write-Host "Presiona cualquier tecla para detener los servidores..." -ForegroundColor Red
pause

# Detener servidores
Write-Host ""
Write-Host "Deteniendo servidores..." -ForegroundColor Yellow
Stop-Job -Job $backendJob
Stop-Job -Job $frontendJob
Remove-Job -Job $backendJob
Remove-Job -Job $frontendJob
Write-Host "✅ Servidores detenidos" -ForegroundColor Green
