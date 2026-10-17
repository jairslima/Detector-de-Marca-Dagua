# AI Text Watermark Detector
## Manual de engenharia vivo para detecção de marcas d'água e proveniência em textos gerados por IA

**Versão inicial:** 2026-08-13  
**Status:** documento vivo  
**Objetivo:** permitir que uma equipe de desenvolvimento comece hoje e evolua mensalmente conforme Google, Anthropic, OpenAI, União Europeia e outros fornecedores publiquem novas especificações, APIs, detectores ou padrões interoperáveis.

---

## 1. Objetivos do projeto

Este projeto tem dois objetivos de longo prazo:

1. **Detectar textos tecnicamente marcados por sistemas de IA**, priorizando evidências verificáveis, como watermarks estatísticos, assinaturas criptográficas, metadados de proveniência e APIs oficiais de verificação.
2. **Suportar remoção autorizada de marcações quando houver tecnologia e autorização claras para isso**, por exemplo em conteúdo próprio, ambiente de laboratório, ferramenta oficial do fornecedor ou fluxo em que o detentor do conteúdo possui direito de remover a marca.

### Limite importante

O projeto não deve virar um mecanismo de evasão de proveniência. Portanto:

- Não implementar técnicas destinadas a burlar detectores de terceiros.
- Não implementar um "parafraseador removedor de watermark".
- Não otimizar transformações para reduzir a taxa de detecção de marcas de terceiros.
- A futura função de remoção deve operar apenas quando houver um método autorizado, documentado e auditável.
- Para pesquisa de robustez, usar somente watermarks criados pela própria equipe, com chaves próprias e corpus de teste controlado.

O componente de remoção deve existir inicialmente apenas como **interface desabilitada**, pronta para receber integrações oficiais no futuro.

---

## 2. Princípio central do produto

O sistema não deve responder apenas:

> "Parece texto de IA."

Ele deve tentar responder:

> "Existe uma evidência técnica conhecida de que este conteúdo foi gerado ou manipulado por um sistema de IA?"

Isso separa duas categorias que não podem ser misturadas:

### 2.1 Classificador de estilo

Analisa características linguísticas e tenta estimar se o texto "parece" escrito por IA.

Problemas:

- falsos positivos;
- falsos negativos;
- viés por idioma;
- baixa confiabilidade em textos curtos;
- possibilidade de acusar texto humano formal como IA.

### 2.2 Detector de watermark ou proveniência

Busca um sinal técnico incorporado à geração ou associado ao arquivo.

Exemplos:

- watermark estatístico em sequência de tokens;
- assinatura criptográfica;
- manifesto de proveniência;
- metadados assinados;
- API oficial do fornecedor;
- registro verificável do sistema gerador.

**Este projeto deve priorizar a segunda categoria.**

---

## 3. Situação técnica em 13 de agosto de 2026

### 3.1 Google SynthID Text

O Google DeepMind disponibiliza publicamente o **SynthID Text**.

Pontos confirmados nas fontes oficiais:

- pode inserir watermark em texto gerado por modelos;
- o sinal é incorporado pela modificação da distribuição de probabilidades durante a geração;
- existe implementação de referência aberta;
- existe implementação para produção no Hugging Face Transformers;
- a implementação de referência possui detector Weighted Mean e detector Bayesiano;
- o Google possui um SynthID Detector para conteúdo criado por ferramentas Google;
- o portal do Google foi anunciado com suporte a texto, imagem, áudio e vídeo;
- a configuração de watermark inclui parâmetros e chaves que precisam ser conhecidos pelo detector correspondente.

Fontes:

- https://ai.google.dev/responsible/docs/safeguards/synthid
- https://github.com/google-deepmind/synthid-text
- https://deepmind.google/models/synthid/
- https://blog.google/innovation-and-ai/products/google-synthid-ai-content-detector/
- https://www.nature.com/articles/s41586-024-08025-4

### Consequência para o projeto

É possível construir hoje um laboratório completo de:

1. geração de texto com watermark;
2. detecção desse watermark;
3. calibração de falso positivo e falso negativo;
4. segmentação por trechos;
5. testes com diferentes modelos e comprimentos.

Porém, isso não significa automaticamente que a aplicação conseguirá confirmar qualquer texto de produção do Gemini.

Para verificar uma marca de produção específica é necessário um dos seguintes:

- configuração/chave compatível fornecida pelo Google;
- API oficial de verificação;
- acesso ao SynthID Detector oficial;
- programa de parceria que exponha resultado de verificação;
- mecanismo interoperável que o Google venha a publicar.

---

## 4. Anthropic / Claude

A Anthropic publica compromissos relativos a autenticação de conteúdo, watermarking e desenvolvimento de padrões, mas até esta versão do documento não foi localizada uma especificação pública equivalente ao SynthID Text que permita a um terceiro implementar um detector independente para textos de produção do Claude.

Fontes a acompanhar:

- https://www.anthropic.com/transparency/voluntary-commitments
- https://docs.anthropic.com/
- https://www.anthropic.com/news
- https://www.anthropic.com/research
- https://support.anthropic.com/

### Estado do módulo

```text
AnthropicTextWatermarkDetector
status = BLOCKED_WAITING_FOR_PUBLIC_SPEC_OR_API
```

### O que falta

Pelo menos um dos itens:

1. especificação técnica do marcador;
2. tokenizer e regras exatas de normalização, se aplicáveis;
3. parâmetros públicos de detecção;
4. chave pública ou mecanismo verificável sem revelar chave secreta;
5. endpoint de API oficial;
6. SDK oficial;
7. detector oficial web ou desktop;
8. protocolo interoperável aceito pela Anthropic.

### O que fazer quando surgir

Criar um issue no repositório com:

