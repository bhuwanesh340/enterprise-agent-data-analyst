param(
    [string]$BackendDockerfile = "docker/backend/Dockerfile",
    [string]$FrontendDockerfile = "docker/frontend/Dockerfile"
)

$ErrorActionPreference = "Stop"

$scriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
if (-not [System.IO.Path]::IsPathRooted($BackendDockerfile)) {
    $BackendDockerfile = [System.IO.Path]::GetFullPath((Join-Path $scriptRoot "..\..\$BackendDockerfile"))
}

if (-not [System.IO.Path]::IsPathRooted($FrontendDockerfile)) {
    $FrontendDockerfile = [System.IO.Path]::GetFullPath((Join-Path $scriptRoot "..\..\$FrontendDockerfile"))
}

function Assert-Contains {
    param(
        [string]$Path,
        [string]$Pattern,
        [string]$Message
    )

    $content = Get-Content -Path $Path -Raw
    if ($content -notmatch $Pattern) {
        throw "[security] $Message"
    }
}

Write-Host "[security] Checking Dockerfiles for non-root execution..."
Assert-Contains -Path $BackendDockerfile -Pattern "(?im)^\s*USER\s+" -Message "Backend Dockerfile must define a non-root USER."
Assert-Contains -Path $FrontendDockerfile -Pattern "(?im)^\s*USER\s+" -Message "Frontend Dockerfile must define a non-root USER."

Write-Host "[security] Checking backend API response headers..."
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/health" -Method Get -TimeoutSec 5 -UseBasicParsing
} catch {
    throw "[security] Backend health endpoint is not reachable. Run the stack before security checks."
}

$requiredHeaders = @(
    "X-Content-Type-Options",
    "X-Frame-Options",
    "Referrer-Policy",
    "Cross-Origin-Resource-Policy",
    "Cross-Origin-Opener-Policy"
)

foreach ($header in $requiredHeaders) {
    if (-not $response.Headers[$header]) {
        throw "[security] Missing required header: $header"
    }
}

Write-Host "[security] Security checks passed."
