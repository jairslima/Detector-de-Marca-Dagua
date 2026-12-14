# AI Text Provenance Auditor by Jair Lima

Verifica **marcas técnicas verificáveis** de IA em texto e gera um relatório auditável (JSON assinado e PDF).

Não julga autoria pelo estilo e não afirma que um texto foi escrito por IA. Um resultado positivo indica que foi encontrada uma marca compatível com o detector identificado no relatório. A ausência de marca **não prova autoria humana**.

## O que é verificado

| Nível | Verificação | Situação |
|---|---|---|
| A | Detector oficial da Mistral (envio externo, com consentimento) | funciona |
| A | Claude, OpenAI, Microsoft | exige acesso do provedor |
| A | Gemini (texto) | aguardando provedor |
| B | Content Credentials (C2PA) em PDF e DOCX | funciona, local |
| C | SynthID com perfil próprio | laboratório ainda não configurado |
| D | Programa declarado nos metadados do arquivo | indício |
| E | Caracteres invisíveis e homóglifos | indício |

Entradas: texto colado, TXT, MD, DOCX e PDF (até 20 MB e 500 mil caracteres).

## Uso

Interface gráfica: atalho **AI Text Provenance Auditor by Jair Lima**. Marque a caixa da Mistral somente se o texto puder sair do computador.

Linha de comando (o envio externo exige as duas variáveis e a opção `--externo`):

```powershell
$env:CONFIDENTIAL_MODE = 'false'
$env:ALLOW_EXTERNAL_PROVIDERS = 'true'
aiwm verificar documento.pdf --externo mistral --json auditoria.json --pdf auditoria.pdf
aiwm verificar-relatorio auditoria.json
aiwm chave          # impressão digital da sua chave de assinatura
aiwm capacidades
aiwm servir         # API em 127.0.0.1:8000, sem autenticação, só para este computador
```

A chave da Mistral é lida de `MISTRAL_API_KEY` ou de `%USERPROFILE%\.api_keys\credentials.env`.

## Limites que é preciso conhecer

- A marca d'água é estatística: há falsos negativos e falsos positivos. Em testes de 14/12/2026, textos de centenas de tokens gerados com marca e temperatura 0,7 deram `false`; com temperatura 1,0 ou mais, deram `true`.
- Textos curtos (menos de cerca de 200 tokens), paráfrase, tradução e edição enfraquecem o sinal.
- Só a marca dos serviços hospedados pela Mistral é reconhecida.
- A assinatura do relatório prova que ele não mudou desde a emissão por quem tem a chave. Não é carimbo de tempo de terceiro nem certificado ICP-Brasil. Para que outra pessoa confira, entregue a ela a impressão digital (`aiwm chave`) por um canal separado e use `--impressao-digital`.

## Segurança

- Nada do texto analisado é gravado nem registrado em log; o relatório guarda hashes e contagens (e o nome do arquivo).
- Sem consentimento explícito, nada sai do computador. Arquivos analisados não conseguem fazer o programa acessar URLs (manifesto C2PA remoto e OCSP desligados).
- DOCX com conteúdo descompactado excessivo, arquivos grandes e PDFs protegidos são recusados. A extração de PDF e a leitura de C2PA não têm limite de tempo próprio: não use o programa como serviço exposto.
- A chave privada de assinatura fica em `%APPDATA%\AIProvenanceAuditor\`, sem senha. Quem tiver acesso ao seu usuário do Windows pode assinar em seu nome.
- A API não tem autenticação: escuta só em 127.0.0.1 e recusa outras origens.

## Desenvolvimento

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.lock
.venv\Scripts\python -m pip install -e . --no-deps
.venv\Scripts\python -m pytest            # sem rede
$env:AIWM_LIVE='1'; .venv\Scripts\python -m pytest   # inclui a API real da Mistral
.\build.cmd                               # gera os dois .exe em dist\
```

Continuidade do projeto: `PROJECT.md`. Licença: MIT.
