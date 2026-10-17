# Handoff do Projeto

## Identificacao

Projeto: AI Text Watermark Detector by Jair Lima  
Data do congelamento: 13 de agosto de 2026  
Versao atual: 0.1.0  
Estado: bootstrap local concluido e preservado para retomada futura

## Objetivo preservado

Detectar evidencias tecnicas verificaveis de marcas d'agua e proveniencia. O sistema nao classifica autoria pelo estilo e nao afirma que um texto foi escrito por IA.

## O que esta implementado

1. Projeto Python com configuracao em `pyproject.toml`.
2. Politica local first e retencao zero por padrao.
3. Modo confidencial que bloqueia persistencia de texto e provedores externos.
4. Contrato comum e registro de detectores.
5. Capability Registry para Google, Anthropic e OpenAI.
6. Adaptador provisório SynthID com estado `configuration_required` e resultado `unsupported`.
7. CLI com comandos `capabilities` e `verify`.
8. API FastAPI com `/liveness`, `/readiness`, `/v1/detectors` e `/v1/verify/text`.
9. Aviso tecnico canonico em `config/reporting.yaml`.
10. Estrutura, manifesto e JSON Schema dos Golden Test Vectors.
11. Modelo de ameacas e documentos de privacidade, infraestrutura e licencas.
12. Executavel Windows independente.

## Estado funcional

O produto ainda nao detecta SynthID real. Ate existir modelo, perfil proprio, corpus e threshold calibrado, o comportamento correto e retornar:

```text
status=unsupported
reason=watermark_profile_not_configured
```

Nao substituir esse estado por score simulado ou heuristica estilistica.

## Ambiente registrado

```text
Windows 11 Pro 64 bits
Python 3.14.7
Intel Core i7-7700, 4 nucleos e 8 processadores logicos
RAM: 31,95 GiB
GPU: NVIDIA GeForce GTX 1060, 6 GiB de VRAM
Driver NVIDIA: 582.66
Orcamento externo inicial: R$ 0
Inferencia hospedada: desabilitada durante o bootstrap
Concorrencia inicial: 1 requisicao
```

## Dependencias instaladas

```text
fastapi 0.141.1
pydantic 2.12.5
PyYAML 6.0.3
uvicorn 0.52.2
starlette 1.6.0
pytest 9.0.3
PyInstaller 6.19.0
```

Nao ha lockfile. Ao retomar, criar ambiente virtual e lockfile antes de atualizar dependencias ou adicionar PyTorch e Transformers.

## Validacao congelada

```text
11 testes aprovados
0 falhas
1 aviso nao bloqueante do TestClient sobre migracao futura de httpx para httpx2
varredura simples sem segredo aparente
CLI empacotado executado com sucesso
```

Comando de validacao:

```powershell
python -m pytest
aiwm capabilities
aiwm verify --text "Texto para verificacao"
```

## Artefatos

```text
dist/aiwm.exe
C:\Users\jairs\bin\aiwm.exe
```

As duas copias tinham o mesmo hash SHA-256 na validacao posterior ao empacotamento. O executavel possui 9.997.210 bytes.

## Documentos de referencia

1. `SPEC.md`: estado, escopo, arquitetura e criterios de aceite.
2. `README.md`: comandos de uso e instalacao.
3. `CHANGELOG.md`: entregas da versao 0.1.0.
4. `PRIVACY_POLICY_DEV.md`: controles de retencao zero.
5. `INFRASTRUCTURE_BUDGET.md`: hardware, limites e orcamento.
6. `THREAT_MODEL.md`: riscos e controles iniciais.
7. `MODEL_LICENSES.md`: verificacoes exigidas antes de escolher Gemma.
8. `DEPENDENCY_LICENSES.md`: inventario inicial.
9. `tests/golden/README.md`: regras para corpus dourado.
10. Documentos `AI_TEXT_WATERMARK_DETECTOR_*`: planejamento consolidado, secoes 1 a 89.

## Decisoes pendentes

1. Modelo e versao exatos do Gemma compativeis com o laboratorio.
2. Perfil e chave proprios do SynthID.
3. Fontes licenciadas ou autorizadas dos textos humanos.
4. Retencao de metadados fora do modo confidencial.
5. Revisao juridica final antes de uso institucional.

## Proximo ponto de retomada

1. Criar ambiente virtual e lockfile reproduzivel.
2. Verificar oficialmente licenca e compatibilidade da versao escolhida do Gemma.
3. Fazer experimento minimo de memoria e latencia na GTX 1060 e em CPU.
4. Implementar geracao SynthID com perfil proprio.
5. Gerar corpus positivo e negativo com proveniencia documentada.
6. Calibrar detector e thresholds.
7. Preencher e congelar os Golden Test Vectors.

## Git e publicacao

Esta pasta ainda nao e um repositorio Git. Nenhum commit, remoto ou publicacao no GitHub foi criado. Antes de futura publicacao, revisar `.gitignore`, criar repositorio privado e confirmar que `.env`, chaves, modelos e corpus confidencial nao serao versionados.
