# Backup en GitHub (para no volver a perder archivos)

Git ya puede estar instalado, pero a veces VS Code/PowerShell no lo ve si el PATH no se refrescó (por ejemplo, si abriste VS Code antes de instalar Git). Para poder subir este workspace a GitHub tenés 3 caminos.

## Verificar Git

En PowerShell:

`git --version`

Si no lo reconoce pero lo instalaste, reiniciá VS Code (o la PC). Alternativa rápida: usar la ruta completa típica:

`"C:\Program Files\Git\cmd\git.exe" --version`

## Opción A (recomendada): GitHub Desktop

1) Instalá GitHub Desktop (incluye Git):
- https://desktop.github.com/

2) Abrí GitHub Desktop → **File → Add local repository**
- Carpeta: `C:\Users\Usuario\Python Folder`

3) Si te pregunta si querés inicializar, aceptá.

4) Commit inicial:
- Mensaje: `Backup inicial`

5) Publicar:
- **Publish repository**
- Marcá **Private** (recomendado si `portfolio_config_example.xlsx` contiene tenencias reales)

## Opción B: Git for Windows (CLI)

1) Instalá Git:
- https://git-scm.com/download/win

2) En PowerShell, dentro del workspace:

`cd "C:\Users\Usuario\Python Folder"`

3) Inicializar repo y commitear:

`git init`
`git add -A`
`git commit -m "Backup inicial"`

4) Crear repo en GitHub (web) y pushear:

`git remote add origin https://github.com/<usuario>/<repo>.git`
`git branch -M main`
`git push -u origin main`

## Backup rápido (1 comando)

Si ya tenés el repo configurado (remote `origin` apunta a GitHub) y querés hacer un respaldo rápido desde PowerShell, podés usar este comando.

Usa la ruta completa de Git para evitar problemas de PATH:

`cd "C:\Users\Usuario\Python Folder"; $git="C:\Program Files\Git\cmd\git.exe"; & $git add -A; & $git commit -m "Backup $(Get-Date -Format yyyy-MM-dd_HH-mm)"; & $git push`

Notas:
- Si no hubo cambios, el `commit` va a fallar con un mensaje tipo "nothing to commit" (es normal).
- Si GitHub te pide autenticación, iniciá sesión una vez (por ejemplo desde GitHub Desktop) y luego repetí el comando.

## Opción C: Backup manual rápido (sin Git)

Si necesitás un respaldo ya mismo sin instalar nada, podés subir un zip a:
- GitHub (Release/Assets) o
- OneDrive / Google Drive

Yo dejé preparado un .gitignore que **ignora todos los `.xlsx`** salvo estos dos archivos de input:

- `portfolio_config.xlsx`
- `precios_mercado.xlsx`

Así evitás subir reportes/outputs a GitHub.

## Limpieza segura (borra solo artefactos generados)

Si querés mantener la carpeta liviana sin arriesgar archivos importantes, podés correr:

- Simulación (no borra nada): `powershell -ExecutionPolicy Bypass -File .\cleanup_workspace.ps1 -WhatIf`
- Limpieza real: `powershell -ExecutionPolicy Bypass -File .\cleanup_workspace.ps1`

Este script elimina caches (`__pycache__`, `*.pyc`), outputs (`portfolio_BonCER_*.xlsx`), zips de build (`dist/`) y backups automáticos (`*.backup_*.xlsx`).
No borra configs (`portfolio_config_*.xlsx/json`) ni este archivo.

## Nota de seguridad

Si `portfolio_config_example.xlsx` contiene cartera real, evitá repos públicos. Usá **Private repo** o eliminá/anonimizá el archivo antes del push.
