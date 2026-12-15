# AI Text Watermark Detector by Jair Lima

## Estado

Bootstrap local concluido. Nucleo da Fase 1 implementado, sem detector SynthID ativo ate a definicao do perfil proprio.

O estado de retomada, ambiente validado e proximas tarefas estao registrados em `HANDOFF.md`.

Esta especificacao consolida o roadmap, as melhorias, o complemento das secoes 66 a 89 e a analise final de 13 de agosto de 2026.

## Objetivo

Detectar evidencias tecnicas verificaveis de marcas d'agua e proveniencia em textos e arquivos. O produto nao classifica estilo e nao declara autoria humana ou artificial.

## Escopo inicial

1. API e CLI com contrato comum para detectores.
2. Registro de detectores e capacidades.
3. Laboratorio SynthID com configuracao conhecida e controlada.
4. Resultados auditaveis com versoes de detector, tokenizer, normalizacao e threshold.
5. Retencao zero do texto submetido por padrao.
6. Vetores dourados positivos, negativos e incertos.

## Fora do escopo

1. Classificacao estilistica de autoria.
2. Afirmacao de que um texto foi escrito por IA.
3. Evasao ou reescrita para reduzir score.
4. Deteccao de Claude, OpenAI ou Gemini de producao sem mecanismo oficial verificavel.
5. Remocao de marca sem autorizacao verificavel.

## Arquitetura

Geracao de corpus e deteccao em producao sao cargas separadas. O laboratorio pode carregar modelo causal, PyTorch e GPU. A deteccao deve carregar somente tokenizer, configuracao conhecida e detector quando isso for suficiente.

```text
entrada -> ingestao segura -> normalizacao -> segmentacao -> detector
        -> politica de confianca -> evidencia auditavel -> relatorio
```

## Dependencias planejadas

Python 3.12, FastAPI, Pydantic, Uvicorn, PyTorch, Transformers, NumPy, SciPy, HTTPX, python-docx, pypdf e BeautifulSoup4.

As versoes serao fixadas em lockfile. Os termos do modelo Gemma escolhido precisam de revisao antes de distribuicao ou uso comercial.

## Decisoes consolidadas

1. Abordagem local first.
2. `CONFIDENTIAL_MODE=true` bloqueia provedores externos, logs de conteudo e persistencia do texto.
3. O banco armazena hash SHA-256, metadados minimos e resultados agregados.
4. Thresholds sao versionados por detector, idioma, tokenizer, comprimento, dominio e normalizacao.
5. O aviso canonico fica em `config/reporting.yaml`.
6. O corpus dourado exige proveniencia e hash documentados.
7. Licenca do codigo: MIT.

## Decisoes pendentes

1. Modelo e versao exatos do Gemma.
2. Perfil e chave proprios do laboratorio SynthID.
3. Fontes humanas licenciadas ou autorizadas para o corpus negativo.
4. Retencao de metadados fora do modo confidencial.
5. Revisao juridica final para uso institucional.

## Hardware definido

O laboratorio inicial usara este computador: Windows 11 Pro, Intel Core i7-7700 com 4 nucleos e 8 processadores logicos, 31,95 GiB de RAM e NVIDIA GeForce GTX 1060 com 6 GiB de VRAM. A deteccao usara CPU por padrao. A GPU sera usada somente em experimentos compativeis com sua capacidade.

## Orcamento inicial

O bootstrap e os primeiros testes possuem orcamento externo de R$ 0. Toda execucao sera local. Endpoints hospedados e APIs pagas permanecem desabilitados.

## Fases imediatas

### Fase 0

Concluido no bootstrap: licenca, privacidade, modelo de ameacas, infraestrutura, schemas e registro inicial de dependencias e licencas. A revisao dos termos do modelo permanece pendente porque nenhum modelo foi escolhido.

### Fase 1

Implementados FastAPI, interface de detectores, registro, Capability Registry, endpoint de texto, CLI e modo exclusivamente local. O adaptador SynthID permanece em estado `configuration_required`.

## Criterios de aceite

1. Nenhum texto integral aparece em banco ou logs por padrao.
2. Toda resposta informa escopo, versao e limitacoes.
3. O aviso canonico aparece de forma identica em todas as interfaces.
4. Mudancas tecnicas executam os vetores dourados.
5. Nenhum detector e chamado de oficial sem fonte oficial.
6. Testes comprovam retencao zero no modo confidencial.

## Operacao

Fontes normativas e de provedores devem ser revisadas mensalmente. Toda mudanca relevante exige registro de fonte, avaliacao de privacidade, seguranca, licenca, calibracao e reprodutibilidade.

## Adendo 0.2.0 (14/12/2026)

Níveis de evidência: A, detector oficial do provedor; B, prova criptográfica (C2PA); C, detector compatível com configuração conhecida; D, metadado ou classificador independente; E, heurística. Níveis D e E são indícios e nunca entram como marca detectada.

Deixa de valer o item 4 de "Fora do escopo" quanto à Mistral, que tem endpoint oficial. Envio externo exige consentimento (ver PROJECT.md, decisão 2).

## Adendo 0.3.0 (14/12/2026)

Toda conclusão declara a cobertura (o que foi e o que não foi verificado). Carimbo de tempo de terceiro é opcional e envia só um hash. Imagem, áudio e vídeo entram para Content Credentials; áudio pode ir ao detector da Mistral com consentimento. A confiabilidade citada no relatório vem de medição própria versionada em `benchmarks/`.
