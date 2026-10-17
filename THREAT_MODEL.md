# Modelo de Ameacas

## Ativos

Texto submetido, chaves de watermark, configuracoes, thresholds, corpus dourado, relatorios, hashes, credenciais e disponibilidade do servico.

## Fronteiras de confianca

1. Entrada de texto e arquivos.
2. Processo local de deteccao.
3. Persistencia de metadados.
4. Futuras APIs externas.
5. Interfaces CLI, Web, JSON e PDF.

## Ameacas iniciais

| Ameaca | Controle inicial |
| :--- | :--- |
| Consulta adaptativa para inferir threshold | Rate limit, resposta sem detalhes desnecessarios e auditoria agregada |
| Vazamento do texto em logs | Logs sem conteudo e testes com marcador unico |
| Persistencia acidental | Retencao zero e modo confidencial por padrao |
| Detector ainda nao configurado | Estado `unsupported`, sem score inventado |
| Chave exposta | Variavel local ou secret manager, nunca log ou relatorio |
| Corpus adulterado | Hash SHA-256, proveniencia e vetores imutaveis |
| Dependencia altera resultados | Versoes fixadas e execucao dos vetores dourados |
| Arquivo malicioso | Parsing isolado e limites antes de habilitar upload |
| SSRF | URLs desabilitadas ate a implementacao de validacao de destino |

## Estado do bootstrap

Somente entrada direta de texto local esta no nucleo inicial. Upload de arquivo, leitura de URL, provedores externos e remocao permanecem desabilitados.