```text
provider: anthropic
feature: text-watermark-detection
source_url:
announcement_date:
api_or_spec:
authentication_required:
rate_limits:
supported_models:
supported_languages:
minimum_text_length:
output_schema:
confidence_definition:
false_positive_documentation:
privacy_terms:
```

Não implementar com base em rumor, captura de tela ou postagem sem documentação oficial.

---

## 5. OpenAI

Em 2026, a OpenAI ampliou sua estratégia de proveniência para imagens e áudio e anunciou ferramenta pública de verificação e acesso por API para modalidades suportadas.

Na versão inicial deste projeto, isso deve ser tratado como:

```text
OpenAI Text Watermark:
NOT_CONFIRMED_AS_PUBLICLY_VERIFIABLE
```

Acompanhar:

- https://openai.com/index/advancing-content-provenance/
- https://platform.openai.com/docs/
- https://openai.com/news/
- https://openai.com/safety/

A arquitetura já deve possuir um adaptador vazio:

```text
OpenAITextDetectorAdapter
```

Ele só deve ser ativado quando houver documentação oficial para **texto**.

---

## 6. União Europeia e Artigo 50

As obrigações de transparência do Artigo 50 do AI Act são aplicáveis desde **2 de agosto de 2026**.

A Comissão Europeia informa que provedores devem adicionar marcas legíveis por máquina para permitir a detecção de conteúdo gerado ou manipulado por IA.

O Code of Practice on Transparency of AI-generated Content separa:

- Section 1: regras para provedores, incluindo marcação e detecção;
- Section 2: regras para deployers, incluindo rotulagem.

A Comissão também prevê cooperação entre signatários e task forces para avançar a implementação.

Fontes oficiais prioritárias:

- https://digital-strategy.ec.europa.eu/en/policies/code-practice-ai-generated-content
- https://digital-strategy.ec.europa.eu/en/policies/guidelines-ai-transparency-obligations
- https://digital-strategy.ec.europa.eu/en/faqs/transparency-obligations-under-article-50-ai-act
- https://digital-strategy.ec.europa.eu/en/policies/eu-icons-labelling-ai-generated-content
- https://ai-act-service-desk.ec.europa.eu/

### O que monitorar na UE

Todo mês verificar se surgiram:

- especificações técnicas;
- perfis interoperáveis;
- APIs de conformidade;
- referências a CEN/CENELEC;
- referências a ISO/IEC;
- task forces;
- repositórios públicos;
- esquemas de metadados;
- requisitos mínimos de detecção;
- definições de falso positivo;
- formatos padronizados de resposta;
- requisitos de acesso a detectores;
- registros ou diretórios de mecanismos suportados.

---

# 7. Arquitetura recomendada

```text
                         INPUT
                           |
          +----------------+----------------+
          |                |                |
        TEXT             FILE             URL
          |                |                |
          +----------------+----------------+
                           |
                    INGESTION LAYER
                           |
                    NORMALIZATION
                           |
                  SEGMENTATION ENGINE
                           |
        +------------------+------------------+
        |                  |                  |
   WATERMARK          PROVENANCE          METADATA
   DETECTORS           DETECTORS           SCANNER
        |                  |                  |
        +------------------+------------------+
                           |
                     EVIDENCE ENGINE
                           |
                    CONFIDENCE POLICY
                           |
                       REPORT API
                           |
               WEB / CLI / JSON / PDF
```

---

# 8. Estrutura do repositório

```text
ai-text-watermark-detector/
|
|-- README.md
|-- ROADMAP.md
|-- CHANGELOG.md
|-- pyproject.toml
|-- uv.lock
|-- .env.example
|-- docker-compose.yml
|
|-- app/
|   |-- main.py
|   |-- config.py
|   |
|   |-- api/
|   |   |-- routes_verify.py
|   |   |-- routes_health.py
|   |   `-- schemas.py
|   |
|   |-- ingestion/
|   |   |-- plain_text.py
|   |   |-- docx.py
|   |   |-- pdf.py
|   |   |-- html.py
|   |   `-- unicode_scan.py
|   |
|   |-- normalization/
|   |   |-- text_normalizer.py
|   |   `-- normalization_profiles.py
|   |
|   |-- segmentation/
|   |   |-- paragraph.py
|   |   |-- sliding_window.py
|   |   `-- sentence.py
|   |
|   |-- detectors/
|   |   |-- base.py
|   |   |-- registry.py
|   |   |
|   |   |-- synthid/
|   |   |   |-- adapter.py
|   |   |   |-- local_lab.py
|   |   |   `-- config.py
|   |   |
|   |   |-- anthropic/
|   |   |   `-- adapter.py
|   |   |
|   |   |-- openai/
|   |   |   `-- adapter.py
|   |   |
|   |   `-- generic/
|   |       `-- provider_api.py
|   |
|   |-- provenance/
|   |   |-- c2pa.py
|   |   |-- file_metadata.py
|   |   `-- signatures.py
|   |
|   |-- evidence/
|   |   |-- models.py
|   |   |-- aggregator.py
|   |   `-- policy.py
|   |
|   |-- removal/
|   |   |-- base.py
|   |   |-- registry.py
|   |   `-- authorized_only.py
|   |
|   `-- reports/
|       |-- json_report.py
|       `-- human_report.py
|
|-- tests/
|   |-- unit/
|   |-- integration/
|   |-- fixtures/
|   `-- corpora/
|
|-- research/
|   |-- synthid/
|   |-- provider-notes/
|   |-- eu/
|   `-- monthly-reviews/
|
`-- scripts/
    |-- build_test_corpus.py
    |-- benchmark_detectors.py
    `-- monthly_source_check.py
```

---

# 9. Stack recomendada

## Backend

- Python 3.11 ou 3.12
- FastAPI
- Pydantic
- Uvicorn
- PyTorch
- Hugging Face Transformers
- NumPy
- SciPy
- HTTPX
- python-docx
- pypdf
- BeautifulSoup4

