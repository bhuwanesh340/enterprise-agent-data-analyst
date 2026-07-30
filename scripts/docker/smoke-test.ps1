param(
    [string]$ComposeFile = "docker/compose/docker-compose.yml"
)

$ErrorActionPreference = "Stop"

$scriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$composePath = if ([System.IO.Path]::IsPathRooted($ComposeFile)) {
    $ComposeFile
} else {
    Join-Path $scriptRoot "..\..\$ComposeFile"
}

$composePath = [System.IO.Path]::GetFullPath($composePath)

Write-Host "[smoke] Building and starting containers..."
docker compose -f $composePath up -d --build
if ($LASTEXITCODE -ne 0) {
    throw "Docker compose failed with exit code $LASTEXITCODE"
}

try {
    Write-Host "[smoke] Probing backend health endpoint..."
    $backendHealthy = $false
    for ($i = 0; $i -lt 30; $i++) {
        try {
            $response = Invoke-RestMethod -Uri "http://localhost:8000/health" -Method Get -TimeoutSec 5
            if ($response.status -eq "ok") {
                $backendHealthy = $true
                break
            }
        } catch {
            Start-Sleep -Seconds 2
        }
    }

    if (-not $backendHealthy) {
        throw "Backend health check failed at http://localhost:8000/health"
    }

    Write-Host "[smoke] Probing frontend root endpoint..."
    $frontendHealthy = $false
    for ($i = 0; $i -lt 30; $i++) {
        try {
            $frontendResponse = Invoke-WebRequest -Uri "http://localhost:5173" -Method Get -TimeoutSec 5 -UseBasicParsing
            if ($frontendResponse.StatusCode -ge 200 -and $frontendResponse.StatusCode -lt 500) {
                $frontendHealthy = $true
                break
            }
        } catch {
            Start-Sleep -Seconds 2
        }
    }

    if (-not $frontendHealthy) {
        throw "Frontend check failed at http://localhost:5173"
    }

    Write-Host "[smoke] Smoke test passed."
} finally {
    Write-Host "[smoke] Stopping containers..."
    docker compose -f $composePath down -v
    if ($LASTEXITCODE -ne 0) {
        Write-Warning "Docker compose down returned exit code $LASTEXITCODE"
    }
}
