# AI Text Watermark Detector by Jair Lima

Projeto em consolidacao pre build para detectar marcas d'agua tecnicas e evidencias de proveniencia em textos.

O sistema nao tenta adivinhar autoria pelo estilo. Um resultado positivo significa apenas que foi encontrada uma marca compativel com o detector, a configuracao e as limitacoes registradas.

Consulte `SPEC.md`, `PRIVACY_POLICY_DEV.md`, `INFRASTRUCTURE_BUDGET.md` e os documentos de planejamento existentes.

Para retomar o trabalho depois do congelamento de 13 de agosto de 2026, leia primeiro `HANDOFF.md`.

As Fases 0 e 1 estao prontas para inicio. Os corpus reais dependem da configuracao SynthID propria e de textos humanos com proveniencia documentada.

## Execucao local

Instalar o projeto:

```powershell
pip install -e .
```

Listar capacidades:

```powershell
aiwm capabilities
```

Verificar texto pelo nucleo local:

```powershell
aiwm verify --text "Texto para verificacao"
```

Iniciar a API:

```powershell
uvicorn app.api.main:app --host 127.0.0.1 --port 8000
```

Executar testes:

```powershell
python -m pytest
```

O detector SynthID retorna `unsupported` ate a configuracao propria do laboratorio ser criada e calibrada. Isso impede que o produto apresente scores sem base tecnica.

## Executavel Windows

O CLI empacotado esta em `dist/aiwm.exe`. Uma copia validada esta instalada em `C:\Users\jairs\bin\aiwm.exe`.

```powershell
aiwm capabilities
aiwm verify --text "Texto para verificacao"
```

## Licenca

MIT.