## Frontend

Uma destas opções:

- Next.js + TypeScript
- React + Vite

Para o MVP, o frontend pode ser mínimo.

## Persistência

Inicial:

- SQLite para desenvolvimento;
- PostgreSQL para produção.

## Cache

Opcional:

- Redis.

## Empacotamento

- Docker;
- Docker Compose;
- GitHub Actions ou CI equivalente.

---

# 10. Instalação inicial

Exemplo com `uv`:

```bash
mkdir ai-text-watermark-detector
cd ai-text-watermark-detector

uv init
uv add fastapi uvicorn pydantic httpx numpy scipy torch transformers python-docx pypdf beautifulsoup4
uv add --dev pytest pytest-asyncio ruff mypy
```

Recomendação:

- gerar lockfile;
- não atualizar dependências automaticamente em produção;
- testar SynthID após cada atualização do Transformers;
- registrar versão exata do tokenizer e modelo nos testes.

O Google informa que SynthID Text está disponível no Transformers desde a série 4.46.0+. Como a API pode evoluir, testar sempre contra a documentação atual.

---

# 11. Contrato comum para detectores

Criar uma interface única.

```python
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Literal

DetectionStatus = Literal[
    "detected",
    "not_detected",
    "uncertain",
    "unsupported",
    "error",
]

@dataclass
class DetectionResult:
    detector_id: str
    provider: str
    status: DetectionStatus
    confidence: float | None
    evidence_type: str
    details: dict

class TextWatermarkDetector(ABC):
    @abstractmethod
    def detect(self, text: str) -> DetectionResult:
        ...
```

Cada fornecedor passa a ser um plugin.

---

# 12. Registro de detectores

```python
class DetectorRegistry:
    def __init__(self):
        self._detectors = {}

    def register(self, detector_id, detector):
        self._detectors[detector_id] = detector

    def available(self):
        return list(self._detectors.keys())

    def detect_all(self, text):
        results = []
        for detector in self._detectors.values():
            results.append(detector.detect(text))
        return results
```

Isso permite adicionar novos mecanismos sem modificar o núcleo.

---

# 13. Resultado JSON padronizado

```json
{
  "schema_version": "1.0",
  "input": {
    "type": "text",
    "characters": 8421
  },
  "results": [
    {
      "detector_id": "google-synthid-local-lab",
      "provider": "google-synthid",
      "status": "detected",
      "confidence": 0.98,
      "evidence_type": "statistical_watermark",
      "scope": "known_local_configuration"
    },
    {
      "detector_id": "anthropic-text",
      "provider": "anthropic",
      "status": "unsupported",
      "confidence": null,
      "evidence_type": "provider_watermark",
      "reason": "no public verification interface configured"
    }
  ],
  "conclusion": {
    "level": "technical_evidence_found",
    "warning": "Result applies only to configured watermark schemes."
  }
}
```

Nunca retornar:

```text
100% escrito por IA
```

a menos que exista prova criptográfica ou afirmação equivalente definida pelo próprio fornecedor.

---

# 14. Primeiro laboratório: SynthID Text

## Objetivo

Criar uma implementação controlada em que a equipe:

1. escolhe um modelo aberto;
2. define uma configuração própria de SynthID;
3. gera textos marcados;
4. gera textos não marcados;
5. testa o detector;
6. mede falsos positivos;
7. mede falsos negativos;
8. mede efeito do comprimento;
9. mede efeito do idioma;
10. registra todos os parâmetros.

### Modelos iniciais

Começar por modelos explicitamente usados nos exemplos oficiais, como Gemma.

Não testar dezenas de modelos na primeira versão.

---

# 15. Exemplo de geração com SynthID via Transformers

A documentação do Transformers mostra suporte a `SynthIDTextWatermarkingConfig`.

Exemplo de laboratório:

```python
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    SynthIDTextWatermarkingConfig,
)

MODEL_ID = "google/gemma-2-2b"

tokenizer = AutoTokenizer.from_pretrained(
    MODEL_ID,
    padding_side="left",
)

model = AutoModelForCausalLM.from_pretrained(MODEL_ID)

watermarking_config = SynthIDTextWatermarkingConfig(
    keys=[654, 400, 836, 123, 340, 443, 597, 160, 57],
    ngram_len=5,
)

prompt = "Explique em linguagem simples o que é inteligência artificial."

inputs = tokenizer(
    [prompt],
    return_tensors="pt",
    padding=True,
)

outputs = model.generate(
    **inputs,
    watermarking_config=watermarking_config,
    do_sample=True,
    max_new_tokens=300,
)

text = tokenizer.batch_decode(
    outputs,
    skip_special_tokens=True,
)[0]

print(text)
```

### Atenção

As chaves acima são apenas exemplo de documentação.

Para o laboratório:

- gerar chaves próprias;
- não reutilizar exemplos em produção;
- salvar configurações em secret manager;
- separar `test_keys` de `production_keys`.

---

# 16. Detecção SynthID

A implementação oficial de referência do Google DeepMind fornece dois caminhos:

### Weighted Mean detector

Vantagens:

- não exige treinamento;
- bom para laboratório;
- útil para experimentos iniciais.

Cuidados:

- calibrar threshold por comprimento;
- medir false positive rate;
- não usar threshold arbitrário em produção.

### Bayesian detector

Vantagens:

- detector mais sofisticado;
- pode obter melhor desempenho.

Cuidados:

- requer treinamento;
- exige corpus de calibração;
- exige pipeline reprodutível;
- precisa de versionamento.

Fonte:

https://github.com/google-deepmind/synthid-text

### Recomendação prática

Fase 1:

```text
Weighted Mean
```

Fase 2:

```text
Bayesian detector
```

Fase 3:

```text
comparação entre os dois
```

---

# 17. Não confundir watermark aberto com watermark de produção do Gemini

