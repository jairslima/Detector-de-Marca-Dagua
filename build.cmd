@echo off
rem Gera os executaveis de AI Text Provenance Auditor by Jair Lima (rodar na raiz do projeto).
set PY=.venv\Scripts\python.exe
set COMMON=--onefile --clean --noconfirm --add-data config/reporting.yaml;config --collect-all c2pa --copy-metadata c2pa-python --collect-data reportlab --collect-submodules reportlab.pdfbase --add-data config/sigstore_tsa.crt;config --add-data config/reliability.json;config
%PY% -m PyInstaller %COMMON% --windowed --name "AI Text Provenance Auditor by Jair Lima" run_gui.py || exit /b 1
%PY% -m PyInstaller %COMMON% --console --name aiwm --collect-submodules uvicorn app\__main__.py || exit /b 1
