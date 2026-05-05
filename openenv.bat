@echo off
IF NOT EXIST "venv" (
    echo Creando env python...
    python -m venv venv
)
echo Activando Env...
call venv\Scripts\activate
echo Coloca archivos .md en input_mds y corre python convert.py
cmd /k