Essa deve ser uma regra explícita no código.

```python
scope = "known_local_configuration"
```

é diferente de:

```python
scope = "google_gemini_production"
```

O primeiro é implementável com configuração própria.

O segundo só deve ser habilitado mediante:

- API oficial;
- chave ou perfil de verificação apropriado;
- detector oficial acessível;
- parceria documentada;
- protocolo interoperável.

A interface deve mostrar essa diferença para o usuário.

---

# 18. Segmentação do texto

Um documento pode misturar texto humano e texto gerado por IA.

Por isso, não analisar apenas o documento inteiro.

Implementar:

1. documento completo;
2. parágrafos;
3. janelas deslizantes;
4. agrupamentos de N tokens.

Exemplo conceitual:

```text
texto
 |
 +-- janela 1: tokens 0-499
 +-- janela 2: tokens 250-749
 +-- janela 3: tokens 500-999
```

Resultado:

```text
janela 1: detected
janela 2: detected
janela 3: uncertain
```

### Cuidados

A segmentação altera o número de tokens disponível ao detector. Thresholds devem ser calibrados para cada faixa de comprimento.

---

# 19. Textos curtos

Toda interface deve avisar quando o texto é curto demais para análise confiável.

Não fixar um número universal sem benchmark.

Criar faixas configuráveis:

```text
VERY_SHORT
SHORT
MEDIUM
LONG
```

E calibrar com o detector específico.

---

# 20. Normalização

Não normalizar agressivamente antes de testar watermarks.

A normalização pode alterar tokens.

Guardar sempre:

```text
original_text
normalized_text
normalization_profile
```

### Perfis sugeridos

```text
RAW
UNICODE_NFC
WHITESPACE_SAFE
PROVIDER_SPECIFIC
```

### Nunca fazer silenciosamente

- traduzir;
- parafrasear;
- corrigir estilo;
- reescrever pontuação;
- trocar palavras;
- remover trechos.

A detecção deve receber o texto mais próximo possível do original.

---

# 21. Scanner de Unicode e caracteres invisíveis

Adicionar um scanner auxiliar para:

- zero-width characters;
- non-breaking spaces;
- bidirectional controls;
- variation selectors;
- caracteres Unicode incomuns.

Isso não prova watermark.

Retornar como:

```text
auxiliary_signal
```

e nunca como confirmação de autoria por IA.

Exemplo de relatório:

```json
{
  "type": "unicode_anomaly",
  "count": 7,
  "positions": [100, 245, 721]
}
```

---

# 22. DOCX

Fluxo:

```text
DOCX
 |
 +-- extrair parágrafos
 +-- preservar ordem
 +-- registrar estilos
 +-- registrar tabelas
 +-- registrar cabeçalhos/rodapés
 +-- analisar cada bloco
```

Biblioteca inicial:

```text
python-docx
```

Guardar:

```text
paragraph_index
text
style
detector_results
```

---

# 23. PDF

PDF deve ser tratado como contêiner.

Fluxo:

```text
PDF
 |
 +-- texto extraível?
 |     |
 |     +-- sim -> extrair
 |     |
 |     `-- não -> OCR separado
 |
 `-- analisar texto
```

Para produção, marcar no relatório se o texto foi:

```text
native_pdf_text
```

ou:

```text
ocr_text
```

OCR pode alterar caracteres e afetar detectabilidade.

---

# 24. URL

Fluxo:

1. baixar HTML;
2. extrair conteúdo principal;
3. preservar versão bruta;
4. registrar URL;
5. registrar timestamp;
6. analisar texto.

Evitar analisar menus, cookies e navegação junto com o artigo.

Implementar posteriormente um content extractor robusto.

---

# 25. Proveniência em arquivos

Além do watermark textual, verificar:

- metadados;
- Content Credentials;
- C2PA quando aplicável;
- assinaturas;
- campos de software produtor;
- histórico disponível no formato.

O relatório precisa diferenciar:

```text
TEXT_WATERMARK
FILE_PROVENANCE
FILE_METADATA
STYLE_CLASSIFIER
```

Nunca fundir tudo em um único número opaco.

---

# 26. Evidence Engine

O sistema deve agregar evidências sem fingir que sinais diferentes são equivalentes.

Modelo:

```python
class Evidence:
    source: str
    evidence_type: str
    status: str
    confidence: float | None
    scope: str
    verifiability: str
```

Exemplo de níveis:

```text
LEVEL 4: assinatura criptográfica/prova oficial válida
LEVEL 3: watermark técnico detectado por detector compatível
LEVEL 2: metadado/proveniência não criptográfica
LEVEL 1: heurística auxiliar
LEVEL 0: sem evidência
```

Um classificador de estilo, se algum dia for incluído, deve ficar separado.

---

# 27. Política de confiança

Nunca mapear diretamente:

```text
0.95 = 95% de chance de que IA escreveu
```

A interpretação depende do detector.

O campo deve indicar:

```text
confidence_semantics
```

Exemplos:

```text
posterior_probability
detector_score
p_value
vendor_defined_confidence
not_comparable
```

---

# 28. Corpus de teste

Criar corpus próprio.

Estrutura:

```text
tests/corpora/
|
|-- human/
|   |-- pt-BR/
|   `-- en/
|
|-- ai_unwatermarked/
|   |-- pt-BR/
|   `-- en/
|
`-- ai_watermarked/
    |-- synthid-profile-A/
    |-- synthid-profile-B/
    `-- future-providers/
```

### Categorias de texto

- notícia;
- artigo;
- ensaio;
- e-mail;
- texto jurídico;
- texto técnico;
- texto literário;
- código comentado;
- sermão;
- resumo;
- tradução.

### Idiomas iniciais

- português do Brasil;
- inglês.

Depois:

- espanhol;
- francês;
- alemão;
- italiano.

---

# 29. Métricas

Medir por detector:

