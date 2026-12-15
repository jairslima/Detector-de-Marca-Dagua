# Changelog

## 0.3.0 (14/12/2026)

- Medição do detector de texto da Mistral em português (`tools/benchmark.py`, `benchmarks/`), citada no relatório.
- A conclusão começa dizendo o que foi e o que não foi verificado.
- Carimbo de tempo RFC 3161 opcional (Sigstore), conferido por `verificar-relatorio`.
- Imagens, áudio e vídeo: Content Credentials local; no áudio, também a marca d'água da Mistral (com consentimento).
- Assinante C2PA não confirmado passa a ser dito no relatório.
- Extração de PDF religa as linhas quebradas pela diagramação (detecção em PDF de 20 para 26 em 36 na medição).
- Segurança: leitura de PDF e C2PA em processo separado com limite de tempo; a API recusa arquivo que analisaria cortado.
- README em inglês e em português.

## 0.2.0 (14/12/2026)

- Renomeado para AI Text Provenance Auditor by Jair Lima.
- Detector oficial da Mistral (nível A) e Content Credentials, com vetores dourados reais.
- C2PA local, indícios de metadados e Unicode, provedores restritos com status explícito.
- Ingestão de TXT, MD, DOCX e PDF; relatório assinado Ed25519 e PDF; verificação de relatório.
- Interface gráfica, novos comandos `aiwm` e `POST /v1/verify/file` (só origem local).
- Segurança: análise de arquivo não acessa mais URL indicada no próprio arquivo (C2PA remoto).

## 0.1.0, 13 de agosto de 2026

### Adicionado

1. Bootstrap Python local.
2. Configuracao segura com retencao zero por padrao.
3. Interface e registro de detectores.
4. Capability Registry inicial.
5. Adaptador SynthID pendente, com estado honesto `unsupported`.
6. CLI para capacidades e verificacao de texto.
7. API FastAPI com liveness, readiness, detectores e verificacao.
8. Aviso tecnico centralizado.
9. Estrutura e schema dos Golden Test Vectors.
10. Testes unitarios e de integracao.
11. Executavel Windows `aiwm.exe`.
12. Documento completo de handoff para retomada futura.

### Limitacoes

Nenhuma deteccao SynthID real e executada ate a escolha do modelo, criacao do perfil proprio, geracao do corpus e calibracao do threshold.
