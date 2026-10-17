# Politica Tecnica de Privacidade

## Regra padrao

O texto integral existe apenas na memoria durante a verificacao e nao e persistido. O banco principal pode receber somente hash SHA-256, comprimento, contagem de tokens, idioma, versoes tecnicas, resultado agregado e timestamp.

## Variaveis de ambiente

| Variavel | Padrao seguro | Efeito |
| :--- | :--- | :--- |
| `CONFIDENTIAL_MODE` | `true` | Forca processamento local, bloqueia provedores externos e impede persistencia de conteudo |
| `RAW_TEXT_RETENTION_SECONDS` | `0` | Proibe retencao do texto integral |
| `LOG_TEXT_CONTENT` | `false` | Proibe texto, trechos e prompts em logs |
| `ALLOW_EXTERNAL_PROVIDERS` | `false` | Impede envio de conteudo a terceiros |
| `VERIFICATION_METADATA_RETENTION_DAYS` | `0` | Nao retem metadados por padrao |
| `AUDIT_EVIDENCE_RETENTION_DAYS` | `0` | Nao retem evidencia sem politica aprovada |
| `TEMP_BUFFER_MAX_SECONDS` | `300` | Limita a vida maxima do buffer temporario |

## Comportamento obrigatorio

1. `CONFIDENTIAL_MODE=true` prevalece sobre configuracoes menos restritivas.
2. Valores negativos de retencao invalidam a inicializacao.
3. A aplicacao falha de forma segura se a politica nao puder ser carregada.
4. Excecoes e telemetria nunca incluem texto, trechos, tokens reconstruiveis ou chaves.
5. Temporarios usam diretorio isolado, nome aleatorio, acesso restrito e exclusao ao fim da requisicao.
6. Hashes usam SHA-256 sobre os bytes originais.

## Dados permitidos

```text
request_id
input_hash_sha256
input_length
token_count
language
detector_id
detector_version
tokenizer_version
normalization_profile
threshold_version
status
score_agregado
created_at
```

## Dados proibidos por padrao

```text
texto_integral
trechos_do_texto
prompt
tokens_reconstruiveis
arquivo_submetido
chave_de_watermark
credencial_de_provedor
cabecalho_de_autorizacao
cookie_de_sessao
```

## Testes de aceite

1. Submeter marcador unico e confirmar sua ausencia em banco, logs, erros e temporarios.
2. Ativar modo confidencial e confirmar zero chamadas de rede para provedores.
3. Simular falha e confirmar que a excecao nao contem entrada.
4. Reiniciar o servico e confirmar que nenhum conteudo pode ser recuperado.
5. Verificar que backups nao incluem buffers ou temporarios.

## Decisoes juridicas pendentes

O papel de controlador ou operador deve ser avaliado por fluxo concreto. Retencao contratual, suporte com acesso a conteudo e eventual RIPD exigem decisao documentada antes da habilitacao.