- true positive;
- false positive;
- true negative;
- false negative;
- precision;
- recall;
- F1;
- ROC-AUC quando aplicável;
- resultados por comprimento;
- resultados por idioma;
- resultados por gênero textual.

Publicar uma matriz como:

```text
Detector: synthid-local-A
Version: 1.0
Model:
Tokenizer:
Watermark profile:
Corpus version:
Language:
Token range:
FPR:
FNR:
```

---

# 30. API mínima

## POST /v1/verify/text

Request:

```json
{
  "text": "conteúdo...",
  "detectors": ["all"]
}
```

Response:

```json
{
  "request_id": "uuid",
  "results": [],
  "summary": {}
}
```

## POST /v1/verify/file

Aceitar inicialmente:

```text
.txt
.md
.docx
.pdf
```

## GET /v1/detectors

Resposta:

```json
{
  "detectors": [
    {
      "id": "google-synthid-local",
      "status": "available",
      "scope": "known_local_configuration"
    },
    {
      "id": "anthropic-text",
      "status": "waiting_for_provider"
    }
  ]
}
```

---

# 31. Interface Web MVP

Tela inicial:

```text
AI Text Watermark Detector

[ Cole o texto aqui ]

[ Analisar ]

Detectores disponíveis:
[x] SynthID laboratório
[ ] Anthropic: indisponível
[ ] OpenAI texto: indisponível

Resultado:
...
```

Mostrar sempre:

- detector usado;
- escopo;
- versão;
- confiança;
- limitações;
- timestamp.

---

# 32. Modo CLI

```bash
aiwm verify texto.txt
```

Saída:

```text
Detector: google-synthid-local
Status: DETECTED
Scope: known local watermark configuration
Confidence: 0.98
```

JSON:

```bash
aiwm verify texto.txt --json
```

---

# 33. Banco de dados

Tabela `detector_versions`:

```text
id
provider
detector_name
version
status
released_at
source_url
config_hash
created_at
```

Tabela `verification_runs`:

```text
id
input_hash
detector_version_id
status
score
created_at
```

Não salvar texto integral por padrão.

---

# 34. Privacidade

Princípio:

```text
local-first
```

Sempre que possível, detector local.

Para APIs externas:

- avisar que o texto será enviado;
- pedir consentimento;
- registrar fornecedor;
- permitir modo "não enviar conteúdo";
- não persistir texto por padrão;
- usar hash para deduplicação quando possível.

### Modo confidencial

```text
CONFIDENTIAL_MODE=true
```

Nesse modo:

- somente detectores locais;
- zero APIs externas;
- zero logging do texto;
- zero armazenamento do conteúdo.

---

# 35. Segurança das chaves

Chaves de watermark são sensíveis.

Nunca:

- commit em Git;
- log;
- retorno em API;
- incluir em relatório;
- enviar ao frontend.

Usar:

- secret manager;
- variável de ambiente no desenvolvimento;
- controle de acesso;
- rotação;
- versionamento da configuração sem expor a chave.

Guardar apenas:

```text
key_id
config_hash
```

---

# 36. Reprodutibilidade

Todo resultado precisa registrar:

```text
detector
detector_version
model
tokenizer
tokenizer_version
watermark_profile
normalization_profile
segment_length
timestamp
code_commit
```

Sem isso, resultados antigos podem ficar impossíveis de reproduzir.

---

# 37. Módulo de remoção: arquitetura futura

Criar desde o início:

```python
from abc import ABC, abstractmethod

class AuthorizedWatermarkRemoval(ABC):
    @abstractmethod
    def can_remove(self, evidence, authorization_context) -> bool:
        ...

    @abstractmethod
    def remove(self, content, authorization_context):
        ...
```

Estado inicial:

```text
DISABLED
```

### Um adaptador só pode ser habilitado se houver pelo menos uma destas condições

1. O fornecedor oferece API oficial para remoção.
2. O fornecedor oferece exportação sem watermark.
3. A marca foi inserida pelo próprio sistema deste projeto com chave própria.
4. Existe mecanismo oficial de revogação ou transformação.
5. O detentor do conteúdo possui autorização explícita e o procedimento é documentado.

### Não implementar

```text
rewrite_until_detector_fails()
paraphrase_to_evade()
translate_to_destroy_marker()
token_substitution_attack()
```

Essas funções converteriam o projeto de verificação em ferramenta de evasão.

### Pesquisa de robustez autorizada

Pode existir em ambiente isolado:

```text
research/
```

Somente com:

- marcas próprias;
- chaves próprias;
- modelos locais;
- dados de teste;
- documentação da finalidade;
- resultados agregados.

Objetivo da pesquisa:

```text
medir robustez
```

e não:

```text
criar removedor universal
```

---

# 38. Fluxo futuro de remoção autorizada

```text
INPUT
 |
DETECT
 |
VERIFY OWNERSHIP / AUTHORIZATION
 |
CHECK PROVIDER CAPABILITY
 |
+-------------------------------+
| official removal supported?   |
+-------------------------------+
      | yes              | no
      v                  v
  REMOVE VIA         DO NOT REMOVE
  OFFICIAL METHOD
      |
  VERIFY AGAIN
      |
  AUDIT LOG
```

Registrar:

```text
why_removed
who_authorized
provider_method
before_evidence
after_evidence
timestamp
```

---

# 39. O que falta para detectar Claude

Checklist mensal:

```text
[ ] Anthropic publicou especificação de watermark textual?
[ ] Existe endpoint de verificação?
[ ] Existe SDK?
[ ] Existe documentação de parâmetros?
[ ] Existe chave pública ou verificação remota?
[ ] Claude.ai oferece botão de verificar?
[ ] Anthropic API retorna metadata de provenance?
[ ] Existe integração C2PA ou equivalente para texto?
[ ] Anthropic publicou paper?
[ ] Anthropic publicou repositório GitHub?
[ ] União Europeia publicou perfil técnico aplicável?
```

