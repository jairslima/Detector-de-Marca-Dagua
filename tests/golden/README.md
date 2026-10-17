# Golden Test Vectors

Esta pasta recebe somente vetores imutaveis com proveniencia documentada. Nao adicionar texto sintetico manualmente rotulado como humano nem declarar watermark sem geracao verificavel pelo laboratorio.

## Conjunto inicial exigido

1. Dez ou mais amostras positivas SynthID, equilibradas entre pt-BR e en, curtas e longas.
2. Dez ou mais amostras humanas, equilibradas entre pt-BR e en, curtas e longas.
3. Casos incertos para limites de comprimento e score.

## Fluxo de inclusao

1. Salvar conteudo confidencial em area privada nao versionada.
2. Calcular SHA-256 sobre os bytes originais.
3. Criar um JSON conforme `vector.schema.json`.
4. Registrar gerador, perfil, modelo, tokenizer, idioma e contagem de tokens.
5. Executar calibracao e preencher a faixa esperada de score.
6. Revisar licenca ou autorizacao do corpus.
7. Congelar o vetor e impedir alteracao silenciosa.

O repositorio pode versionar metadados e hashes sem versionar textos confidenciais. Conteudo necessario ao CI deve possuir licenca e classificacao de dados compativeis.
