@echo off
title NeXAS Script Tool - Da Capo III Plus Story
cd /d "%~dp0"

set "PY_CMD=python"
python -c "import PIL, tkinter" >nul 2>&1
if errorlevel 1 (
    py -3.11 -c "import PIL, tkinter" >nul 2>&1
    if not errorlevel 1 (
        set "PY_CMD=py -3.11"
    )
)

%PY_CMD% gui.py
if errorlevel 1 (
    echo.
    echo Terjadi kesalahan saat menjalankan gui.py.
    pause
)