---

# 40. O que falta para detectar Gemini de produção externamente

Checklist:

```text
[ ] SynthID Detector está acessível ao público geral?
[ ] Existe API pública do SynthID Detector para texto?
[ ] O Google fornece verificação de textos Gemini por API?
[ ] Existe programa de parceiros?
[ ] Existe documentação sobre modelos cobertos?
[ ] Existem limites mínimos de texto?
[ ] Existem idiomas suportados documentados?
[ ] Existe formato de score oficial?
[ ] Existe chave pública ou protocolo verificável?
```

---

# 41. Fontes Google a monitorar mensalmente

```text
https://ai.google.dev/responsible/docs/safeguards/synthid
https://deepmind.google/models/synthid/
https://github.com/google-deepmind/synthid-text
https://blog.google/innovation-and-ai/
https://ai.google.dev/gemini-api/docs/
https://huggingface.co/docs/transformers/
```

No GitHub monitorar:

- Releases;
- Tags;
- Issues;
- Pull Requests;
- README;
- notebooks;
- mudanças na API de detector.

---

# 42. Fontes Anthropic a monitorar mensalmente

```text
https://www.anthropic.com/transparency/voluntary-commitments
https://www.anthropic.com/news
https://www.anthropic.com/research
https://docs.anthropic.com/
https://support.anthropic.com/
```

Buscar termos:

```text
watermark
watermarking
provenance
content authenticity
content credentials
AI Act
Article 50
machine-readable
detection
detector
verification
synthetic content
```

---

# 43. Fontes OpenAI a monitorar mensalmente

```text
https://openai.com/index/advancing-content-provenance/
https://openai.com/news/
https://platform.openai.com/docs/
```

Buscar:

```text
text watermark
text provenance
verification API
content credentials
SynthID
C2PA
Article 50
```

---

# 44. Fontes União Europeia a monitorar mensalmente

```text
https://digital-strategy.ec.europa.eu/en/policies/code-practice-ai-generated-content
https://digital-strategy.ec.europa.eu/en/policies/guidelines-ai-transparency-obligations
https://digital-strategy.ec.europa.eu/en/faqs/transparency-obligations-under-article-50-ai-act
https://ai-act-service-desk.ec.europa.eu/
```

Buscar:

```text
marking
detection
interoperability
watermark
technical standard
standardisation
machine-readable
signatory taskforce
verification
text
```

---

# 45. Outros padrões a acompanhar

## C2PA

Monitorar:

```text
https://c2pa.org/
https://spec.c2pa.org/
```

Uso principal:

- proveniência de ativos;
- metadados assinados;
- histórico de criação e edição.

Não assumir que C2PA resolve watermark estatístico em texto puro.

## NIST

Monitorar:

```text
https://www.nist.gov/artificial-intelligence
```

## ISO/IEC JTC 1/SC 42

Monitorar padrões relacionados a:

- IA;
- proveniência;
- transparência;
- conteúdo sintético.

## CEN/CENELEC

Monitorar padrões europeus relacionados ao AI Act.

---

# 46. Rotina mensal obrigatória

Criar uma revisão no primeiro dia útil de cada mês.

Arquivo:

```text
research/monthly-reviews/YYYY-MM.md
```

Template:

```markdown
# Monthly Watermark Review

Month:
Reviewer:
Commit:

## Google

Changes:
Sources:
Impact:
Implementation required:

## Anthropic

Changes:
Sources:
Impact:
Implementation required:

## OpenAI

Changes:
Sources:
Impact:
Implementation required:

## European Union

Changes:
Sources:
Impact:
Implementation required:

## Standards

Changes:

## GitHub dependencies

Transformers:
PyTorch:
SynthID repository:

## Actions

- [ ] issue
- [ ] code
- [ ] test
- [ ] documentation
- [ ] release
```

---

# 47. Script de verificação mensal

O script não deve tomar decisões sozinho. Ele deve apenas listar possíveis mudanças.

Pseudoimplementação:

```python
SOURCES = [
    "google_synthid_docs",
    "google_deepmind_synthid",
    "anthropic_transparency",
    "openai_provenance",
    "eu_article_50",
]

for source in SOURCES:
    current = fetch(source)
    previous_hash = load_previous_hash(source)
    current_hash = hash_content(current)

    if current_hash != previous_hash:
        create_review_item(source, current_hash)
```

Melhorar posteriormente com:

- RSS;
- GitHub Releases API;
- ETag;
- Last-Modified;
- diff HTML;
- diff Markdown;
- notificações.

---

# 48. GitHub issues sugeridos para o MVP

```text
#1 Bootstrap FastAPI
#2 Detector interface
#3 Detector registry
#4 SynthID local laboratory
#5 Watermarked corpus generator
#6 Weighted Mean detector
#7 Benchmark framework
#8 Text segmentation
#9 DOCX ingestion
#10 PDF ingestion
#11 Unicode scanner
#12 Evidence engine
#13 JSON API
#14 Web UI
#15 Privacy mode
#16 Provider capability registry
#17 Anthropic adapter placeholder
#18 OpenAI adapter placeholder
#19 EU standards watcher
#20 Monthly research workflow
#21 Authorized removal interface
#22 Audit logging
```

---

# 49. Capability Registry

Criar um arquivo versionado:

```yaml
providers:
  google:
    text:
      open_watermark_technology: true
      local_reference_detector: true
      production_provider_verification: limited_or_provider_controlled
      official_sources:
        - https://ai.google.dev/responsible/docs/safeguards/synthid

  anthropic:
    text:
      public_watermark_spec: false
      public_detector_api: false
      status: waiting_for_official_information

  openai:
    text:
      public_watermark_verification: false
      status: monitor
```

Atualizar mensalmente.

---

