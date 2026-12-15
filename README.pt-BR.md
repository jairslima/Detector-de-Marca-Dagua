# AI Text Provenance Auditor by Jair Lima

[English](README.md)

Verifica **marcas técnicas verificáveis** de IA em texto, documentos, imagens e áudio e gera um relatório auditável (JSON assinado e PDF).

Não julga autoria pelo estilo e não afirma que um texto foi escrito por IA. Um resultado positivo indica que foi encontrada uma marca pelo detector identificado no relatório. A ausência de marca **não prova autoria humana**. Toda conclusão começa dizendo o que foi e o que não foi verificado.

## O que é verificado

| Nível | Verificação | Situação |
|---|---|---|
| A | Detector oficial da Mistral, texto e áudio (envio externo, com consentimento) | funciona |
| A | Claude, OpenAI, Microsoft | exige acesso do provedor |
| A | Gemini (texto) | aguardando provedor |
| B | Content Credentials (C2PA) em PDF, DOCX, imagem, áudio e vídeo | funciona, local |
| C | SynthID com perfil próprio | laboratório ainda não configurado |
| D | Programa declarado nos metadados do arquivo | indício |
| E | Caracteres invisíveis e homóglifos | indício |

Entradas: texto colado, TXT, MD, DOCX e PDF (até 20 MB e 500 mil caracteres), imagens, áudio e vídeo (até 100 MB).

Hoje nenhum programa detecta marcas de texto do Claude ou do Gemini sem acesso concedido por esses provedores.

## O detector de texto é confiável?

Medimos o detector da Mistral em textos em português (14/12/2026): ele achou a marca em 27 de 36 textos marcados de cerca de 800 palavras (5 de 12 com temperatura 0,7 e 12 de 12 com 1,2), em 9 de 36 quando cortados em 400 palavras, e não apontou marca em nenhum de 57 textos sem marca. Um resultado negativo, portanto, diz pouco, sobretudo em texto curto. Os números e as condições estão em [benchmarks/README.md](benchmarks/README.md); `tools/benchmark.py` repete a medição.

## Download

Os executáveis para Windows estão na [página de releases](https://github.com/jairslima/Detector-de-Marca-Dagua/releases). Eles não têm assinatura de código, então o SmartScreen do Windows pode avisar. Também dá para compilar a partir do fonte.

## Uso

Interface gráfica: `AI Text Provenance Auditor by Jair Lima.exe`. Marque a caixa da Mistral somente se o conteúdo puder sair do computador.

Linha de comando (o envio externo exige as duas variáveis e a opção `--externo`):

```powershell
$env:CONFIDENTIAL_MODE = 'false'
$env:ALLOW_EXTERNAL_PROVIDERS = 'true'
aiwm verificar documento.pdf --externo mistral --carimbo --json auditoria.json --pdf auditoria.pdf
aiwm verificar-relatorio auditoria.json
aiwm chave          # impressão digital da sua chave de assinatura
aiwm capacidades
aiwm servir         # API em 127.0.0.1:8000, sem autenticação, só para este computador
```

A chave da Mistral é lida de `MISTRAL_API_KEY` ou de `%USERPROFILE%\.api_keys\credentials.env`.

`--carimbo` acrescenta um carimbo de tempo RFC 3161 da autoridade pública [Sigstore](https://www.sigstore.dev/). Só um hash da assinatura do relatório é enviado. Ele mostra a um terceiro que o relatório já existia naquele instante. Não é carimbo ICP-Brasil.

## Limites que é preciso conhecer

- A marca d'água é estatística: há falsos negativos e falsos positivos.
- Textos curtos, temperatura de geração baixa, paráfrase, tradução e edição enfraquecem o sinal.
- Só a marca dos serviços hospedados pela Mistral é reconhecida.
- Assinatura C2PA válida de assinante desconhecido prova que o arquivo confere com aquela assinatura, não quem assinou. O relatório diz quando o assinante não está confirmado.
- A assinatura do relatório prova que ele não mudou desde a emissão por quem tem a chave. Não é certificado digital. Para que outra pessoa confira, entregue a ela a impressão digital (`aiwm chave`) por um canal separado e use `--impressao-digital`.

## Segurança

- Nada do conteúdo analisado é gravado nem registrado em log; o relatório guarda hashes, contagens e o nome do arquivo.
- Sem consentimento explícito, nada sai do computador. O carimbo de tempo, quando pedido, envia só um hash.
- Arquivos analisados não conseguem fazer o programa acessar URLs (manifesto C2PA remoto e OCSP desligados).
- A leitura de PDF e de C2PA roda em processo separado, encerrado ao passar do limite de tempo. DOCX com conteúdo descompactado excessivo, arquivos grandes e PDFs protegidos são recusados.
- A chave privada de assinatura fica em `%APPDATA%\AIProvenanceAuditor\`, sem senha. Quem tiver acesso ao seu usuário do Windows pode assinar em seu nome.
- A API não tem autenticação: escuta só em 127.0.0.1 e recusa outras origens. Não a exponha como serviço.

## Desenvolvimento

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.lock
.venv\Scripts\python -m pip install -e . --no-deps
.venv\Scripts\python -m pytest            # sem rede
$env:AIWM_LIVE='1'; .venv\Scripts\python -m pytest   # inclui as APIs reais
.\build.cmd                               # gera os dois .exe em dist\
```

Continuidade do projeto: `PROJECT.md`. Licença: MIT.
