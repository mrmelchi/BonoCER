param(
    [string]$ConfigPath = "portfolio_config_example.xlsx",
    [string]$PreciosPath = "precios_mercado_example.xlsx",
    [string]$OutDir = "resguardos",
    [switch]$WhatIf
)

$ErrorActionPreference = "Stop"

function Copy-WithTimestamp {
    param(
        [Parameter(Mandatory=$true)][string]$Path,
        [Parameter(Mandatory=$true)][string]$OutDir,
        [Parameter(Mandatory=$true)][string]$Stamp,
        [switch]$WhatIf
    )

    if (-not (Test-Path -LiteralPath $Path)) {
        Write-Warning "No existe: $Path"
        return $null
    }

    if (-not (Test-Path -LiteralPath $OutDir)) {
        if ($WhatIf) {
            Write-Host "[WhatIf] New-Item -ItemType Directory -Path $OutDir" -ForegroundColor Yellow
        } else {
            New-Item -ItemType Directory -Path $OutDir | Out-Null
        }
    }

    $item = Get-Item -LiteralPath $Path
    $base = [System.IO.Path]::GetFileNameWithoutExtension($item.Name)
    $ext = $item.Extension
    $dest = Join-Path $OutDir ("{0}.resguardo_{1}{2}" -f $base, $Stamp, $ext)

    if ($WhatIf) {
        Write-Host "[WhatIf] Copy-Item $($item.FullName) -> $dest" -ForegroundColor Yellow
    } else {
        Copy-Item -LiteralPath $item.FullName -Destination $dest -Force
    }

    return $dest
}

$stamp = Get-Date -Format "yyyyMMdd_HHmmss"

Write-Host "Resguardando archivos (timestamp=$stamp)..." -ForegroundColor Cyan

$configDest = Copy-WithTimestamp -Path $ConfigPath -OutDir $OutDir -Stamp $stamp -WhatIf:$WhatIf
$preciosDest = Copy-WithTimestamp -Path $PreciosPath -OutDir $OutDir -Stamp $stamp -WhatIf:$WhatIf

Write-Host "" 
Write-Host "Resultado:" -ForegroundColor Cyan
if ($configDest) { Write-Host "- Config:  $configDest" }
if ($preciosDest) { Write-Host "- Precios: $preciosDest" }

Write-Host "" 
Write-Host "Ultimos resguardos en '$OutDir':" -ForegroundColor Cyan
if (Test-Path -LiteralPath $OutDir) {
    Get-ChildItem -LiteralPath $OutDir -Filter "*.xlsx" | Sort-Object LastWriteTime -Descending | Select-Object -First 10 | Format-Table Name,Length,LastWriteTime
}