# 50. Critério para ativar um novo detector

Antes de lançar:

```text
[ ] fonte oficial confirmada
[ ] documentação arquivada
[ ] versão identificada
[ ] implementação reproduzível
[ ] corpus positivo disponível
[ ] corpus negativo disponível
[ ] FPR medido
[ ] FNR medido
[ ] limite de comprimento definido
[ ] idiomas testados
[ ] política de privacidade revisada
[ ] resultado não induz usuário a erro
[ ] fallback definido
```

---

# 51. Critério para chamar algo de "detector oficial"

Só usar o rótulo se:

1. foi criado pelo fornecedor;
2. foi documentado pelo fornecedor;
3. foi autorizado oficialmente pelo fornecedor;
4. ou integra API oficial.

Caso contrário usar:

```text
independent_detector
reference_implementation
research_detector
compatible_detector
```

---

# 52. Tratamento de falso positivo

Essa é uma exigência de produto.

Quando resultado não for criptograficamente verificável, interface deve mostrar:

```text
Resultado técnico, não prova absoluta de autoria.
```

Guardar estatísticas do detector utilizado.

Nunca usar apenas o resultado para:

- acusação disciplinar;
- acusação acadêmica;
- sanção automática;
- demissão;
- conclusão judicial.

O software deve oferecer evidência, não decisão automática.

---

# 53. Testes de regressão

Toda atualização precisa rodar:

```text
test_known_watermarked_short
test_known_watermarked_long
test_known_clean_human
test_known_clean_model
test_unicode_normalization
test_docx_extraction
test_pdf_extraction
test_segment_boundaries
test_detector_timeout
test_provider_api_failure
test_confidential_mode
```

---

# 54. Benchmark mensal

Executar sempre com o mesmo corpus congelado:

```text
benchmark-v1
```

E manter um corpus novo:

```text
benchmark-current
```

Isso permite identificar regressões.

Relatório:

```text
detector version
dependency versions
precision
recall
FPR
FNR
latency p50
latency p95
RAM
CPU/GPU
```

---

# 55. Estratégia de lançamento

## Versão 0.1

- texto colado;
- laboratório SynthID;
- detector de configuração conhecida;
- JSON;
- relatório claro de limitações.

## Versão 0.2

- TXT;
- Markdown;
- DOCX;
- PDF;
- segmentação.

## Versão 0.3

- interface web;
- histórico opcional;
- capability registry;
- testes multilíngues.

## Versão 0.4

- verificadores oficiais de fornecedor assim que disponíveis;
- provenance scanner;
- C2PA quando aplicável.

## Versão 1.0

Somente quando existir:

- estabilidade de API;
- métricas publicadas;
- documentação de segurança;
- política de privacidade;
- pelo menos um mecanismo oficial ou tecnicamente verificável em produção.

---

# 56. Roadmap de 12 meses

## Mês 1

- criar repositório;
- implementar arquitetura;
- instalar SynthID;
- gerar primeiro corpus;
- implementar detector local;
- montar API.

## Mês 2

- benchmark;
- calibração;
- segmentação;
- suporte pt-BR e inglês.

## Mês 3

- DOCX;
- PDF;
- Unicode scanner;
- interface web.

## Mês 4

- provenance layer;
- C2PA experimental;
- capability registry.

## Mês 5

- automação de acompanhamento de fontes;
- alertas de mudanças;
- diff de documentação.

## Mês 6

- revisão completa do Google;
- revisão completa da Anthropic;
- revisão completa da OpenAI;
- revisão UE.

## Meses 7 a 12

Todo mês:

1. revisar fontes;
2. atualizar capability registry;
3. atualizar dependências em branch separada;
4. rodar benchmark;
5. comparar métricas;
6. adicionar novos adaptadores oficiais;
7. atualizar documentação;
8. publicar changelog.

Se surgir API de Anthropic ou Google durante qualquer mês, ela passa a ser prioridade do sprint.

---

# 57. Changelog obrigatório

Exemplo:

```markdown
## 2026-09

### Added
- ...

### Changed
- ...

### Provider updates
- Google:
- Anthropic:
- OpenAI:
- EU:

### Research
- ...

### Detection capability
- ...

### Authorized removal capability
- none
```

---

# 58. Como obter as informações faltantes

## Google

Ordem de prioridade:

1. documentação Google AI for Developers;
2. Google DeepMind;
3. repositório oficial `google-deepmind/synthid-text`;
4. documentação Transformers;
5. anúncio oficial de SynthID Detector;
6. programa de parceiros;
7. contato comercial/partner quando uma API exigir acesso.

Perguntas para enviar ao Google quando necessário:

```text
Is text verification for production Gemini SynthID available through a public API?
Which Gemini text models are covered?
Is there a partner API?
What are the minimum text-length requirements?
Which languages are calibrated?
How is confidence defined?
Can third parties verify without receiving secret watermark keys?
```

## Anthropic

Ordem:

1. Transparency Hub;
2. documentação da API;
3. notícias;
4. research;
5. suporte;
6. contato empresarial.

Perguntas:

```text
Does Claude text output include a machine-readable watermark?
Which surfaces/models are covered?
Is there a public verifier?
Is there a verification API or SDK?
Can third parties verify a watermark without access to secret keys?
What minimum text length and supported languages apply?
```

## OpenAI

Ordem:

1. página oficial de provenance;
2. documentação da API;
3. safety/news;
4. ferramenta oficial de verificação.

Perguntas:

```text
Is text output covered by a watermark or provenance mechanism?
Is text verification exposed through the verification API?
Which models and surfaces are supported?
```

## União Europeia

Usar:

- AI Act Service Desk;
- páginas do Article 50;
- Code of Practice;
- Signatory Taskforces;
- documentos de standardisation.

Perguntas:

```text
Are interoperable text watermark verification interfaces being standardized?
Will providers have to expose detection to third parties?
Is a common result schema planned?
Which standards bodies are responsible?
```

