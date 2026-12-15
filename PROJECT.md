# AI Text Provenance Auditor by Jair Lima

Auditor local de marcas verificáveis e proveniência de IA em texto. Evolução do "AI Text Watermark Detector" 0.1.0 (mesma pasta e repositório público `jairslima/Detector-de-Marca-Dagua`, público desde 14/12/2026). Versão 0.3.0, 14/12/2026.

## Stack

Python 3.14, Tkinter, FastAPI, httpx, python-docx, pypdf, c2pa-python, cryptography (Ed25519), reportlab, PyInstaller. Versões fixadas em `requirements.lock`.

## Estrutura

```
app/ingest/      extração segura (extract), normalização e segmentação versionadas
app/detectors/   base (contrato e níveis A a E), mistral, c2pa_check, unicode_meta, restricted, pending (SynthID)
app/audit/       chain (monta o relatório), evidence (conclusão e cobertura), sign (assinatura e verificação), timestamp (RFC 3161), pdf
app/isolate.py   leitura de arquivo não confiável em processo separado com limite de tempo
tools/           benchmark.py (mede o detector) e summarize.py (gera config/reliability.json e benchmarks/README.md)
config/          reporting.yaml, reliability.json, sigstore_tsa.crt (cadeia do carimbador)
app/cli.py       comando aiwm     app/api/main.py  API local     app/gui.py  interface
run_gui.py       entrada do .exe da interface      build.cmd     gera os executáveis
tests/           unit, integration, golden (mistral/ tem vetores reais; private/ fora do git)
```

## Comandos

Ver `README.md`. Testes: `python -m pytest`; com a API real: `AIWM_LIVE=1`. Build: `build.cmd`. Deploy: copiar os dois `.exe` de `dist\` para `C:\Users\jairs\bin\`. Autoteste do exe da interface: `--selftest <pasta>`.

## Decisões

1. Nada de estilometria e nunca "IA escreveu este texto" (`config/reporting.yaml`).
2. Envio externo só com consentimento: CLI e API exigem `CONFIDENTIAL_MODE=false`, `ALLOW_EXTERNAL_PROVIDERS=true` e a opção na execução; a interface usa caixa de marcação mais confirmação e respeita bloqueio explícito no ambiente. O plano previa variáveis também para a interface; foi ajustado porque um `.exe` aberto por duplo clique não as teria.
3. Texto completo e, se houver mais de um, cada segmento vão ao detector. Marca só em segmentos vira "em parte do documento", com aviso de testes múltiplos.
4. PDF também é enviado como arquivo para a Mistral conferir Content Credentials.
5. Relatório assinado Ed25519 sobre o JSON canônico; a verificação exige os mesmos bytes (ou o arquivo inteiro em CRLF) e, por padrão, a chave desta instalação.
6. A API da Mistral devolve `watermarked` e `metadata_valid` como texto `"true"`/`"false"`/null.
7. A frase principal é cobertura mais resultado; `conclusion.finding` guarda só o resultado. "Verificado" inclui veredito indefinido (o detector respondeu).
8. Carimbo de tempo: Sigstore, porque as respostas da DigiCert, Sectigo, GlobalSign e Entrust são recusadas pelo leitor estrito do `rfc3161-client` (ordem de SET em DER). O carimbo fica em `integrity.timestamp`, fora do corpo assinado, e é conferido contra a assinatura. Se a cadeia do Sigstore mudar (vence em 2035), atualizar `config/sigstore_tsa.crt`.
9. Mídia não tem texto: hashes de texto ficam nulos e os detectores de texto não entram no relatório.
10. PDF: as linhas quebradas pela diagramação são religadas (`join_wrapped_lines`) antes do detector; sem isso a detecção em PDF caía de 27 para 20 em 36.

## Achados sobre o detector da Mistral (14/12/2026)

- Positivos reais: ministral-8b (en, T=1,0) e ministral-14b (pt-BR, T=1,0). Com T=0,7, textos de 700 a 900 tokens marcados deram `false` (falso negativo).
- O plano gratuito da conta não tem `mistral-large-4` e limita a 0 requisições por minuto alguns modelos; `ministral-*` funciona.
- A conexão falha às vezes em chamadas seguidas (`ConnectError`); há 4 tentativas com espera de 2, 5 e 10 s, e o resultado vira `error`, nunca "não detectado".
- Medição completa (297 casos) em `benchmarks/README.md`: 27/36 textos completos detectados, 0 falso positivo em 57; `uncertain` abaixo de cerca de 100 palavras. Para repetir: `tools/benchmark.py` (retomável, leva de 1 a 2 h por causa do limite da API) e depois `tools/summarize.py`.

## Correções de segurança

**14/12/2026: acesso à rede disparado pelo arquivo analisado.** A biblioteca c2pa buscava o manifesto remoto indicado no XMP de PDF ou JPEG, mesmo no modo confidencial (vazava que o documento foi analisado e permitia requisição a endereço arbitrário). Corrigido com `remote_manifest_fetch` e `ocsp_fetch` desligados em `app/detectors/c2pa_check.py`. Provado por `test_hostile_file_cannot_make_the_program_reach_the_network`, que falhava antes e passa depois. O erro nunca foi publicado (essa verificação nasceu nesta versão).

Auditoria de 14/12/2026: 0 alto, 0 médio; o único baixo (B406, `xml.sax.saxutils.escape`) é falso positivo anotado no código. A `/security-review` não foi rodada; houve revisão manual dos módulos que leem entrada não confiável.

**14/12/2026 (0.3.0): arquivo hostil podia travar o programa** (leitura de PDF e C2PA sem limite de tempo). Agora rodam em processo separado, morto no limite (`app/isolate.py`, `test_isolated_reader_is_killed_on_timeout_and_reports_errors`). No mesmo ciclo, a API passaria a analisar mídia cortada em 20 MB; corrigido antes de publicar (`test_api_refuses_media_it_would_otherwise_truncate`).

## Problemas conhecidos

- O adaptador SynthID continua `unsupported`.
- Cabeçalhos, rodapés e notas de DOCX não são extraídos.
- O `aiwm.exe` demora bem mais na primeira execução (provável exame do antivírus).
- A API só aceita arquivos de até 20 MB; mídia maior, até 100 MB, pela linha de comando ou interface.
- A medição vale só para `ministral-8b` e `ministral-14b` em pt-BR; refazer se a Mistral mudar o detector.
- Um manifesto C2PA real foi testado (áudio do TTS da Mistral, `tests/golden/c2pa/`); não há amostra real de imagem assinada.

## Próximos passos

1. Acesso aos detectores, ver `docs/pedido_de_acesso.md`: OpenAI enviado (resposta por e-mail); Microsoft parada (rascunho no Gmail, o Jair não usa Azure); Anthropic descartada em 15/12/2026 (exige organização no Console, o Jair não usa a API). Retomar só a pedido.
2. Laboratório SynthID com perfil próprio (Gemma, fila do Colab) e calibração.
3. Avaliar assinatura pós-quântica (ML-DSA-87).
