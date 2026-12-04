$ErrorActionPreference = "Stop"
$Raiz = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $Raiz

Write-Host "=== Instalando Edición Premiere IA (Windows) ==="

if (-not (Test-Path ".venv")) {
    if (Get-Command uv -ErrorAction SilentlyContinue) {
        uv venv .venv --python 3.12
    } else {
        python -m venv .venv
    }
}

$Py = Join-Path $Raiz ".venv\Scripts\python.exe"
if (Get-Command uv -ErrorAction SilentlyContinue) {
    uv pip install --python $Py -r requirements.txt
    if (Get-Command nvidia-smi -ErrorAction SilentlyContinue) {
        Write-Host "GPU NVIDIA detectada: instalando librerías CUDA 12 para Whisper..."
        uv pip install --python $Py nvidia-cublas-cu12 nvidia-cudnn-cu12
    }
} else {
    & $Py -m pip install --upgrade pip
    & $Py -m pip install -r requirements.txt
    if (Get-Command nvidia-smi -ErrorAction SilentlyContinue) {
        Write-Host "GPU NVIDIA detectada: instalando librerías CUDA 12 para Whisper..."
        & $Py -m pip install nvidia-cublas-cu12 nvidia-cudnn-cu12
    }
}

if (Test-Path "motion_graphics\package.json") {
    Push-Location "motion_graphics"
    npm install
    Pop-Location
}

if (-not (Test-Path ".env") -and (Test-Path ".env.example")) {
    Copy-Item ".env.example" ".env"
}

Write-Host "✓ Instalación completada. Ejecuta .\edicion.cmd comprobar para validar."