---

# 59. Registro de fontes

Criar:

```text
research/sources.yaml
```

Exemplo:

```yaml
- id: google-synthid-docs
  provider: google
  url: https://ai.google.dev/responsible/docs/safeguards/synthid
  type: official_docs
  priority: critical

- id: google-synthid-github
  provider: google
  url: https://github.com/google-deepmind/synthid-text
  type: official_repo
  priority: critical

- id: anthropic-transparency
  provider: anthropic
  url: https://www.anthropic.com/transparency/voluntary-commitments
  type: official_transparency
  priority: critical

- id: eu-article50-code
  provider: eu
  url: https://digital-strategy.ec.europa.eu/en/policies/code-practice-ai-generated-content
  type: regulation_guidance
  priority: critical
```

---

# 60. Definition of Done

Uma funcionalidade de detector só está pronta quando:

```text
[ ] código
[ ] testes
[ ] corpus
[ ] benchmark
[ ] documentação
[ ] limitações
[ ] fonte oficial
[ ] versão
[ ] privacidade
[ ] métricas
[ ] interface
[ ] changelog
```

---

# 61. Prioridade técnica imediata

A equipe deve começar nesta ordem:

### Semana 1

1. criar repositório;
2. subir FastAPI;
3. criar `TextWatermarkDetector`;
4. criar registry;
5. criar capability registry.

### Semana 2

1. instalar Transformers;
2. reproduzir geração SynthID com Gemma;
3. reproduzir detector oficial de referência;
4. salvar corpus watermarked/unwatermarked.

### Semana 3

1. benchmark;
2. calibrar thresholds;
3. segmentação;
4. API `/verify/text`.

### Semana 4

1. DOCX;
2. PDF;
3. frontend;
4. relatório;
5. documentação.

Ao final do primeiro mês, o sistema já deve conseguir demonstrar corretamente:

```text
"Consigo detectar um watermark SynthID que foi criado com uma configuração conhecida e compatível."
```

Ele **não** deve afirmar ainda:

```text
"Consigo detectar qualquer texto do Gemini."
```

nem:

```text
"Consigo detectar Claude."
```

sem suporte oficial correspondente.

---

# 62. Visão de produto

O objetivo final é funcionar como um agregador de verificadores de proveniência:

```text
                     TEXT
                       |
          +------------+------------+
          |            |            |
       Google       Anthropic     OpenAI
          |            |            |
       verifier      verifier      verifier
          |            |            |
          +------------+------------+
                       |
                    REPORT
```

A melhor analogia é um "scanner multiprovedor de proveniência de IA", em que cada mecanismo informa:

- o que consegue verificar;
- como verifica;
- qual o escopo;
- qual a confiança;
- qual a fonte oficial.

---

# 63. Regra de ouro

O projeto deve ser construído para **adicionar detectores**, não para adivinhar segredos dos provedores.

A arquitetura correta é:

```text
nova especificação aparece
        |
novo adapter
        |
novo corpus
        |
benchmark
        |
release
```

Assim, cada avanço de Google, Anthropic, OpenAI, UE ou padrões internacionais pode ser incorporado sem reescrever o sistema inteiro.

---

# 64. Fontes técnicas iniciais

## Google

- SynthID Text: https://ai.google.dev/responsible/docs/safeguards/synthid
- Google DeepMind SynthID: https://deepmind.google/models/synthid/
- Repositório oficial: https://github.com/google-deepmind/synthid-text
- SynthID Detector: https://blog.google/innovation-and-ai/products/google-synthid-ai-content-detector/
- Paper: https://www.nature.com/articles/s41586-024-08025-4
- Transformers: https://huggingface.co/docs/transformers/

## Anthropic

- Transparency Hub: https://www.anthropic.com/transparency/voluntary-commitments
- Docs: https://docs.anthropic.com/
- Research: https://www.anthropic.com/research
- News: https://www.anthropic.com/news

## OpenAI

- Content provenance: https://openai.com/index/advancing-content-provenance/
- API docs: https://platform.openai.com/docs/

## União Europeia

- Code of Practice: https://digital-strategy.ec.europa.eu/en/policies/code-practice-ai-generated-content
- Guidelines Article 50: https://digital-strategy.ec.europa.eu/en/policies/guidelines-ai-transparency-obligations
- AI Act Service Desk: https://ai-act-service-desk.ec.europa.eu/

## Padrões

- C2PA: https://c2pa.org/
- C2PA specification: https://spec.c2pa.org/
- NIST AI: https://www.nist.gov/artificial-intelligence

---

# 65. Estado resumido do projeto em 2026-08-13

```text
DETECÇÃO

Google SynthID com configuração própria:
READY TO BUILD

Google Gemini de produção:
PARTIAL / PROVIDER ACCESS REQUIRED

Anthropic Claude:
WAITING FOR PUBLIC SPEC OR VERIFICATION API

OpenAI text:
WAITING FOR PUBLIC TEXT VERIFICATION SUPPORT

EU universal detector:
NOT FOUND AS A PUBLIC UNIVERSAL TEXT DETECTOR


REMOÇÃO AUTORIZADA

Watermark próprio de laboratório:
RESEARCH ONLY

Watermark de terceiros:
NO EVASION IMPLEMENTATION

API oficial de remoção de fornecedor:
WAITING FOR FUTURE SUPPORT
```

---

## Última regra para a equipe

Sempre que uma nova tecnologia aparecer, responder quatro perguntas antes de escrever código:

1. **Quem criou o marcador?**
2. **Existe documentação oficial?**
3. **Temos os dados, chaves, API ou prova necessários para verificá-lo corretamente?**
4. **O recurso pretendido preserva transparência e autorização ou está tentando burlar o mecanismo?**

Somente depois disso adicionar o adaptador.
